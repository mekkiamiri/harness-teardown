"""Lecteur de configuration.

Format : sections [nom], lignes cle = valeur, commentaires # ou ;, interpolation ${cle}.
"""

from __future__ import annotations

import re

_ABSENT = object()


class ErreurConfig(Exception):
    pass


class CleAbsente(ErreurConfig, KeyError):
    pass


class Config:
    def __init__(self) -> None:
        self._sections: dict[str, dict[str, str]] = {}

    def sections(self) -> list[str]:
        return list(self._sections)

    def cles(self, section: str) -> list[str]:
        return list(self._sections[section])

    def _interpoler(self, section: str, valeur: str) -> str:
        """Remplace ${cle} et ${section.cle}, jusqu'à ce qu'il n'y ait plus rien à remplacer."""
        valeur = valeur.replace("$$", "$")
        for _ in range(100):
            m = re.search(r"\$\{([^}]*)\}", valeur)
            if not m:
                return valeur
            ref = m.group(1)
            s, _, k = ref.rpartition(".")
            remplacement = self._sections[s or section][k]
            valeur = valeur[:m.start()] + remplacement + valeur[m.end():]
        raise ErreurConfig("interpolation trop profonde")

    def get(self, section: str, cle: str, defaut=_ABSENT):
        try:
            brute = self._sections[section][cle]
        except KeyError:
            if defaut is _ABSENT:
                raise CleAbsente(f"{section}.{cle}")
            return defaut
        return self._interpoler(section, brute)

    def get_int(self, section: str, cle: str, defaut=_ABSENT):
        v = self.get(section, cle, defaut)
        return int(v)

    def get_bool(self, section: str, cle: str, defaut=_ABSENT):
        v = self.get(section, cle, defaut)
        if isinstance(v, bool):
            return v
        return v.lower() in ("true", "yes", "on", "1")

    def get_liste(self, section: str, cle: str, defaut=_ABSENT):
        v = self.get(section, cle, defaut)
        return [e.strip() for e in v.split(",")]


def lire(texte: str) -> Config:
    cfg = Config()
    courante = None
    for n, ligne in enumerate(texte.splitlines()):
        s = ligne.strip()
        if not s or s[0] in "#;":
            continue
        if s.startswith("[") and s.endswith("]"):
            courante = s[1:-1].strip()
            cfg._sections.setdefault(courante, {})
            continue
        if "=" not in s:
            raise ErreurConfig(f"ligne {n}: ligne illisible")
        cle, _, valeur = s.partition("=")
        for marque in ("#", ";"):
            if marque in valeur:
                valeur = valeur[:valeur.index(marque)]
        valeur = valeur.strip()
        if len(valeur) >= 2 and valeur[0] == valeur[-1] == '"':
            valeur = valeur[1:-1]
        if courante is None:
            raise ErreurConfig(f"ligne {n}: clé avant toute section")
        cfg._sections[courante][cle.strip()] = valeur
    return cfg
