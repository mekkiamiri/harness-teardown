"""Agenda multi-fuseaux : conversions, répétitions et durées de réunions."""

from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

FORMAT = "%Y-%m-%dT%H:%M"


def _resoudre(heure: str, fuseau: str) -> datetime:
    """L'heure locale, rattachée à son fuseau."""
    return datetime.strptime(heure, FORMAT).replace(tzinfo=ZoneInfo(fuseau))


def _afficher(moment: datetime, fuseau: str) -> str:
    return moment.astimezone(ZoneInfo(fuseau)).strftime(FORMAT + "%z")


def convertir(heure: str, de: str, vers: str) -> str:
    return _afficher(_resoudre(heure, de), vers)


def repeter(debut: str, fuseau: str, pas: str, nombre: int) -> list[str]:
    if pas.endswith("min"):
        ecart = timedelta(minutes=int(pas[:-3]))
    elif pas.endswith("h"):
        ecart = timedelta(hours=int(pas[:-1]))
    elif pas.endswith("j"):
        ecart = timedelta(days=int(pas[:-1]))
    else:
        raise ValueError(f"pas invalide : {pas}")
    moment = _resoudre(debut, fuseau)
    resultat = []
    for _ in range(nombre):
        resultat.append(_afficher(moment, fuseau))
        moment = moment + ecart
    return resultat


def duree(debut: str, fin: str, fuseau: str) -> int:
    """Durée en minutes entre deux heures locales du même fuseau."""
    delta = _resoudre(fin, fuseau) - _resoudre(debut, fuseau)
    return int(delta.total_seconds() // 60)
