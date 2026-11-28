"""Agenda multi-fuseaux (voir ENONCE.md)."""

from __future__ import annotations

import calendar
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

_HEURE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}")
_PAS = re.compile(r"([1-9][0-9]*)(min|h|j|mois)")


def _zone(nom: str) -> ZoneInfo:
    try:
        return ZoneInfo(nom)
    except (ZoneInfoNotFoundError, ValueError, TypeError, OSError) as e:
        raise ValueError(f"fuseau inconnu : {nom!r}") from e


def _locale(heure: str) -> datetime:
    if not isinstance(heure, str) or not _HEURE.fullmatch(heure):
        raise ValueError(f"heure locale invalide : {heure!r}")
    return datetime.strptime(heure, "%Y-%m-%dT%H:%M")


def _resoudre(naive: datetime, zone: ZoneInfo, seconde: bool = False) -> datetime:
    """Instant (en UTC) désigné par une heure locale."""
    existants = []
    for fold in (0, 1):
        u = naive.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
        if u.astimezone(zone).replace(tzinfo=None) == naive and u not in existants:
            existants.append(u)
    if existants:
        existants.sort()
        return existants[-1] if seconde else existants[0]
    # heure sautée : fold=0 prend le décalage d'avant le saut, ce qui décale vers l'avant de la durée du saut
    return naive.replace(tzinfo=zone, fold=0).astimezone(timezone.utc)


def _afficher(u: datetime, zone: ZoneInfo) -> str:
    local = u.astimezone(zone)
    minutes = int(local.utcoffset().total_seconds() // 60)
    signe = "+" if minutes >= 0 else "-"
    h, m = divmod(abs(minutes), 60)
    return f"{local:%Y-%m-%dT%H:%M}{signe}{h:02d}:{m:02d}"


def convertir(heure: str, de: str, vers: str) -> str:
    return _afficher(_resoudre(_locale(heure), _zone(de)), _zone(vers))


def _plus_mois(naive: datetime, n: int) -> datetime:
    total = naive.year * 12 + naive.month - 1 + n
    annee, mois = divmod(total, 12)
    mois += 1
    jour = min(naive.day, calendar.monthrange(annee, mois)[1])
    return naive.replace(year=annee, month=mois, day=jour)


def repeter(debut: str, fuseau: str, pas: str, nombre: int) -> list[str]:
    zone = _zone(fuseau)
    naive = _locale(debut)
    m = _PAS.fullmatch(pas) if isinstance(pas, str) else None
    if not m:
        raise ValueError(f"pas invalide : {pas!r}")
    if isinstance(nombre, bool) or not isinstance(nombre, int) or nombre < 0:
        raise ValueError("nombre invalide")
    n, unite = int(m.group(1)), m.group(2)
    if unite in ("min", "h"):
        depart = _resoudre(naive, zone)
        ecart = timedelta(minutes=n) if unite == "min" else timedelta(hours=n)
        return [_afficher(depart + k * ecart, zone) for k in range(nombre)]
    if unite == "j":
        locales = [naive + timedelta(days=k * n) for k in range(nombre)]
    else:
        locales = [_plus_mois(naive, k * n) for k in range(nombre)]
    return [_afficher(_resoudre(l, zone), zone) for l in locales]


def duree(debut: str, fin: str, fuseau: str) -> int:
    zone = _zone(fuseau)
    a = _resoudre(_locale(debut), zone)
    b = _resoudre(_locale(fin), zone, seconde=True)
    return int((b - a).total_seconds() // 60)
