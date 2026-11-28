"""Lecteur de configuration (voir ENONCE.md)."""

from __future__ import annotations

import re

_NOM = re.compile(r"[A-Za-z0-9_-]+")
_ENTIER = re.compile(r"[+-]?[0-9]+(?:_[0-9]+)*")
_VRAI = {"oui", "vrai", "true", "yes", "on", "1"}
_FAUX = {"non", "faux", "false", "no", "off", "0"}
_ECHAPPEMENTS = {'"': '"', "\\": "\\", "n": "\n", "t": "\t"}
_ABSENT = object()


class ErreurConfig(Exception):
    pass


class CleAbsente(ErreurConfig, KeyError):
    def __str__(self) -> str:
        return Exception.__str__(self)


def _erreur(n: int, message: str) -> ErreurConfig:
    return ErreurConfig(f"ligne {n}: {message}")


def _lignes_logiques(texte: str):
    physiques = texte.splitlines()
    i = 0
    while i < len(physiques):
        debut = i
        ligne = physiques[i]
        i += 1
        if ligne.strip()[:1] in ("#", ";"):
            yield debut + 1, ligne
            continue
        while ligne.rstrip().endswith("\\"):
            ligne = ligne.rstrip()[:-1].rstrip()
            if i >= len(physiques):
                break
            ligne = ligne + " " + physiques[i].lstrip()
            i += 1
        yield debut + 1, ligne


def _est_commentaire(texte: str, i: int) -> bool:
    return texte[i] in "#;" and (i == 0 or texte[i - 1] in " \t")


def _valeur(brute: str, n: int) -> str:
    v = brute.strip()
    if v.startswith('"'):
        morceaux = []
        i = 1
        while True:
            if i >= len(v):
                raise _erreur(n, "guillemet non fermé")
            c = v[i]
            if c == "\\":
                if i + 1 >= len(v) or v[i + 1] not in _ECHAPPEMENTS:
                    raise _erreur(n, "échappement inconnu")
                morceaux.append(_ECHAPPEMENTS[v[i + 1]])
                i += 2
            elif c == '"':
                break
            else:
                morceaux.append(c)
                i += 1
        reste = v[i + 1:]
        if reste.strip() and not (reste.lstrip()[0] in "#;" and (reste[0] in " \t#;")):
            raise _erreur(n, "texte après le guillemet fermant")
        return "".join(morceaux)
    for i in range(len(v)):
        if _est_commentaire(v, i):
            return v[:i].strip()
    return v


class Config:
    def __init__(self) -> None:
        self._sections: dict[str, dict[str, str]] = {}

    def sections(self) -> list[str]:
        return list(self._sections)

    def cles(self, section: str) -> list[str]:
        s = section.strip().lower()
        if s not in self._sections:
            raise CleAbsente(f"section inconnue : {section}")
        return list(self._sections[s])

    def _brute(self, section: str, cle: str) -> str:
        s, c = section.strip().lower(), cle.strip().lower()
        if s not in self._sections or c not in self._sections[s]:
            raise CleAbsente(f"clé absente : {section}.{cle}")
        return self._sections[s][c]

    def _interpoler(self, section: str, cle: str, pile: tuple) -> str:
        if (section, cle) in pile:
            raise ErreurConfig(f"cycle d'interpolation : {section}.{cle}")
        try:
            brute = self._brute(section, cle)
        except CleAbsente:
            if pile:
                raise ErreurConfig(f"référence inconnue : ${{{section}.{cle}}}") from None
            raise
        pile = pile + ((section, cle),)
        sortie = []
        i = 0
        while i < len(brute):
            c = brute[i]
            if c == "$" and brute[i + 1:i + 2] == "$":
                sortie.append("$")
                i += 2
            elif c == "$" and brute[i + 1:i + 2] == "{":
                fin = brute.find("}", i + 2)
                if fin < 0:
                    raise ErreurConfig(f"interpolation non fermée dans {section}.{cle}")
                ref = brute[i + 2:fin].strip().lower()
                if "." in ref:
                    s, _, k = ref.partition(".")
                else:
                    s, k = section, ref
                sortie.append(self._interpoler(s, k, pile))
                i = fin + 1
            else:
                sortie.append(c)
                i += 1
        return "".join(sortie)

    def _lire(self, section, cle, defaut):
        try:
            self._brute(section, cle)
        except CleAbsente:
            if defaut is not _ABSENT:
                return _ABSENT
            raise
        return self._interpoler(section.strip().lower(), cle.strip().lower(), ())

    def get(self, section: str, cle: str, defaut=_ABSENT):
        v = self._lire(section, cle, defaut)
        return defaut if v is _ABSENT else v

    def get_int(self, section: str, cle: str, defaut=_ABSENT):
        v = self._lire(section, cle, defaut)
        if v is _ABSENT:
            return defaut
        if not (v.isascii() and _ENTIER.fullmatch(v)):
            raise ErreurConfig(f"pas un entier : {v!r}")
        return int(v)

    def get_bool(self, section: str, cle: str, defaut=_ABSENT):
        v = self._lire(section, cle, defaut)
        if v is _ABSENT:
            return defaut
        if v.lower() in _VRAI:
            return True
        if v.lower() in _FAUX:
            return False
        raise ErreurConfig(f"pas un booléen : {v!r}")

    def get_liste(self, section: str, cle: str, defaut=_ABSENT):
        v = self._lire(section, cle, defaut)
        if v is _ABSENT:
            return defaut
        return [e.strip() for e in v.split(",") if e.strip()]


def lire(texte: str) -> Config:
    cfg = Config()
    courante = None
    for n, ligne in _lignes_logiques(texte):
        s = ligne.strip()
        if not s or s[0] in "#;":
            continue
        if s.startswith("["):
            fin = s.find("]")
            if fin < 0:
                raise _erreur(n, "en-tête non fermé")
            nom = s[1:fin].strip().lower()
            reste = s[fin + 1:]
            if not _NOM.fullmatch(nom):
                raise _erreur(n, f"nom de section invalide : {nom!r}")
            if reste.strip() and reste.lstrip()[0] not in "#;":
                raise _erreur(n, "texte après l'en-tête")
            courante = nom
            cfg._sections.setdefault(nom, {})
            continue
        positions = [p for p in (s.find("="), s.find(":")) if p >= 0]
        if not positions:
            raise _erreur(n, "ligne illisible")
        p = min(positions)
        cle = s[:p].strip().lower()
        if not _NOM.fullmatch(cle):
            raise _erreur(n, f"clé invalide : {cle!r}")
        if courante is None:
            raise _erreur(n, "clé avant toute section")
        if cle in cfg._sections[courante]:
            raise _erreur(n, f"clé en double : {cle}")
        cfg._sections[courante][cle] = _valeur(s[p + 1:], n)
    return cfg
