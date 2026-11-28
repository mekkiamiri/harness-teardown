"""Outils communs sur les feuilles de temps."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

SEMAINE = Decimal(35)
PALIER_25 = Decimal(43)


def centimes(montant: Decimal) -> Decimal:
    return montant.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def heures_jour(feuille):
    """[(date_iso, Decimal(heures))] dans l'ordre de la feuille."""
    return [(jour, Decimal(h)) for jour, h in feuille["jours"]]


def calculer(feuille):
    """(normales, sup25, sup50, montant arrondi) selon la règle hebdomadaire."""
    semaines: dict[tuple[int, int], Decimal] = {}
    for jour, h in heures_jour(feuille):
        iso = date.fromisoformat(jour).isocalendar()
        cle = (iso[0], iso[1])
        semaines[cle] = semaines.get(cle, Decimal(0)) + h
    normales = h25 = h50 = Decimal(0)
    for t in semaines.values():
        normales += min(t, SEMAINE)
        h25 += min(max(t - SEMAINE, Decimal(0)), PALIER_25 - SEMAINE)
        h50 += max(t - PALIER_25, Decimal(0))
    taux = Decimal(feuille["taux"])
    montant = centimes(taux * (normales + h25 * Decimal("1.25") + h50 * Decimal("1.5")))
    return normales, h25, h50, montant
