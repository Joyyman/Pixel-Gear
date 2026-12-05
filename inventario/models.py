import re
import uuid
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Plataforma(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    fabricante = models.CharField(max_length=80, blank=True, default="General")

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    class Categoria(models.TextChoices):
        VIDEOJUEGO = "VIDEOJUEGO", "Videojuego"
        CONSOLA = "CONSOLA", "Consola"
        ACCESORIO = "ACCESORIO", "Accesorio"

    class FormatoJuego(models.TextChoices):
        FISICO = "FISICO", "Físico"
        GAME_KEY_CARD = "GAME_KEY_CARD", "Game-Key Card"
        CODIGO_DESCARGA = "CODIGO_DESCARGA", "Código de Descarga"

    class Condicion(models.TextChoices):
        NUEVO = "NUEVO", "Nuevo"
        USADO = "USADO", "Usado"

    sku = models.CharField(max_length=50, unique=True, blank=True)
    titulo = models.CharField(max_length=160)
    categoria = models.CharField(
        max_length=20, choices=Categoria.choices, default=Categoria.VIDEOJUEGO
    )
    plataforma = models.ForeignKey(
        Plataforma, on_delete=models.PROTECT, related_name="productos"
    )
    consola_compatible = models.ForeignKey(
        Plataforma,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="accesorios_compatibles",
    )
    formato = models.CharField(
        max_length=25, choices=FormatoJuego.choices, blank=True, default=""
    )
    edicion_especial = models.CharField(max_length=120, blank=True, default="")
    condicion = models.CharField(
        max_length=10, choices=Condicion.choices, default=Condicion.NUEVO
    )
    precio_clp = models.PositiveIntegerField(validators=[MinValueValidator(100)])
    stock_actual = models.PositiveIntegerField(default=0)
    stock_minimo = models.PositiveIntegerField(default=5)
    imagen = models.ImageField(upload_to="productos/", blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado_en"]

    def generar_sku_automatico(self):
        pref_cat = {
            self.Categoria.VIDEOJUEGO: "JUE",
            self.Categoria.CONSOLA: "CON",
            self.Categoria.ACCESORIO: "ACC",
        }.get(self.categoria, "PRD")

        plat_limpia = re.sub(r"[^A-Z0-9]", "", (self.plataforma.nombre if self.plataforma else "GEN").upper())[:5]
        titulo_limpio = re.sub(r"[^A-Z0-9]", "", self.titulo.upper())[:4] or "ITEM"
        sufijo = uuid.uuid4().hex[:4].upper()
        candidato = f"PG-{pref_cat}-{plat_limpia}-{titulo_limpio}-{sufijo}"
        while Producto.objects.filter(sku=candidato).exclude(pk=self.pk).exists():
            sufijo = uuid.uuid4().hex[:4].upper()
            candidato = f"PG-{pref_cat}-{plat_limpia}-{titulo_limpio}-{sufijo}"
        return candidato

    def save(self, *args, **kwargs):
        if not self.sku or not self.sku.strip():
            self.sku = self.generar_sku_automatico()
        else:
            self.sku = self.sku.strip().upper()

        # Si no es videojuego, no aplica formato de videojuego
        if self.categoria != self.Categoria.VIDEOJUEGO:
            self.formato = ""
        elif not self.formato:
            self.formato = self.FormatoJuego.FISICO

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.titulo} ({self.plataforma.nombre})"

    @property
    def estado_stock(self):
        if self.stock_actual == 0:
            return {
                "codigo": "sin_stock",
                "label": "Sin stock",
                "badge_class": "stock-sin-stock",
                "icon": "bi-x-octagon-fill",
            }
        if self.stock_actual <= 5:
            return {
                "codigo": "critico",
                "label": "Stock crítico",
                "badge_class": "stock-critico",
                "icon": "bi-exclamation-triangle-fill",
            }
        if self.stock_actual <= 12:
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

    @property
    def stock_critico(self):
        return self.stock_actual <= 5

    @property
    def precio_formateado(self):
        return f"${self.precio_clp:,}".replace(",", ".") + " CLP"


class Venta(models.Model):
    producto = models.ForeignKey(
        Producto, on_delete=models.PROTECT, related_name="ventas"
    )
    vendedor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="ventas_registradas",
    )
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario_clp = models.PositiveIntegerField()
    total_clp = models.PositiveIntegerField()
    fecha_venta = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_venta"]

    def __str__(self):
        return f"Venta #{self.id} - {self.producto.titulo} x{self.cantidad}"