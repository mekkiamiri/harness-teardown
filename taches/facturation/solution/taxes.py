"""Ventilation de la TVA par taux."""

from decimal import Decimal

from catalogue import TAUX
from monnaie import arrondir


def ventiler(lignes) -> dict:
    """lignes : [(nom_du_taux, net_ht)]. TVA calculée sur la somme des nets de chaque taux, puis arrondie."""
    bases: dict[str, Decimal] = {}
    for taux, net in lignes:
        bases[taux] = bases.get(taux, Decimal(0)) + net
    return {taux: arrondir(base * TAUX[taux]) for taux, base in bases.items()}
