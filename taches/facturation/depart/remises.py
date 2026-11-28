"""Remises : remise saisie et remise de volume."""

from decimal import Decimal

PALIERS = [(50, Decimal(10)), (10, Decimal(5))]


def remise_volume(quantite: int) -> Decimal:
    for seuil, taux in PALIERS:
        if quantite > seuil:
            return taux
    return Decimal(0)


def remise_appliquee(quantite: int, remise_saisie) -> Decimal:
    """La remise saisie par le vendeur prime ; à défaut, la remise de volume."""
    if remise_saisie:
        return Decimal(remise_saisie)
    return remise_volume(quantite)
