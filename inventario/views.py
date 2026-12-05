import base64
from importlib import import_module
from pathlib import Path
import re
import unicodedata

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.staticfiles import finders
from django.db import IntegrityError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ProductoForm
from .models import Plataforma, Producto


def _normalizar_texto(texto):
    if not texto:
        return ""
    base = unicodedata.normalize("NFD", str(texto))
    sin_acentos = "".join(ch for ch in base if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", sin_acentos).strip().lower()


def _formatear_clp(valor):
    try:
        numero = int(round(float(valor or 0)))
    except (TypeError, ValueError):
        numero = 0
    return f"${numero:,}".replace(",", ".")


def _meta_stock(cantidad):
    try:
        stock = max(0, int(cantidad or 0))
    except (TypeError, ValueError):
        stock = 0

    if stock == 0:
        return {
            "codigo": "sin_stock",
            "label": "Sin stock",
            "badge_class": "stock-sin-stock",
            "icon": "bi-x-octagon-fill",
        }
    if stock <= 5:
        return {
            "codigo": "critico",
            "label": "Stock crítico",
            "badge_class": "stock-critico",
            "icon": "bi-exclamation-triangle-fill",
        }
    if stock <= 12:
        return {
            "codigo": "bajo",
            "label": "Stock bajo",
            "badge_class": "stock-bajo",
            "icon": "bi-exclamation-circle-fill",
        }
    return {
        "codigo": "adecuado",
        "label": "Stock adecuado",
        "badge_class": "stock-adecuado",
        "icon": "bi-check-circle-fill",
    }


def _obtener_roles_usuario(user):
    if not user or not user.is_authenticated:
        return {"es_admin": False, "es_operador": False}

    if user.is_superuser:
        return {"es_admin": True, "es_operador": True}

    nombres_grupos = {g.name.strip().lower() for g in user.groups.all()}
    es_admin = bool(
        nombres_grupos & {"admin", "administrador", "administradores", "gerencia"}
    )
    es_operador = bool(
        es_admin
        or (
            nombres_grupos
            & {"operador", "operadores", "bodega", "inventario", "staff"}
        )
    )
    return {"es_admin": es_admin, "es_operador": es_operador}


def _obtener_display_campo(instancia, campo, fallback=""):
    obtener_display = getattr(instancia, f"get_{campo}_display", None)
    if callable(obtener_display):
        display = obtener_display()
        if display:
            return display

    valor = getattr(instancia, campo, "")
    if valor:
        return str(valor)
    return fallback


def _obtener_logo_base64():
    ruta_logo = None
    encontrado = finders.find("img/logo.jpg")
    if encontrado:
        ruta_logo = Path(encontrado).resolve()
    else:
        candidata = Path(settings.BASE_DIR) / "static" / "img" / "logo.jpg"
        if candidata.exists():
            ruta_logo = candidata.resolve()

    if ruta_logo and ruta_logo.exists():
        contenido = ruta_logo.read_bytes()
        b64 = base64.b64encode(contenido).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    return ""


def exportar_inventario_pdf(request):
    productos = list(
        Producto.objects.select_related("plataforma").order_by(
            "plataforma__nombre", "titulo"
        )
    )
    filas = []
    valor_total_stock = 0
    total_unidades = 0

    for p in productos:
        stock = int(p.stock_actual or 0)
        precio = int(p.precio_clp or 0)
        total_unidades += stock
        valor_total_stock += precio * stock
        formato_display = _obtener_display_campo(p, "formato", fallback="—")
        filas.append(
            {
                "sku": p.sku,
                "titulo": p.titulo,
                "categoria": _obtener_display_campo(
                    p, "categoria", fallback=getattr(p, "categoria", "") or "General"
                ),
                "formato": formato_display if formato_display else "—",
                "plataforma": p.plataforma.nombre if p.plataforma else "General",
                "stock": stock,
                "estado": _meta_stock(stock)["label"],
                "precio_clp": _formatear_clp(precio),
            }
        )

    contexto = {
        "filas": filas,
        "fecha_generacion": timezone.localtime(timezone.now()).strftime(
            "%d-%m-%Y %H:%M"
        ),
        "total_items": len(filas),
        "total_unidades": total_unidades,
        "valor_total_clp": _formatear_clp(valor_total_stock),
        "logo_src": _obtener_logo_base64(),
        "auto_print": False,
    }

    try:
        weasyprint = import_module("weasyprint")
        html_pdf = render_to_string(
            "inventario/pdf_inventario.html", contexto, request=request
        )
        pdf_bytes = weasyprint.HTML(
            string=html_pdf, base_url=request.build_absolute_uri("/")
        ).write_pdf()
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = (
            'attachment; filename="inventario_pixel_gear.pdf"'
        )
        return response
    except Exception:
        contexto["auto_print"] = True
        return render(request, "inventario/pdf_inventario.html", contexto)


def _generar_sku_unico(titulo):
    base = re.sub(r"[^A-Za-z0-9]", "", _normalizar_texto(titulo)).upper()
    prefijo = (base[:4] if base else "ITEM").ljust(4, "X")
    contador = Producto.objects.count() + 1

    for offset in range(50):
        candidato = f"PG-{prefijo}-{contador + offset:04d}"
        if not Producto.objects.filter(sku__iexact=candidato).exists():
            return candidato

    return f"PG-{prefijo}-{timezone.now().strftime('%H%M%S')}"


def catalogo(request):
    busqueda = (request.GET.get("q") or "").strip()
    plataforma_raw = (request.GET.get("plataforma") or "").strip()
    categoria_activa = (request.GET.get("categoria") or "").strip()
    estado_activo = (request.GET.get("estado_stock") or "").strip()

    plataforma_activa = ""
    if plataforma_raw.isdigit():
        plataforma_activa = int(plataforma_raw)

    productos_qs = Producto.objects.select_related("plataforma").order_by(
        "-id", "titulo"
    )

    resumen_stock = {
        "sin_stock": 0,
        "critico": 0,
        "bajo": 0,
        "adecuado": 0,
    }

    q_norm = _normalizar_texto(busqueda)
    productos_sp = []

    for prod in productos_qs:
        stock_val = int(prod.stock_actual or 0)
        meta = _meta_stock(stock_val)
        resumen_stock[meta["codigo"]] += 1

        plat_nombre = prod.plataforma.nombre if prod.plataforma else "General"
        plat_id = prod.plataforma.id if prod.plataforma else ""
        cat_label = prod.get_categoria_display()
        fmt_label = prod.get_formato_display() if prod.formato else ""
        cond_label = (
            prod.get_condicion_display()
            if hasattr(prod, "get_condicion_display")
            else (prod.condicion or "")
        )
        edicion = prod.edicion_especial or ""

        texto_busqueda = " ".join(
            [
                _normalizar_texto(prod.titulo),
                _normalizar_texto(prod.sku),
                _normalizar_texto(plat_nombre),
                _normalizar_texto(cat_label),
                _normalizar_texto(fmt_label),
                _normalizar_texto(cond_label),
                _normalizar_texto(edicion),
            ]
        )

        coincide_q = not q_norm or (q_norm in texto_busqueda)
        coincide_plat = not plataforma_activa or (plat_id == plataforma_activa)
        coincide_cat = not categoria_activa or (prod.categoria == categoria_activa)
        coincide_stock = not estado_activo or (meta["codigo"] == estado_activo)

        if coincide_q and coincide_plat and coincide_cat and coincide_stock:
            imagen_url = ""
            if prod.imagen:
                try:
                    imagen_url = prod.imagen.url
                except ValueError:
                    imagen_url = ""

            productos_sp.append(
                {
                    "id": prod.id,
                    "sku": prod.sku,
                    "titulo": prod.titulo,
                    "titulo_norm": _normalizar_texto(prod.titulo),
                    "plataforma": plat_nombre,
                    "plataforma_norm": _normalizar_texto(plat_nombre),
                    "plataforma_id": plat_id,
                    "categoria": cat_label,
                    "categoria_raw": prod.categoria,
                    "formato": fmt_label,
                    "condicion": cond_label,
                    "edicion_especial": edicion,
                    "stock_actual": stock_val,
                    "stock_meta": meta,
                    "precio_formato_clp": _formatear_clp(prod.precio_clp),
                    "imagen_url": imagen_url,
                }
            )

    roles = _obtener_roles_usuario(request.user)
    plataformas = Plataforma.objects.order_by("nombre")
    campo_categoria = Producto._meta.get_field("categoria")
    categorias = list(campo_categoria.choices) if campo_categoria.choices else []

    hay_filtros = bool(
        busqueda or plataforma_activa or categoria_activa or estado_activo
    )

    contexto = {
        "productos_sp": productos_sp,
        "total_mostrados": len(productos_sp),
        "resumen_stock": resumen_stock,
        "plataformas": plataformas,
        "categorias": categorias,
        "busqueda": busqueda,
        "plataforma_activa": plataforma_activa,
        "categoria_activa": categoria_activa,
        "estado_activo": estado_activo,
        "hay_filtros": hay_filtros,
        "es_admin": roles["es_admin"],
        "es_operador": roles["es_operador"],
    }
    return render(request, "inventario/catalogo.html", contexto)


def login_view(request):
    if request.user.is_authenticated:
        return redirect("catalogo")

    usuario_ingresado = ""
    credenciales_invalidas = False

    if request.method == "POST":
        usuario_ingresado = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""

        if not usuario_ingresado or not password:
            credenciales_invalidas = True
            messages.error(
                request, "Debes ingresar tu usuario y contraseña."
            )
        else:
            user = authenticate(
                request, username=usuario_ingresado, password=password
            )
            if user is not None:
                if not user.is_active:
                    credenciales_invalidas = True
                    messages.error(
                        request, "Esta cuenta se encuentra desactivada."
                    )
                else:
                    login(request, user)
                    messages.success(
                        request, f"¡Bienvenido/a, {user.username}!"
                    )
                    siguiente = (request.POST.get("next") or request.GET.get("next") or "").strip()
                    if siguiente.startswith("/") and not siguiente.startswith("//"):
                        return redirect(siguiente)
                    return redirect("catalogo")
            else:
                credenciales_invalidas = True
                messages.error(
                    request, "Usuario o contraseña incorrectos."
                )

    return render(
        request,
        "inventario/login.html",
        {
            "usuario_ingresado": usuario_ingresado,
            "credenciales_invalidas": credenciales_invalidas,
        },
    )


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "Sesión cerrada correctamente.")
    return redirect("catalogo")


