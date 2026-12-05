# Pixel-Gear — Sistema de Gestión de Inventario

Aplicación web en Django para gestionar el inventario de videojuegos, consolas, accesorios y códigos/tarjetas de Pixel-Gear, con alertas de stock, formato en pesos chilenos (CLP) y exportación a PDF con logo corporativo.

## Estructura principal
- `inventario/`: vistas, formularios, modelos y rutas de inventario.
- `templates/inventario/`: plantillas HTML responsivas y plantilla de reporte PDF.
- `static/img/logo.jpg`: logotipo institucional.
- `db/script.sql`: script SQL de creación de base de datos y datos de prueba (`seed`).
- `docs/db/`: documentación y diagrama Entidad-Relación (ER).

## Ejecución local
1. Crea y activa el entorno virtual (`venv`) e instala las dependencias de Python.
2. Copia `.env.example` a `.env` y configura tus variables locales sin subir `.env` al repositorio.
3. Ejecuta `db/script.sql` en MySQL o aplica migraciones con `python manage.py migrate`.
4. Verifica el proyecto con `python manage.py check` e inicia con `python manage.py runserver`.