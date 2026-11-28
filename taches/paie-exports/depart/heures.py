"""Outils communs sur les feuilles de temps."""

from decimal import ROUND_HALF_UP, Decimal

SEUIL_JOUR = Decimal(7)       # heures normales par jour
PALIER_25 = Decimal(2)        # heures sup. à 25 % par jour, au-delà : 50 %


def centimes(montant: Decimal) -> Decimal:
    return montant.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def heures_jour(feuille):
    """[(date_iso, Decimal(heures))] dans l'ordre de la feuille."""
    return [(jour, Decimal(h)) for jour, h in feuille["jours"]]