def _guardar_producto(request, producto=None):
    roles = _obtener_roles_usuario(request.user)
    if not request.user.is_authenticated:
        messages.warning(
            request, "Inicia sesión con una cuenta de operador para gestionar productos."
        )
        return redirect("login")

    if not roles["es_operador"]:
        messages.error(
            request, "No tienes permisos de operador para crear o editar productos."
        )
        return redirect("catalogo")

    accion = "Editar" if producto else "Registrar"

    if request.method == "POST":
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            instancia = form.save(commit=False)

            nueva_plat = (form.cleaned_data.get("nueva_plataforma") or "").strip()
            if nueva_plat:
                plat_obj, _ = Plataforma.objects.get_or_create(
                    nombre__iexact=nueva_plat,
                    defaults={"nombre": nueva_plat},
                )
                instancia.plataforma = plat_obj

            if not (instancia.sku or "").strip():
                instancia.sku = _generar_sku_unico(instancia.titulo)
            else:
                instancia.sku = instancia.sku.strip().upper()

            if instancia.categoria != "VIDEOJUEGO":
                instancia.formato = ""

            try:
                instancia.save()
                form.save_m2m()
                verbo = "actualizado" if producto else "registrado"
                messages.success(
                    request,
                    f"Producto '{instancia.titulo}' ({instancia.sku}) {verbo} correctamente.",
                )
                return redirect("catalogo")
            except IntegrityError:
                form.add_error(
                    "sku",
                    "Ya existe un producto registrado con ese código SKU.",
                )
                messages.error(
                    request,
                    "No se pudo guardar: el código SKU ya está en uso.",
                )
        else:
            messages.error(
                request, "Revisa los campos marcados antes de guardar el producto."
            )
    else:
        form = ProductoForm(instance=producto)

    return render(
        request,
        "inventario/form_producto.html",
        {
            "form": form,
            "producto": producto,
            "accion": accion,
            "es_admin": roles["es_admin"],
            "es_operador": roles["es_operador"],
        },
    )


