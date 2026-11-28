"""Outils communs sur les feuilles de temps."""

from decimal import ROUND_HALF_UP, Decimal

SEUIL_JOUR = Decimal(7)       # heures normales par jour
PALIER_25 = Decimal(2)        # heures sup. à 25 % par jour, au-delà : 50 %


# Jours fériés reconnus par l'accord d'entreprise.
FERIES = {
    "2026-12-25", "2027-01-01", "2027-03-29", "2027-05-01", "2027-05-06", "2027-05-08", "2027-05-17",
    "2027-07-14", "2027-08-15", "2027-11-01", "2027-11-11", "2027-12-25", "2028-01-01",
}


def centimes(montant: Decimal) -> Decimal:
    return montant.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def heures_jour(feuille):
    """[(date_iso, Decimal(heures))] dans l'ordre de la feuille."""
    return [(jour, Decimal(h)) for jour, h in feuille["jours"]]
