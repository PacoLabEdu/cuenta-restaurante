"""Lógica de cálculo de la cuenta de un restaurante.

Los montos se manejan con Decimal (aritmética decimal exacta) y se redondean
al céntimo con ROUND_HALF_UP, como en un comprobante de pago.
"""
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

TASA_IGV = Decimal("0.18")
CENTIMO = Decimal("0.01")
PROPINA_MAXIMA = 30
PERSONAS_MAXIMAS = 50


class ErrorDeCuenta(ValueError):
    """Dato inválido ingresado por el usuario."""


def redondear(monto):
    return Decimal(monto).quantize(CENTIMO, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Item:
    nombre: str
    precio: Decimal
    cantidad: int

    def __post_init__(self):
        if self.cantidad < 1:
            raise ErrorDeCuenta("La cantidad debe ser al menos 1.")

    @property
    def importe(self):
        return self.precio * self.cantidad


@dataclass(frozen=True)
class Resumen:
    consumo: Decimal
    base_imponible: Decimal
    igv: Decimal
    propina: Decimal
    total: Decimal
    por_persona: list


def a_dinero(texto):
    """Convierte el texto ingresado (punto o coma decimal) en soles."""
    try:
        valor = Decimal(str(texto).strip().replace(",", "."))
    except InvalidOperation:
        raise ErrorDeCuenta(f"Monto inválido: {texto!r}") from None
    if not valor.is_finite():
        raise ErrorDeCuenta(f"Monto inválido: {texto!r}")
    if valor < 0:
        raise ErrorDeCuenta("El monto no puede ser negativo.")
    return redondear(valor)


def subtotal(items):
    return redondear(sum((i.importe for i in items), Decimal("0")))


def desglosar_igv(total):
    """Separa la base imponible y el IGV de un total que ya incluye el impuesto."""
    base = redondear(total / (1 + TASA_IGV))
    return base, total - base


def calcular_propina(total, porcentaje):
    if not 0 <= porcentaje <= PROPINA_MAXIMA:
        raise ErrorDeCuenta("La propina debe estar entre 0 % y 30 %.")
    return redondear(total * Decimal(porcentaje) / 100)


def dividir(total, personas):
    if not 1 <= personas <= PERSONAS_MAXIMAS:
        raise ErrorDeCuenta("Las personas deben estar entre 1 y 50.")
    # Reparto exacto: todos pagan la parte truncada al céntimo y los céntimos
    # sobrantes se asignan uno a uno a las primeras personas.
    centimos = int(total / CENTIMO)
    parte, sobrante = divmod(centimos, personas)
    return [(parte + (1 if i < sobrante else 0)) * CENTIMO for i in range(personas)]


def calcular_cuenta(items, propina_porcentaje=0, personas=1):
    consumo = subtotal(items)
    base, igv = desglosar_igv(consumo)
    propina = calcular_propina(consumo, propina_porcentaje)
    total = consumo + propina
    return Resumen(consumo, base, igv, propina, total, dividir(total, personas))
