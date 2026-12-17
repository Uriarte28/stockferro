from flask import Flask, render_template
from db import obtener_conexion

app = Flask(__name__)

@app.route("/")
def inicio():
    return "¡StockFerro funcionando!"

@app.route("/productos")
def productos():
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT p.codigo, p.nombre, c.nombre AS categoria,
                       p.precio_venta, p.stock_actual, p.stock_minimo
                FROM productos p
                JOIN categorias c ON c.id = p.categoria_id
                ORDER BY p.nombre
            """)
            lista = cursor.fetchall()
    finally:
        conexion.close()
    return render_template("productos.html", productos=lista)

if __name__ == "__main__":
    app.run(debug=True)