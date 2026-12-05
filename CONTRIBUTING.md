# Guía de Contribución — Pixel-Gear

## Flujo de trabajo con Git
1. Mantén la rama `main` estable y funcional.
2. Crea ramas para cambios nuevos si lo deseas (`feat/...`, `fix/...`, `docs/...`) y fusiónalas a `main`.
3. Haz **commits atómicos** con mensajes claros (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

## Normas importantes
- Nunca subas `.env` ni credenciales reales; usa `.env.example`.
- Ejecuta `python manage.py check` antes de hacer `push`.
- Actualiza `/db/script.sql` si cambia la estructura de tablas o los datos semilla.