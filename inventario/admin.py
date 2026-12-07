from django.contrib import admin
from .models import Plataforma, Producto


@admin.register(Plataforma)
class PlataformaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre")
    search_fields = ("nombre",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("sku", "titulo", "categoria", "plataforma", "stock_actual", "precio_clp")
    list_filter = ("categoria", "plataforma", "condicion")
    search_fields = ("sku", "titulo", "edicion_especial")
    