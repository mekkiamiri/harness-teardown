"""Montants en euros : Decimal, arrondis au centime."""

from decimal import ROUND_HALF_UP, Decimal

CENTIME = Decimal("0.01")
ZERO = Decimal("0.00")


def arrondir(montant: Decimal) -> Decimal:
    """Arrondit au centime, au demi supérieur (0,125 -> 0,13)."""
    return Decimal(montant).quantize(CENTIME, rounding=ROUND_HALF_UP)
