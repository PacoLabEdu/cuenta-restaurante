"""Carta del restaurante: platos y bebidas con precio en soles (IGV incluido)."""
from decimal import Decimal

CARTA = [
    ("lomo", "Lomo saltado", Decimal("25.00")),
    ("aji", "Ají de gallina", Decimal("22.00")),
    ("ceviche", "Ceviche clásico", Decimal("30.00")),
    ("chaufa", "Arroz chaufa", Decimal("20.00")),
    ("picarones", "Picarones", Decimal("10.00")),
    ("chicha", "Chicha morada (jarra)", Decimal("12.00")),
    ("incakola", "Inca Kola 1 L", Decimal("9.00")),
    ("pisco", "Pisco sour", Decimal("18.00")),
]

CANTIDAD_MAXIMA = 20
