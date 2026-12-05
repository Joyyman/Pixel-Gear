from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from inventario.models import Plataforma, Producto


class Command(BaseCommand):
    help = "Crea grupos de roles, plataformas y datos iniciales de Pixel-Gear."

    def handle(self, *args, **options):
        admin_group, _ = Group.objects.get_or_create(name="Administrador")
        op_group, _ = Group.objects.get_or_create(name="Operador")

        if not User.objects.filter(username="operador1").exists():
            op_user = User.objects.create_user(
                "operador1", "operador@pixelgear.cl", "PixelGear2026!"
            )
            op_user.groups.add(op_group)

        for user in User.objects.filter(is_superuser=True):
            user.groups.add(admin_group)

        plataformas = {}
        for nombre, fab in [
            ("Nintendo Switch 1", "Nintendo"),
            ("Nintendo Switch 2", "Nintendo"),
            ("PS4", "Sony"),
            ("PS5", "Sony"),
            ("XBOX", "Microsoft"),
        ]:
            obj, _ = Plataforma.objects.get_or_create(
                nombre=nombre, defaults={"fabricante": fab}
            )
            plataformas[nombre] = obj

        muestras = [
            {
                "sku": "PG-JUE-PS5-RE4R-0001",
                "titulo": "Resident Evil 4 Remake",
                "categoria": Producto.Categoria.VIDEOJUEGO,
                "formato": Producto.FormatoJuego.FISICO,
                "plataforma": plataformas["PS5"],
                "condicion": Producto.Condicion.NUEVO,
                "precio_clp": 45990,
                "stock_actual": 15,
            },
            {
                "sku": "PG-JUE-NSW2-MK9-0002",
                "titulo": "Mario Kart World",
                "categoria": Producto.Categoria.VIDEOJUEGO,
                "formato": Producto.FormatoJuego.GAME_KEY_CARD,
                "plataforma": plataformas["Nintendo Switch 2"],
                "condicion": Producto.Condicion.NUEVO,
                "precio_clp": 69990,
                "stock_actual": 9,
            },
            {
                "sku": "PG-JUE-NSW1-ZLD-0003",
                "titulo": "The Legend of Zelda: Echoes of Wisdom",
                "categoria": Producto.Categoria.VIDEOJUEGO,
                "formato": Producto.FormatoJuego.CODIGO_DESCARGA,
                "plataforma": plataformas["Nintendo Switch 1"],
                "condicion": Producto.Condicion.NUEVO,
                "precio_clp": 54990,
                "stock_actual": 4,
            },
            {
                "sku": "PG-ACC-XBOX-MND-0004",
                "titulo": "Control Inalámbrico Xbox Carbon Black",
                "categoria": Producto.Categoria.ACCESORIO,
                "formato": "",
                "plataforma": plataformas["XBOX"],
                "condicion": Producto.Condicion.NUEVO,
                "precio_clp": 64990,
                "stock_actual": 0,
            },
        ]

        for data in muestras:
            Producto.objects.get_or_create(sku=data["sku"], defaults=data)

        self.stdout.write(
            self.style.SUCCESS("Datos iniciales y plataformas Pixel-Gear listos.")
        )