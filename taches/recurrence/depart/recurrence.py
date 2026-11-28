"""Événements récurrents."""

from __future__ import annotations

import calendar
from datetime import date, timedelta

JOURS = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]
FREQUENCES = ("quotidien", "hebdo", "mensuel", "annuel")


def _ajouter_mois(d: date, n: int) -> date:
    """Le même jour n mois plus tard, ramené au dernier jour du mois si besoin."""
    total = d.year * 12 + (d.month - 1) + n
    annee, mois = total // 12, total % 12 + 1
    return date(annee, mois, min(d.day, calendar.monthrange(annee, mois)[1]))


def _candidates(debut, frequence, intervalle, jours, jour_du_mois):
    if frequence == "quotidien":
        d = debut
        while True:
            yield d
            d += timedelta(days=intervalle)
    elif frequence == "hebdo":
        indices = {JOURS.index(j) for j in jours}
        d = debut
        while True:
            if d.weekday() in indices and ((d - debut).days // 7) % intervalle == 0:
                yield d
            d += timedelta(days=1)
    elif frequence == "mensuel":
        fin = calendar.monthrange(debut.year, debut.month)[1]
        jour = fin if jour_du_mois == -1 else min(jour_du_mois, fin)
        d = date(debut.year, debut.month, jour)
        if d < debut:
            d = _ajouter_mois(d, intervalle)
        while True:
            yield d
            d = _ajouter_mois(d, intervalle)
    else:
        d = debut
        while True:
            yield d
            d = d.replace(year=d.year + intervalle)


def occurrences(debut, frequence, *, intervalle=1, jours=None, jour_du_mois=None,
                nombre=None, jusqu_au=None, exclusions=(), ouvres=False, feries=()):
    if frequence not in FREQUENCES:
        raise ValueError(f"fréquence inconnue : {frequence}")
    if intervalle < 1:
        raise ValueError("intervalle invalide")
    if frequence == "hebdo" and not jours:
        jours = [JOURS[debut.weekday()]]
    if frequence == "mensuel" and jour_du_mois is None:
        jour_du_mois = debut.day
    if nombre is None and jusqu_au is None:
        raise ValueError("il faut nombre ou jusqu_au")

    resultat = []
    for d in _candidates(debut, frequence, intervalle, jours, jour_du_mois):
        if jusqu_au is not None and d >= jusqu_au:
            break
        if d in exclusions:
            continue
        if ouvres:
            if d.weekday() == 5:
                d += timedelta(days=2)
            elif d.weekday() == 6 or d in feries:
                d += timedelta(days=1)
            if jusqu_au is not None and d > jusqu_au:
                break
        resultat.append(d)
        if nombre is not None and len(resultat) >= nombre:
            break
    return resultat
