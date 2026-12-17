from db import obtener_conexion


class StockInsuficiente(Exception):
    pass


def registrar_movimiento(producto_id, tipo, cantidad, usuario_id, proveedor_id=None):
    if tipo not in ("ENTRADA", "SALIDA"):
        raise ValueError("Tipo de movimiento no válido")
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero")

    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT stock_actual FROM productos WHERE id = %s FOR UPDATE",
                (producto_id,),
            )
            producto = cursor.fetchone()
            if producto is None:
                raise ValueError("El producto no existe")

            if tipo == "SALIDA" and producto["stock_actual"] < cantidad:
                raise StockInsuficiente(
                    f"Stock insuficiente: hay {producto['stock_actual']} y pides {cantidad}"
                )

            cursor.execute(
                "INSERT INTO movimientos "
                "(producto_id, tipo, cantidad, usuario_id, proveedor_id) "
                "VALUES (%s, %s, %s, %s, %s)",
                (producto_id, tipo, cantidad, usuario_id, proveedor_id),
            )

            signo = 1 if tipo == "ENTRADA" else -1
            cursor.execute(
                "UPDATE productos SET stock_actual = stock_actual + %s WHERE id = %s",
                (signo * cantidad, producto_id),
            )
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()