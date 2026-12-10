"""Pruebas unitarias de la lógica de cálculo de la cuenta.

Principios aplicados:
- Patrón AAA (Arrange, Act, Assert) en cada prueba.
- Partición de equivalencia: una entrada válida y una inválida por cada regla.
- Análisis de valores límite: mínimos y máximos permitidos y el valor siguiente.
- Cada prueba verifica un solo comportamiento y es independiente de las demás.
"""
from decimal import Decimal

import pytest

from cuenta.calculadora import (
    ErrorDeCuenta,
    Item,
    a_dinero,
    calcular_cuenta,
    calcular_propina,
    desglosar_igv,
    dividir,
    subtotal,
)


# --- CP-01 a CP-03: conversión de montos ingresados por el usuario ---

@pytest.mark.parametrize("texto, esperado", [
    ("12.50", Decimal("12.50")),
    ("12,50", Decimal("12.50")),   # coma decimal usada en Perú
    ("0", Decimal("0.00")),        # valor límite inferior
])
def test_cp01_a_dinero_acepta_montos_validos(texto, esperado):
    assert a_dinero(texto) == esperado


@pytest.mark.parametrize("texto", ["", "abc", "1.2.3", "NaN", "Infinity"])
def test_cp02_a_dinero_rechaza_texto_no_numerico(texto):
    with pytest.raises(ErrorDeCuenta):
        a_dinero(texto)


def test_cp03_a_dinero_rechaza_montos_negativos():
    with pytest.raises(ErrorDeCuenta):
        a_dinero("-0.01")


# --- CP-04 a CP-07: subtotal de consumos ---

def test_cp04_subtotal_de_cuenta_vacia_es_cero():
    assert subtotal([]) == Decimal("0.00")


def test_cp05_subtotal_multiplica_precio_por_cantidad():
    # Arrange
    items = [Item("Lomo saltado", Decimal("25.00"), 2), Item("Chicha", Decimal("8.50"), 1)]
    # Act
    total = subtotal(items)
    # Assert
    assert total == Decimal("58.50")


def test_cp06_subtotal_suma_centimos_sin_error_de_redondeo():
    # Experimento E1: 0.10 + 0.20 debe ser exactamente 0.30 soles.
    items = [Item("Pan", a_dinero("0.10"), 1), Item("Mantequilla", a_dinero("0.20"), 1)]
    assert subtotal(items) == Decimal("0.30")


@pytest.mark.parametrize("cantidad", [0, -1])
def test_cp07_item_rechaza_cantidad_menor_a_uno(cantidad):
    with pytest.raises(ErrorDeCuenta):
        Item("Ceviche", Decimal("30.00"), cantidad)


# --- CP-08 y CP-09: IGV incluido en el precio (18 %) ---

def test_cp08_desglose_igv_de_118_soles():
    assert desglosar_igv(Decimal("118.00")) == (Decimal("100.00"), Decimal("18.00"))


def test_cp09_base_mas_igv_reconstruye_el_total():
    base, igv = desglosar_igv(Decimal("10.00"))
    assert base + igv == Decimal("10.00")


# --- CP-10 a CP-11: propina entre 0 % y 30 % ---

@pytest.mark.parametrize("porcentaje, esperado", [
    (0, Decimal("0.00")),     # límite inferior
    (10, Decimal("10.00")),   # valor típico
    (30, Decimal("30.00")),   # límite superior
])
def test_cp10_propina_dentro_del_rango(porcentaje, esperado):
    assert calcular_propina(Decimal("100.00"), porcentaje) == esperado


@pytest.mark.parametrize("porcentaje", [-1, 31])
def test_cp11_propina_fuera_del_rango_es_rechazada(porcentaje):
    with pytest.raises(ErrorDeCuenta):
        calcular_propina(Decimal("100.00"), porcentaje)


# --- CP-12 a CP-14: división de la cuenta entre comensales (1 a 50) ---

def test_cp12_division_exacta_entre_dos():
    assert dividir(Decimal("100.00"), 2) == [Decimal("50.00"), Decimal("50.00")]


def test_cp13_division_no_pierde_centimos():
    # Experimento E2: 100 / 3 = 33.333... ; la suma de las partes debe ser 100.00.
    partes = dividir(Decimal("100.00"), 3)
    assert sum(partes) == Decimal("100.00")
    assert partes == [Decimal("33.34"), Decimal("33.33"), Decimal("33.33")]


@pytest.mark.parametrize("personas", [0, 51])
def test_cp14_division_rechaza_personas_fuera_de_rango(personas):
    with pytest.raises(ErrorDeCuenta):
        dividir(Decimal("100.00"), personas)


# --- CP-15: flujo completo de la cuenta ---

def test_cp15_calcular_cuenta_completa():
    items = [Item("Lomo saltado", Decimal("25.00"), 2), Item("Inca Kola", Decimal("9.00"), 2)]
    r = calcular_cuenta(items, propina_porcentaje=10, personas=4)
    assert r.consumo == Decimal("68.00")
    assert r.base_imponible + r.igv == Decimal("68.00")
    assert r.propina == Decimal("6.80")
    assert r.total == Decimal("74.80")
    assert r.por_persona == [Decimal("18.70")] * 4
