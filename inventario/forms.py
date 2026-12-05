import re
from django import forms
from .models import Plataforma, Producto


class PrecioCLPField(forms.IntegerField):
    def to_python(self, value):
        if value is None or value == "":
            return None
        if isinstance(value, int):
            return value
        limpio = re.sub(r"[^\d]", "", str(value))
        if not limpio:
            raise forms.ValidationError("Ingresa un precio válido en CLP (ej. 45.990).")
        return int(limpio)


class ProductoForm(forms.ModelForm):
    precio_clp = PrecioCLPField(
        min_value=1,
        error_messages={
            "required": "El precio en CLP es obligatorio.",
            "min_value": "El precio en CLP debe ser mayor a $0.",
            "invalid": "Ingresa un monto numérico válido en CLP.",
        },
        widget=forms.TextInput(
            attrs={
                "class": "form-control precio-clp-input",
                "inputmode": "numeric",
                "placeholder": "Ej. 45.990",
                "autocomplete": "off",
            }
        ),
    )
    nueva_plataforma = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ej. Nintendo Switch 2, Steam Deck...",
            }
        ),
    )

    class Meta:
        model = Producto
        fields = [
            "imagen",
            "titulo",
            "sku",
            "categoria",
            "formato",
            "plataforma",
            "nueva_plataforma",
            "stock_actual",
            "precio_clp",
            "condicion",
            "edicion_especial",
        ]
        error_messages = {
            "titulo": {
                "required": "Debes ingresar el nombre del producto.",
            },
            "stock_actual": {
                "required": "Indica las unidades en stock.",
                "min_value": "El stock no puede ser negativo.",
                "invalid": "Ingresa un número entero válido de unidades.",
            },
        }
        widgets = {
            "imagen": forms.ClearableFileInput(
                attrs={
                    "class": "form-control",
                    "accept": "image/*",
                    "id": "id_imagen_input",
                }
            ),
            "titulo": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ej. Zelda: Tears of the Kingdom",
                    "id": "id_titulo",
                }
            ),
            "sku": forms.TextInput(
                attrs={
                    "class": "form-control text-uppercase",
                    "placeholder": "Se genera automáticamente si lo dejas vacío",
                    "id": "id_sku",
                }
            ),
            "categoria": forms.Select(
                attrs={"class": "form-select", "id": "id_categoria"}
            ),
            "formato": forms.Select(
                attrs={"class": "form-select", "id": "id_formato"}
            ),
            "plataforma": forms.Select(
                attrs={"class": "form-select", "id": "id_plataforma"}
            ),
            "stock_actual": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 0,
                    "step": 1,
                    "id": "id_stock_actual",
                }
            ),
            "condicion": forms.Select(attrs={"class": "form-select"}),
            "edicion_especial": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Opcional (Ej. Collector's Edition)",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["sku"].required = False
        self.fields["plataforma"].required = False
        self.fields["formato"].choices = [("", "---------")] + list(
            Producto.FormatoJuego.choices
        )
        if self.instance and self.instance.pk and self.instance.precio_clp is not None:
            self.initial["precio_clp"] = f"{int(self.instance.precio_clp):,}".replace(
                ",", "."
            )

    def clean(self):
        cleaned = super().clean()
        categoria = cleaned.get("categoria")
        formato = cleaned.get("formato")
        plataforma = cleaned.get("plataforma")
        nueva_plat = (cleaned.get("nueva_plataforma") or "").strip()

        if nueva_plat:
            plat_obj, _ = Plataforma.objects.get_or_create(
                nombre__iexact=nueva_plat,
                defaults={"nombre": nueva_plat, "fabricante": "Personalizada"},
            )
            cleaned["plataforma"] = plat_obj
        elif not plataforma:
            self.add_error(
                "plataforma",
                "Selecciona una plataforma o escribe un nombre en 'Añadir plataforma'.",
            )

        if categoria == Producto.Categoria.VIDEOJUEGO and not formato:
            self.add_error(
                "formato",
                "Selecciona el formato del videojuego (Físico, Game-Key Card o Código de Descarga).",
            )
        elif categoria != Producto.Categoria.VIDEOJUEGO:
            cleaned["formato"] = ""

        return cleaned