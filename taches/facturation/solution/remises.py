"""Remises : remise saisie et remise de volume."""

from decimal import Decimal

PALIERS = [(50, Decimal(10)), (10, Decimal(5))]


def remise_volume(quantite: int) -> Decimal:
    for seuil, taux in PALIERS:
        if quantite >= seuil:
            return taux
    return Decimal(0)


def remise_appliquee(quantite: int, remise_saisie) -> Decimal:
    """La plus forte des deux remises, en pourcentage ; jamais cumulées."""
    return max(Decimal(remise_saisie), remise_volume(quantite))
