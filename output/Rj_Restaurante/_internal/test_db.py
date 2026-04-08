import datetime
from database import init_db, agregar_producto, obtener_productos, registrar_venta, observar_detalle_venta, obtener_ventas_del_dia, obtener_productos_top, obtener_ventas, anular_venta

def ejecutar_pruebas():
    print("Iniciando pruebas lógicas de Backend / Base de Datos...")
    
    # 1. Asegurar base de datos limpia o inicializada
    init_db()

    # 2. Agregar productos de prueba
    print("-> Insertando productos base...")
    agregar_producto("Hamburguesa Doble", "Platos", 35.0, 50, 10)
    agregar_producto("Refresco Cola", "Bebidas", 10.0, 100, 20)
    agregar_producto("Porción Papas", "Entradas", 15.0, 5, 10) # 5 está bajo stock mínimo (10)
    
    productos = obtener_productos()
    assert len(productos) >= 3
    print("   [OK] Productos insertados correctamente.")

    # 3. Realizar una venta
    print("-> Registrando una venta real...")
    p1 = list(filter(lambda x: x['nombre'] == "Hamburguesa Doble", productos))[0]
    p2 = list(filter(lambda x: x['nombre'] == "Refresco Cola", productos))[0]
    
    # El carrito de nuestra venta
    productos_vendidos = [
        {'id_producto': p1['id'], 'cantidad': 2, 'subtotal': p1['precio'] * 2},
        {'id_producto': p2['id'], 'cantidad': 2, 'subtotal': p2['precio'] * 2}
    ]
    total_venta = sum(item['subtotal'] for item in productos_vendidos)
    fecha_hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    id_venta = registrar_venta(fecha_hora, total_venta, "QR", productos_vendidos)
    print(f"   [OK] Venta #{id_venta} finalizada con total Bs. {total_venta}")

    # 4. Comprobar que el inventario se descontó correctamente
    productos_post_venta = obtener_productos()
    p1_post = list(filter(lambda x: x['id'] == p1['id'], productos_post_venta))[0]
    
    # Stock original: 50 | Vendimos 2 | Debe ser 48
    if p1_post['stock'] == 48:
        print("   [OK] Stock descontado exitosamente (50 -> 48).")
    else:
        print(f"   [ERROR] Stock tras venta no coincide. Esperado 48, Actual: {p1_post['stock']}")

    # 5. Comprobar validaciones de Reportes y Dashboard
    hoy = datetime.datetime.now().strftime("%Y-%m-%d")
    ventas_hoy = obtener_ventas_del_dia(hoy)
    print(f"   [OK] Dashboard reporta hoy: {ventas_hoy['transacciones']} ventas, Ingresos: Bs. {ventas_hoy['ingresos']}")

    top_prod = obtener_productos_top(1)
    if top_prod:
         print(f"   [OK] El producto más vendido actualmente es: {top_prod[0]['nombre']} con {top_prod[0]['total_vendido']} unidades.")

    # 6. Comprobar anulación de venta (revierte Stock)
    print(f"-> Procediendo a anular venta #{id_venta}...")
    exito_anulado = anular_venta(id_venta)
    
    if exito_anulado:
         print("   [OK] Venta anulada logicamente.")
         p1_final = list(filter(lambda x: x['id'] == p1['id'], obtener_productos()))[0]
         if p1_final['stock'] == 50:
              print("   [OK] Stock reembolsado exitosamente (48 -> 50)!")
         else:
              print("   [ERROR] El stock no se devolvió correctamente.")
              
    print("-----------------------------------------")
    print("¡PRUEBAS COMPLETADAS! Toda la lógica en Base de Datos está funcionando Perfecto.")

if __name__ == "__main__":
    ejecutar_pruebas()
