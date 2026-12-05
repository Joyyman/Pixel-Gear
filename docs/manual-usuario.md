# Manual de Usuario — Pixel-Gear

Guía operativa para utilizar el sistema **Pixel-Gear** en la gestión de inventario, catálogo gaming, ventas en pesos chilenos (**CLP**) y exportación de reportes en **PDF**.

## 1. Inicio de Sesión y Roles
1. Abre la aplicación en tu navegador e ingresa a **Iniciar sesión**.
2. Introduce tu **Usuario** y **Contraseña** en **Acceso Pixel-Gear** y haz clic en **Ingresar** (por defecto en entorno local: usuario `Joan`, contraseña `admin`).
3. Según tu rol en el sistema:
   * **Administrador:** Gestiona inventario, crea y edita productos/plataformas, registra ventas, elimina artículos, consulta reportes CLP y exporta a PDF.
   * **Operador:** Opera sobre las funciones habilitadas para su perfil (consulta, filtros y registro de ventas según permisos asignados).

## 2. Vista de Inventario, Alertas por Rangos y Filtros
En la **Lista de Inventario Pixel-Gear** verás las tarjetas contadoras y la tabla con precios en **CLP** formateados con separador de miles:
* **0 unidades — Sin stock (Rojo):** Producto agotado.
* **1 a 5 unidades — Stock crítico (Morado):** Requiere reposición inmediata.
* **6 a 12 unidades — Stock bajo (Amarillo):** Nivel preventivo de existencias.
* **13 o más unidades — Stock adecuado (Verde):** Disponibilidad suficiente.

Puedes combinar el buscador (por título o **SKU**) con los filtros de **Plataforma**, **Tipo** y **Estado de stock**, y presionar **Filtrar**.

## 3. Añadir o Editar Productos
Haz clic en **+ Añadir producto** (o en **Editar** en una fila existente):
1. **Identificación y SKU:** Escribe el nombre del producto. El **SKU** se genera automáticamente al guardar si lo dejas vacío (o puedes regenerarlo/editarlo).
2. **Categoría, Formato y Plataforma:**
   * Al elegir **Videojuego**, aparece el selector de **Formato** (*Físico*, *Game-Key Card* o *Código de Descarga*). Si eliges **Consola** o **Accesorio**, se oculta.
   * Selecciona una **Plataforma** existente o escribe una nueva en **Añadir plataforma nueva** para registrarla al guardar.
3. **Inventario, Precio CLP y Detalles:** Indica stock, **Precio (CLP)** (con punto de miles automático), condición y nota opcional.
4. **Imagen referencial:** Selecciona o arrastra una imagen para ver su vista previa sin recorte antes de **Guardar producto**.

## 4. Registrar Ventas, Eliminar y Exportar a PDF
* **Registrar venta:** Ingresa la cantidad en la fila del producto y haz clic en el ícono de carrito. El sistema valida el stock disponible, descuenta unidades de forma atómica en MySQL y registra la venta.
* **Eliminar producto:** Haz clic en **Eliminar**, revisa el nombre y **SKU** en el modal **Confirmar eliminación de producto** y confirma con **Sí, eliminar producto**.
* **Exportar PDF y Reportes CLP:** Usa **Exportar a PDF** para generar el reporte de inventario con su valorización total según stock (`precio_clp` por `stock_actual`), o entra a **Reportes CLP** para revisar ventas consolidadas por rango de fechas.
