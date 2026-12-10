"""Lógica de cálculo de la cuenta de un restaurante (primera versión con float)."""
from dataclasses import dataclass

TASA_IGV = 0.18
PROPINA_MAXIMA = 30
PERSONAS_MAXIMAS = 50


class ErrorDeCuenta(ValueError):
    """Dato inválido ingresado por el usuario."""


@dataclass(frozen=True)
class Item:
    nombre: str
    precio: float
    cantidad: int

    def __post_init__(self):
        if self.cantidad < 1:
            raise ErrorDeCuenta("La cantidad debe ser al menos 1.")


@dataclass(frozen=True)
class Resumen:
    consumo: float
    base_imponible: float
    igv: float
    propina: float
    total: float
    por_persona: list


def a_dinero(texto):
    try:
        valor = float(str(texto).strip().replace(",", "."))
    except ValueError:
        raise ErrorDeCuenta(f"Monto inválido: {texto!r}") from None
    if valor < 0:
        raise ErrorDeCuenta("El monto no puede ser negativo.")
    return valor


def subtotal(items):
    return sum(i.precio * i.cantidad for i in items)


def desglosar_igv(total):
    base = round(total / (1 + TASA_IGV), 2)
    return base, round(total - base, 2)


def calcular_propina(total, porcentaje):
    if not 0 <= porcentaje <= PROPINA_MAXIMA:
        raise ErrorDeCuenta("La propina debe estar entre 0 % y 30 %.")
    return round(total * porcentaje / 100, 2)


def dividir(total, personas):
    if not 1 <= personas <= PERSONAS_MAXIMAS:
        raise ErrorDeCuenta("Las personas deben estar entre 1 y 50.")
    return [round(total / personas, 2)] * personas


def calcular_cuenta(items, propina_porcentaje=0, personas=1):
    consumo = subtotal(items)
    base, igv = desglosar_igv(consumo)
    propina = calcular_propina(consumo, propina_porcentaje)
    total = consumo + propina
    return Resumen(consumo, base, igv, propina, total, dividir(total, personas))
