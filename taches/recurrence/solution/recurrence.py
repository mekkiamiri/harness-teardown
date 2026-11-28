"""Événements récurrents (voir ENONCE.md)."""

from __future__ import annotations

import calendar
from datetime import date, timedelta

JOURS = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]
FREQUENCES = ("quotidien", "hebdo", "mensuel", "annuel")


def _dernier_jour(annee: int, mois: int) -> int:
    return calendar.monthrange(annee, mois)[1]


def _mois_plus(annee: int, mois: int, n: int) -> tuple[int, int]:
    total = annee * 12 + (mois - 1) + n
    return total // 12, total % 12 + 1


def _jour_de_rang(annee, mois, jour_semaine, rang):
    fin = _dernier_jour(annee, mois)
    jours = [j for j in range(1, fin + 1) if date(annee, mois, j).weekday() == JOURS.index(jour_semaine)]
    if rang > 0:
        return date(annee, mois, jours[rang - 1]) if rang <= len(jours) else None
    return date(annee, mois, jours[rang]) if -rang <= len(jours) else None


def _candidates(debut, frequence, intervalle, jours, jour_du_mois, jour_semaine=None, rang=None):
    if frequence == "quotidien":
        d = debut
        while True:
            yield d
            d += timedelta(days=intervalle)
    elif frequence == "hebdo":
        indices = sorted({JOURS.index(j) for j in jours})
        lundi = debut - timedelta(days=debut.weekday())
        while True:
            for i in indices:
                d = lundi + timedelta(days=i)
                if d >= debut:
                    yield d
            lundi += timedelta(weeks=intervalle)
    elif frequence == "mensuel":
        k = 0
        while True:
            a, m = _mois_plus(debut.year, debut.month, k)
            if rang is not None:
                d = _jour_de_rang(a, m, jour_semaine, rang)
            else:
                fin = _dernier_jour(a, m)
                d = date(a, m, fin if jour_du_mois == -1 else min(jour_du_mois, fin))
            if d is not None and d >= debut:
                yield d
            k += intervalle
    else:
        a = debut.year
        while True:
            jour = min(debut.day, _dernier_jour(a, debut.month))
            yield date(a, debut.month, jour)
            a += intervalle


REPORTS = ("suivant", "precedent", "suivant_modifie")


def _ouvre(d, feries):
    return d.weekday() < 5 and d not in feries


def _reporter(d, mode, feries):
    if _ouvre(d, feries):
        return d
    pas = -1 if mode == "precedent" else 1
    r = d
    while not _ouvre(r, feries):
        r += timedelta(days=pas)
    if mode == "suivant_modifie" and r.month != d.month:
        r = d
        while not _ouvre(r, feries):
            r -= timedelta(days=1)
    return r


def occurrences(debut, frequence, *, intervalle=1, jours=None, jour_du_mois=None, jour_semaine=None, rang=None,
                nombre=None, jusqu_au=None, exclusions=(), ouvres=False, report="suivant", feries=()):
    if frequence not in FREQUENCES:
        raise ValueError(f"fréquence inconnue : {frequence}")
    if isinstance(intervalle, bool) or not isinstance(intervalle, int) or intervalle < 1:
        raise ValueError("intervalle invalide")
    if jours is not None:
        if frequence != "hebdo" or not jours or any(j not in JOURS for j in jours):
            raise ValueError("jours invalides")
    elif frequence == "hebdo":
        jours = [JOURS[debut.weekday()]]
    if jour_du_mois is not None:
        if frequence != "mensuel" or isinstance(jour_du_mois, bool) or jour_du_mois not in [-1, *range(1, 32)]:
            raise ValueError("jour du mois invalide")
    elif frequence == "mensuel" and jour_semaine is None and rang is None:
        jour_du_mois = debut.day
    if jour_semaine is not None or rang is not None:
        if frequence != "mensuel" or jour_semaine is None or rang is None or jour_du_mois is not None \
                or jour_semaine not in JOURS or isinstance(rang, bool) or rang not in [*range(-5, 0), *range(1, 6)]:
            raise ValueError("jour_semaine / rang invalides")
    if report not in REPORTS:
        raise ValueError("report invalide")
    if nombre is None and jusqu_au is None:
        raise ValueError("il faut nombre ou jusqu_au")
    if nombre is not None and (isinstance(nombre, bool) or not isinstance(nombre, int) or nombre < 0):
        raise ValueError("nombre invalide")

    exclues = set(exclusions)
    feries = set(feries)
    resultat = set()
    compte = 0
    for d in _candidates(debut, frequence, intervalle, jours, jour_du_mois, jour_semaine, rang):
        if nombre is not None and compte >= nombre:
            break
        if jusqu_au is not None and d > jusqu_au:
            break
        compte += 1
        if d in exclues:
            continue
        if ouvres:
            d = _reporter(d, report, feries)
        resultat.add(d)
    return sorted(resultat)
