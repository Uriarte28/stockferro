import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from db import obtener_conexion
from inventario import registrar_movimiento, StockInsuficiente

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")


def consultar(sql, params=None):
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    finally:
        conexion.close()


@app.route("/")
def inicio():
    return "¡StockFerro funcionando!"


@app.route("/productos")
def productos():
    lista = consultar("""
        SELECT p.codigo, p.nombre, c.nombre AS categoria,
               p.precio_venta, p.stock_actual, p.stock_minimo
        FROM productos p
        JOIN categorias c ON c.id = p.categoria_id
        ORDER BY p.nombre
    """)
    return render_template("productos.html", productos=lista)


@app.route("/movimientos/nuevo", methods=["GET", "POST"])
def movimiento_nuevo():
    if request.method == "POST":
        try:
            producto_id = int(request.form["producto_id"])
            tipo = request.form["tipo"]
            cantidad = int(request.form["cantidad"])
            proveedor_id = request.form.get("proveedor_id") or None
            if tipo == "SALIDA" or proveedor_id is None:
                proveedor_id = None
            else:
                proveedor_id = int(proveedor_id)

            registrar_movimiento(
                producto_id, tipo, cantidad, usuario_id=1, proveedor_id=proveedor_id
            )
            flash("Movimiento registrado correctamente.", "ok")
        except (StockInsuficiente, ValueError) as error:
            flash(str(error), "error")
        return redirect(url_for("movimiento_nuevo"))

    lista_productos = consultar(
        "SELECT id, codigo, nombre, stock_actual FROM productos ORDER BY nombre"
    )
    lista_proveedores = consultar("SELECT id, nombre FROM proveedores ORDER BY nombre")
    return render_template(
        "movimiento_nuevo.html",
        productos=lista_productos,
        proveedores=lista_proveedores,
    )


if __name__ == "__main__":
    app.run(debug=True)