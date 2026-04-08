import sqlite3
import os

DB_NAME = "restoadmin.db"

def get_connection():
    # Retorna una conexión a la base de datos
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # Para poder acceder a las columnas por nombre
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Crear tabla de productos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL,
            stock_minimo INTEGER NOT NULL
        )
    ''')

    # Crear tabla de ventas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas (
            id_venta INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_hora TEXT NOT NULL,
            total REAL NOT NULL,
            metodo_pago TEXT NOT NULL,
            estado TEXT NOT NULL
        )
    ''')

    # Crear tabla de detalle de ventas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id_detalle INTEGER PRIMARY KEY AUTOINCREMENT,
            id_venta INTEGER NOT NULL,
            id_producto INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY(id_venta) REFERENCES ventas(id_venta),
            FOREIGN KEY(id_producto) REFERENCES productos(id)
        )
    ''')

    conn.commit()
    conn.close()

# --- CRUD Productos ---

def obtener_productos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos ORDER BY nombre ASC")
    filas = cursor.fetchall()
    conn.close()
    return filas

def agregar_producto(nombre, categoria, precio, stock, stock_minimo):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO productos (nombre, categoria, precio, stock, stock_minimo)
        VALUES (?, ?, ?, ?, ?)
    ''', (nombre, categoria, precio, stock, stock_minimo))
    conn.commit()
    conn.close()

def actualizar_producto(id_prod, nombre, categoria, precio, stock, stock_minimo):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE productos 
        SET nombre=?, categoria=?, precio=?, stock=?, stock_minimo=?
        WHERE id=?
    ''', (nombre, categoria, precio, stock, stock_minimo, id_prod))
    conn.commit()
    conn.close()

def eliminar_producto(id_prod):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE id=?", (id_prod,))
    conn.commit()
    conn.close()

def obtener_productos_bajo_stock():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos WHERE stock <= stock_minimo")
    filas = cursor.fetchall()
    conn.close()
    return filas

# --- Flujo de Ventas ---

def registrar_venta(fecha_hora, total, metodo_pago, productos_vendidos):
    """
    productos_vendidos: lista de dicts [{'id_producto': 1, 'cantidad': 2, 'subtotal': 40.5}]
    Retorna el id_venta de la nueva venta.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Insertar venta principal
        cursor.execute('''
            INSERT INTO ventas (fecha_hora, total, metodo_pago, estado)
            VALUES (?, ?, ?, 'Activa')
        ''', (fecha_hora, total, metodo_pago))
        
        id_venta = cursor.lastrowid

        # Insertar detalles y descontar inventario
        for item in productos_vendidos:
            cursor.execute('''
                INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, subtotal)
                VALUES (?, ?, ?, ?)
            ''', (id_venta, item['id_producto'], item['cantidad'], item['subtotal']))

            cursor.execute('''
                UPDATE productos SET stock = stock - ? WHERE id = ?
            ''', (item['cantidad'], item['id_producto']))

        conn.commit()
        return id_venta
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def obtener_ventas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ventas ORDER BY fecha_hora DESC")
    filas = cursor.fetchall()
    conn.close()
    return filas

def observar_detalle_venta(id_venta):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT d.*, p.nombre as producto_nombre 
        FROM detalle_ventas d
        JOIN productos p ON d.id_producto = p.id
        WHERE d.id_venta=?
    ''', (id_venta,))
    filas = cursor.fetchall()
    conn.close()
    return filas

def anular_venta(id_venta):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Verificar estado actual
        cursor.execute("SELECT estado FROM ventas WHERE id_venta=?", (id_venta,))
        row = cursor.fetchone()
        if not row or row['estado'] == 'Anulada':
            return False
            
        # Cambiar el estado
        cursor.execute("UPDATE ventas SET estado='Anulada' WHERE id_venta=?", (id_venta,))
        
        # Recuperar stock
        cursor.execute("SELECT id_producto, cantidad FROM detalle_ventas WHERE id_venta=?", (id_venta,))
        detalles = cursor.fetchall()
        for d in detalles:
            cursor.execute("UPDATE productos SET stock = stock + ? WHERE id=?", (d['cantidad'], d['id_producto']))
            
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def obtener_ventas_del_dia(fecha):
    # fecha en formato YYYY-MM-DD
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT SUM(total) as ingresos, COUNT(id_venta) as transacciones
        FROM ventas 
        WHERE fecha_hora LIKE ? AND estado='Activa'
    ''', (f"{fecha}%",))
    fila = cursor.fetchone()
    conn.close()
    return fila

def obtener_reporte_ventas(fecha_inicio, fecha_fin):
    # Entre fecha_inicio y fecha_fin inclusivo
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT substr(fecha_hora, 1, 10) as fecha, SUM(total) as ingresos
        FROM ventas 
        WHERE fecha_hora >= ? AND fecha_hora <= ? AND estado='Activa'
        GROUP BY substr(fecha_hora, 1, 10)
        ORDER BY fecha ASC
    ''', (f"{fecha_inicio} 00:00:00", f"{fecha_fin} 23:59:59"))
    filas = cursor.fetchall()
    conn.close()
    return filas

def obtener_productos_top(limite=5):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.nombre, p.categoria, SUM(d.cantidad) as total_vendido
        FROM detalle_ventas d
        JOIN ventas v ON d.id_venta = v.id_venta
        JOIN productos p ON d.id_producto = p.id
        WHERE v.estado = 'Activa'
        GROUP BY p.id
        ORDER BY total_vendido DESC
        LIMIT ?
    ''', (limite,))
    filas = cursor.fetchall()
    conn.close()
    return filas
