"""Aplicación web Flask: formulario de pedido y resumen de la cuenta."""
from flask import Flask, jsonify, render_template, request

from cuenta.calculadora import ErrorDeCuenta, Item, calcular_cuenta
from cuenta.carta import CANTIDAD_MAXIMA, CARTA, por_categoria


def entero(texto, campo, minimo, maximo):
    try:
        valor = int(str(texto).strip() or "0")
    except ValueError:
        raise ErrorDeCuenta(f"{campo}: ingrese un número entero.") from None
    if not minimo <= valor <= maximo:
        raise ErrorDeCuenta(f"{campo}: debe estar entre {minimo} y {maximo}.")
    return valor


def leer_pedido(formulario):
    """Convierte el formulario en ítems, propina y número de personas."""
    items = []
    for plato in CARTA:
        cantidad = entero(formulario.get(plato.clave, "0"), plato.nombre, 0, CANTIDAD_MAXIMA)
        if cantidad:
            items.append(Item(plato.nombre, plato.precio, cantidad))
    if not items:
        raise ErrorDeCuenta("Agregue al menos un plato o bebida.")
    propina = entero(formulario.get("propina", "0"), "Propina", 0, 30)
    personas = entero(formulario.get("personas", "1"), "Personas", 1, 50)
    return items, propina, personas


def crear_app():
    app = Flask(__name__)

    @app.get("/")
    def inicio():
        return render_template("index.html", carta=por_categoria(), valores={}, resumen=None, error=None)

    @app.post("/")
    def calcular():
        valores = request.form.to_dict()
        try:
            items, propina, personas = leer_pedido(request.form)
            resumen = calcular_cuenta(items, propina, personas)
        except ErrorDeCuenta as e:
            return render_template("index.html", carta=por_categoria(), valores=valores,
                                   resumen=None, error=str(e)), 400
        return render_template("index.html", carta=por_categoria(), valores=valores,
                               resumen=resumen, items=items, propina_pct=propina, error=None)

    @app.get("/salud")
    def salud():
        return jsonify(estado="ok")

    return app


app = crear_app()
