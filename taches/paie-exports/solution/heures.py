"""Outils communs sur les feuilles de temps."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

SEMAINE = Decimal(35)
PALIER_25 = Decimal(43)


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


def calculer(feuille):
    """(normales, sup25, sup50, montant arrondi) selon la règle hebdomadaire."""
    semaines: dict[tuple[int, int], Decimal] = {}
    for jour, h in heures_jour(feuille):
        iso = date.fromisoformat(jour).isocalendar()
        cle = (iso[0], iso[1])
        semaines[cle] = semaines.get(cle, Decimal(0)) + h
    contrat = Decimal(feuille.get("contrat", "35"))
    if not (0 < contrat <= SEMAINE):
        raise ValueError(f"contrat invalide : {contrat}")
    seuil_10 = min(contrat * Decimal("1.1"), SEMAINE)

    def part(t, bas, haut):
        return max(min(t, haut) - bas, Decimal(0))

    base = c10 = c25 = h25 = h50 = Decimal(0)
    for t in semaines.values():
        base += min(t, contrat)
        c10 += part(t, contrat, seuil_10)
        c25 += part(t, seuil_10, SEMAINE)
        h25 += part(t, SEMAINE, PALIER_25)
        h50 += max(t - PALIER_25, Decimal(0))
    dimanches = feries = Decimal(0)
    for jour, h in heures_jour(feuille):
        if jour in FERIES:
            feries += h
        elif date.fromisoformat(jour).weekday() == 6:
            dimanches += h
    taux = Decimal(feuille["taux"])
    montant = centimes(taux * (base + c10 * Decimal("1.10") + c25 * Decimal("1.25") + h25 * Decimal("1.25")
                               + h50 * Decimal("1.5") + dimanches * Decimal("0.5") + feries))
    return base + c10 + c25, h25, h50, montant
