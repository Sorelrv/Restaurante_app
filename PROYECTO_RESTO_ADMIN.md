# Especificaciones Técnicas: Sistema de Gestión de Restaurante (RestoAdmin)

## 1. Visión del Proyecto
Desarrollar una aplicación de escritorio **local, rápida y robusta** para la administración de un restaurante pequeño. El sistema debe ser totalmente independiente de internet y resistente a actualizaciones del sistema operativo Windows.

## 2. Requisitos de Entorno y Estabilidad
* **SO:** Windows 10 y versiones superiores.
* **Arquitectura:** Aplicación Standalone (Ejecutable único `.exe`).
* **Persistencia:** Base de datos local incrustada.
* **Regra de Oro:** El sistema debe ser "autocontenido"; ninguna actualización de paquetes externos o del sistema debe romper la lógica del negocio.

## 3. Stack Tecnológico Seleccionado
* **Lenguaje:** Python 3.x.
* **Interfaz Gráfica (GUI):** Tkinter (Librería nativa de Python para máxima compatibilidad).
* **Base de Datos:** SQLite 3 (Archivo local `.db`).
* **Distribución:** PyInstaller (Empaquetado en un solo archivo para evitar instalaciones de dependencias en la PC del cliente).

## 4. Estructura de Módulos (Orden de Flujo)

### I. Dashboard (Pantalla Principal - El "Hoy")
* **Función:** Visualización inmediata del estado actual del negocio.
* **Datos Clave:** Total de ventas del día (Bs.), cantidad de transacciones y alertas de stock crítico.
* **Objetivo:** Control operativo minuto a minuto.

### II. Inventario y Menú (El Corazón del Sistema)
* **Función:** Registro maestro de productos, platos y precios.
* **Campos:** ID, Nombre, Categoría, Precio de Venta, Stock Actual, Stock Mínimo (Alerta).
* **Lógica:** Este módulo alimenta al POS. Si un ítem no está aquí, no existe para la venta.

### III. Ventas / POS (Punto de Venta)
* **Función:** Interfaz rápida para registrar pedidos y cobros.
* **Acciones:** Selección de productos (jalados del Inventario), cálculo automático de total, selección de método de pago (Efectivo/QR).
* **Seguridad:** Registro instantáneo en la base de datos para evitar pérdida de datos por cortes de luz.

### IV. Control de Ventas (Auditoría)
* **Función:** Historial cronológico de transacciones.
* **Detalle:** Listado de tickets, capacidad de ver el detalle de cada venta y opción de anulación controlada.

### V. Reportes Semanales (Estrategia)
* **Función:** Análisis de rendimiento histórico.
* **Visualización:** Comparativa de ventas por días de la semana y reporte de los productos más rentables.

## 5. Diseño de Base de Datos (Tablas SQLite)

1.  **`productos`**: `id`, `nombre`, `categoria`, `precio`, `stock`, `stock_minimo`.
2.  **`ventas`**: `id_venta`, `fecha_hora`, `total`, `metodo_pago`, `estado` (Activa/Anulada).
3.  **`detalle_ventas`**: `id_detalle`, `id_venta`, `id_producto`, `cantidad`, `subtotal`.

## 6. Reglas de Interfaz
* **Modo Oscuro:** Para reducir la fatiga visual del personal.
* **Navegación Lateral:** Menú fijo a la izquierda para cambio rápido entre módulos.
* **Confirmaciones:** El sistema siempre pedirá confirmación antes de guardar una venta o borrar un producto.