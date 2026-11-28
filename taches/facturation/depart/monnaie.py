"""Montants en euros : Decimal, arrondis au centime."""

from decimal import Decimal

CENTIME = Decimal("0.01")
ZERO = Decimal("0.00")


def arrondir(montant: Decimal) -> Decimal:
    """Arrondit au centime.

    Arrondi bancaire (au pair le plus proche), comme le veut la norme comptable : 0,125 -> 0,12.
    """
    return Decimal(montant).quantize(CENTIME)
