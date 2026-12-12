"""Carta del restaurante: platos y bebidas con precio en soles (IGV incluido)."""
from dataclasses import dataclass
from decimal import Decimal

CANTIDAD_MAXIMA = 20


@dataclass(frozen=True)
class Plato:
    clave: str
    nombre: str
    precio: Decimal
    categoria: str


CARTA = [
    Plato("lomo", "Lomo saltado", Decimal("25.00"), "Platos de fondo"),
    Plato("aji", "Ají de gallina", Decimal("22.00"), "Platos de fondo"),
    Plato("ceviche", "Ceviche clásico", Decimal("30.00"), "Platos de fondo"),
    Plato("chaufa", "Arroz chaufa", Decimal("20.00"), "Platos de fondo"),
    Plato("chicha", "Chicha morada (jarra)", Decimal("12.00"), "Bebidas"),
    Plato("incakola", "Inca Kola 1 L", Decimal("9.00"), "Bebidas"),
    Plato("pisco", "Pisco sour", Decimal("18.00"), "Bebidas"),
    Plato("picarones", "Picarones", Decimal("10.00"), "Postres"),
]


def por_categoria():
    """Agrupa la carta por categoría conservando el orden de aparición."""
    grupos = {}
    for plato in CARTA:
        grupos.setdefault(plato.categoria, []).append(plato)
    return grupos