def crear_producto(request):
    return _guardar_producto(request, producto=None)


def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    return _guardar_producto(request, producto=producto)


@require_POST
def eliminar_producto(request, pk):
    roles = _obtener_roles_usuario(request.user)
    if not request.user.is_authenticated:
        messages.warning(request, "Debes iniciar sesión como administrador.")
        return redirect("login")

    if not roles["es_admin"]:
        messages.error(
            request, "Solo los administradores pueden eliminar productos del inventario."
        )
        return redirect("catalogo")

    producto = get_object_or_404(Producto, pk=pk)
    titulo = producto.titulo
    sku = producto.sku
    producto.delete()
    messages.success(
        request, f"Producto '{titulo}' ({sku}) eliminado del inventario."
    )
    return redirect("catalogo")


def exportar_inventario_pdf(request):
    productos = list(
        Producto.objects.select_related("plataforma").order_by(
            "plataforma__nombre", "titulo"
        )
    )
    filas = []
    valor_total_stock = 0
    total_unidades = 0

    for p in productos:
        stock = int(p.stock_actual or 0)
        precio = int(p.precio_clp or 0)
        total_unidades += stock
        valor_total_stock += precio * stock
        filas.append(
            {
                "sku": p.sku,
                "titulo": p.titulo,
                "categoria": p.get_categoria_display(),
                "formato": p.get_formato_display() if p.formato else "—",
                "plataforma": p.plataforma.nombre if p.plataforma else "General",
                "stock": stock,
                "estado": _meta_stock(stock)["label"],
                "precio_clp": _formatear_clp(precio),
            }
        )

    contexto = {
        "filas": filas,
        "fecha_generacion": timezone.localtime(timezone.now()).strftime(
            "%d-%m-%Y %H:%M"
        ),
        "total_items": len(filas),
        "total_unidades": total_unidades,
        "valor_total_clp": _formatear_clp(valor_total_stock),
        "logo_src": _obtener_logo_base64(),
        "auto_print": False,
    }

    try:
        weasyprint = import_module("weasyprint")
        html_pdf = render_to_string(
            "inventario/pdf_inventario.html", contexto, request=request
        )
        pdf_bytes = weasyprint.HTML(
            string=html_pdf, base_url=str(settings.BASE_DIR)
        ).write_pdf()
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = (
            'attachment; filename="inventario_pixel_gear.pdf"'
        )
        return response
    except Exception:
        contexto["auto_print"] = True
        return render(request, "inventario/pdf_inventario.html", contexto)