from django.db import models


class Plataforma(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    CATEGORIA_CHOICES = [
        ("VIDEOJUEGO", "Videojuego"),
        ("CONSOLA", "Consola"),
        ("ACCESORIO", "Accesorio"),
        ("COLECCIONABLE", "Coleccionable"),
    ]

    FORMATO_CHOICES = [
        ("", "—"),
        ("FISICO", "Físico"),
        ("DIGITAL", "Digital"),
        ("GAME_KEY_CARD", "Game-Key Card"),
    ]

    CONDICION_CHOICES = [
        ("NUEVO", "Nuevo"),
        ("USADO", "Usado"),
        ("REACONDICIONADO", "Reacondicionado"),
    ]

    sku = models.CharField(max_length=40, unique=True, blank=True)
    titulo = models.CharField(max_length=180)
    categoria = models.CharField(
        max_length=30, choices=CATEGORIA_CHOICES, default="VIDEOJUEGO"
    )
    formato = models.CharField(
        max_length=30, choices=FORMATO_CHOICES, blank=True, default=""
    )
    plataforma = models.ForeignKey(
        Plataforma, on_delete=models.PROTECT, related_name="productos"
    )
    edicion_especial = models.CharField(max_length=120, blank=True, default="")
    condicion = models.CharField(
        max_length=30, choices=CONDICION_CHOICES, blank=True, default="NUEVO"
    )
    stock_actual = models.PositiveIntegerField(default=0)
    precio_clp = models.PositiveIntegerField(default=0)
    imagen = models.ImageField(upload_to="productos/", blank=False, null=False)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id", "titulo"]

    @property
    def imagen_url(self):
        if self.imagen:
            try:
                return self.imagen.url
            except ValueError:
                return ""
        return ""

    def __str__(self):
        return f"{self.titulo} ({self.sku})"