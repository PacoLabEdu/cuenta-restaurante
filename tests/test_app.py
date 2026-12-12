"""Pruebas de integración de la interfaz web con el cliente de pruebas de Flask."""
import pytest

from cuenta.app import crear_app


@pytest.fixture
def cliente():
    app = crear_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_cp16_pagina_inicial_muestra_la_carta(cliente):
    r = cliente.get("/")
    assert r.status_code == 200
    assert "Lomo saltado" in r.get_data(as_text=True)


def test_cp17_pedido_valido_muestra_el_resumen(cliente):
    r = cliente.post("/", data={"lomo": "2", "incakola": "2", "propina": "10", "personas": "4"})
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "S/ 68.00" in html   # consumo
    assert "S/ 74.80" in html   # total con propina
    assert html.count("S/ 18.70") == 4


def test_cp18_pedido_vacio_es_rechazado(cliente):
    r = cliente.post("/", data={"propina": "10", "personas": "2"})
    assert r.status_code == 400
    assert "Agregue al menos un plato" in r.get_data(as_text=True)


@pytest.mark.parametrize("campo, valor", [("personas", "0"), ("propina", "31"), ("lomo", "21"), ("lomo", "abc")])
def test_cp19_datos_invalidos_responden_400(cliente, campo, valor):
    datos = {"lomo": "1", "propina": "10", "personas": "2"}
    datos[campo] = valor
    r = cliente.post("/", data=datos)
    assert r.status_code == 400
    assert 'role="alert"' in r.get_data(as_text=True)


def test_cp20_endpoint_de_salud(cliente):
    r = cliente.get("/salud")
    assert r.status_code == 200
    assert r.get_json() == {"estado": "ok"}


def test_cp21_el_pago_por_persona_se_rotula_con_nombre_completo(cliente):
    r = cliente.post("/", data={"lomo": "2", "ceviche": "1", "propina": "10", "personas": "3"})
    html = r.get_data(as_text=True)
    assert all(f"Persona {n}" in html for n in (1, 2, 3))
    assert "Persona 4" not in html
