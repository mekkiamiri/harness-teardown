"""Ventilation de la TVA par taux."""

from decimal import Decimal

from catalogue import TAUX
from monnaie import arrondir


def ventiler(lignes) -> dict:
    """lignes : [(nom_du_taux, net_ht)]. Renvoie la TVA par taux."""
    tva: dict[str, Decimal] = {}
    for taux, net in lignes:
        tva[taux] = tva.get(taux, Decimal("0.00")) + arrondir(net * TAUX[taux])
    return tva
