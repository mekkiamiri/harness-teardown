"""Calculatrice exacte : expressions arithmétiques sur des fractions."""

from __future__ import annotations

import math
import re
from fractions import Fraction

FONCTIONS = {"min": min, "max": max, "abs": abs, "arrondi": round}
_JETON = re.compile(r"\s*(?:(\d*\.?\d+)|([A-Za-z_]\w*)|(//|[-+*/%^(),]))")


class ErreurCalcul(ValueError):
    pass


def _jetons(texte: str) -> list:
    jetons = []
    i = 0
    texte = texte.strip()
    while i < len(texte):
        m = _JETON.match(texte, i)
        if not m:
            raise ErreurCalcul(f"caractère inattendu : {texte[i]!r}")
        if m.group(1):
            n = m.group(1)
            jetons.append(("nombre", int(n) if n.isdigit() else Fraction(n)))
        elif m.group(2):
            jetons.append(("nom", m.group(2)))
        else:
            jetons.append(("sym", m.group(3)))
        i = m.end()
    jetons.append(("fin", None))
    return jetons


class _Lecteur:
    def __init__(self, jetons, variables):
        self.j = jetons
        self.i = 0
        self.vars = variables

    def est(self, sym):
        return self.j[self.i] == ("sym", sym)

    def prendre(self):
        t = self.j[self.i]
        self.i += 1
        return t

    def expression(self):
        v = self.terme()
        while self.est("+") or self.est("-"):
            op = self.prendre()[1]
            d = self.terme()
            v = v + d if op == "+" else v - d
        return v

    def terme(self):
        v = self.puissance()
        while any(self.est(s) for s in ("*", "/", "//", "%")):
            op = self.prendre()[1]
            d = self.puissance()
            if d == 0 and op != "*":
                raise ErreurCalcul("division par zéro")
            if op == "*":
                v = v * d
            elif op == "/":
                v = Fraction(v) / d
            elif op == "//":
                v = int(v / d)
            else:
                v = Fraction(math.fmod(v, d))
        return v

    def puissance(self):
        v = self.unaire()
        while self.est("^"):
            self.prendre()
            v = v ** self.unaire()
        return v

    def unaire(self):
        if self.est("-"):
            self.prendre()
            return -self.unaire()
        return self.primaire()

    def primaire(self):
        genre, valeur = self.prendre()
        if genre == "nombre":
            return valeur
        if genre == "nom":
            if self.est("("):
                self.prendre()
                args = [self.expression()]
                while self.est(","):
                    self.prendre()
                    args.append(self.expression())
                self.prendre()
                if valeur in ("min", "max"):
                    return FONCTIONS[valeur](args)
                return FONCTIONS[valeur](*args)
            if valeur not in self.vars:
                raise ErreurCalcul(f"variable inconnue : {valeur}")
            return self.vars[valeur]
        if (genre, valeur) == ("sym", "("):
            v = self.expression()
            self.prendre()
            return v
        raise ErreurCalcul(f"élément inattendu : {valeur!r}")


def evaluer(texte: str, variables: dict | None = None):
    lecteur = _Lecteur(_jetons(texte), variables or {})
    return lecteur.expression()
