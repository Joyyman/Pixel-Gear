from django import forms
from .models import Plataforma, Producto


class ProductoForm(forms.ModelForm):
    nueva_plataforma = forms.CharField(
        required=False,
        label="Nueva plataforma",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ej: Nintendo Switch 2, Steam Deck...",
            }
        ),
    )

    class Meta:
        model = Producto
        exclude = ["creado_en", "actualizado_en"]
        widgets = {
            "sku": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Automático si se deja vacío",
                }
            ),
            "titulo": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ej: Assassin's Creed Shadows",
                    "required": True,
                }
            ),
            "categoria": forms.Select(
                attrs={
                    "class": "form-select",
                    "required": True,
                }
            ),
            "formato": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "plataforma": forms.Select(
                attrs={
                    "class": "form-select",
                    "required": True,
                }
            ),
            "edicion_especial": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Opcional (Ej: Edición Coleccionista)",
                }
            ),
            "condicion": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "stock_actual": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 0,
                    "step": 1,
                    "required": True,
                }
            ),
            "precio_clp": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 0,
                    "step": 1,
                    "placeholder": "Ej: 40000",
                    "required": True,
                }
            ),
            "imagen": forms.ClearableFileInput(
                attrs={
                    "class": "form-control",
                    "accept": "image/*",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if "plataforma" in self.fields:
            self.fields["plataforma"].queryset = Plataforma.objects.order_by("nombre")
            self.fields["plataforma"].empty_label = "Selecciona una plataforma..."

        for campo in ["titulo", "categoria", "plataforma", "stock_actual", "precio_clp", "imagen"]:
            if campo in self.fields:
                self.fields[campo].required = True

    def clean_stock_actual(self):
        stock = self.cleaned_data.get("stock_actual")
        if stock is None or int(stock) < 0:
            raise forms.ValidationError("El stock actual debe ser 0 o mayor.")
        return int(stock)

    def clean_precio_clp(self):
        precio = self.cleaned_data.get("precio_clp")
        if precio is None or int(precio) < 0:
            raise forms.ValidationError("El precio en CLP debe ser 0 o mayor.")
        return int(precio)

    def clean(self):
        cleaned_data = super().clean()

        plataforma = cleaned_data.get("plataforma")
        nueva_plataforma = (cleaned_data.get("nueva_plataforma") or "").strip()
        if not plataforma and not nueva_plataforma:
            self.add_error(
                "plataforma",
                "Selecciona una plataforma o escribe una nueva plataforma.",
            )

        imagen = cleaned_data.get("imagen")
        tiene_imagen_existente = bool(
            self.instance and self.instance.pk and self.instance.imagen
        )
        if not imagen and not tiene_imagen_existente:
            self.add_error(
                "imagen",
                "La imagen del producto es obligatoria.",
            )

        return cleaned_data