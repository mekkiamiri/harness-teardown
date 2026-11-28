"""Calculatrice exacte (voir ENONCE.md)."""

from __future__ import annotations

import math
import re
from fractions import Fraction

FONCTIONS = ("min", "max", "abs", "arrondi")
_JETON = re.compile(r"\s*(?:([0-9]+(?:\.[0-9]+)?(?![0-9.]))|([A-Za-z_][A-Za-z0-9_]*)|(//|[-+*/%^(),=;]))")


class ErreurCalcul(ValueError):
    pass


def _jetons(texte: str) -> list[tuple[str, object]]:
    jetons = []
    i = 0
    while i < len(texte):
        if texte[i].isspace():
            i += 1
            continue
        m = _JETON.match(texte, i)
        if not m:
            raise ErreurCalcul(f"caractère inattendu en position {i} : {texte[i]!r}")
        if m.group(1):
            jetons.append(("nombre", Fraction(m.group(1))))
        elif m.group(2):
            jetons.append(("nom", m.group(2)))
        else:
            jetons.append(("sym", m.group(3)))
        i = m.end()
    jetons.append(("fin", None))
    return jetons


def _floordiv(a: Fraction, b: Fraction) -> Fraction:
    if b == 0:
        raise ErreurCalcul("division par zéro")
    return Fraction(math.floor(a / b))


def _arrondi(x: Fraction, n: Fraction) -> Fraction:
    if n.denominator != 1 or n < 0:
        raise ErreurCalcul("arrondi : n doit être un entier positif ou nul")
    echelle = 10 ** int(n)
    v = abs(x) * echelle
    entier = math.floor(v + Fraction(1, 2))
    return Fraction(entier if x >= 0 else -entier, echelle)


class _Lecteur:
    def __init__(self, jetons, variables):
        self.j = jetons
        self.i = 0
        self.vars = variables

    def voir(self, decalage=0):
        return self.j[self.i + decalage]

    def est(self, sym, decalage=0):
        return self.voir(decalage) == ("sym", sym)

    def prendre(self):
        t = self.j[self.i]
        self.i += 1
        return t

    def attendre(self, sym):
        if not self.est(sym):
            raise ErreurCalcul(f"« {sym} » attendu")
        self.i += 1

    def instruction(self):
        if self.voir()[0] == "nom" and self.est("=", 1):
            nom = self.prendre()[1]
            self.prendre()
            if nom in FONCTIONS:
                raise ErreurCalcul(f"impossible d'affecter la fonction {nom}")
            valeur = self.expression()
            self.vars[nom] = valeur
            return valeur
        return self.expression()

    def expression(self):
        v = self.terme()
        while self.est("+") or self.est("-"):
            op = self.prendre()[1]
            d = self.terme()
            v = v + d if op == "+" else v - d
        return v

    def terme(self):
        v = self.unaire()
        while any(self.est(s) for s in ("*", "/", "//", "%")):
            op = self.prendre()[1]
            d = self.unaire()
            if op == "*":
                v = v * d
            elif op == "/":
                if d == 0:
                    raise ErreurCalcul("division par zéro")
                v = v / d
            elif op == "//":
                v = _floordiv(v, d)
            else:
                v = v - d * _floordiv(v, d)
        return v

    def unaire(self):
        if self.est("-"):
            self.prendre()
            return -self.unaire()
        if self.est("+"):
            self.prendre()
            return self.unaire()
        return self.puissance()

    def puissance(self):
        base = self.primaire()
        if self.est("^"):
            self.prendre()
            exp = self.unaire()
            if exp.denominator != 1 or abs(exp) > 1000:
                raise ErreurCalcul("exposant invalide")
            if base == 0 and exp < 0:
                raise ErreurCalcul("zéro à une puissance négative")
            return Fraction(base) ** int(exp)
        return base

    def primaire(self):
        genre, valeur = self.prendre()
        if genre == "nombre":
            return valeur
        if genre == "nom":
            if self.est("("):
                return self.appel(valeur)
            if valeur in FONCTIONS:
                raise ErreurCalcul(f"fonction {valeur} sans parenthèses")
            if valeur not in self.vars:
                raise ErreurCalcul(f"variable inconnue : {valeur}")
            return Fraction(self.vars[valeur])
        if (genre, valeur) == ("sym", "("):
            v = self.expression()
            self.attendre(")")
            return v
        raise ErreurCalcul(f"élément inattendu : {valeur!r}")

    def appel(self, nom):
        if nom not in FONCTIONS:
            raise ErreurCalcul(f"fonction inconnue : {nom}")
        self.attendre("(")
        args = []
        if not self.est(")"):
            args.append(self.expression())
            while self.est(","):
                self.prendre()
                args.append(self.expression())
        self.attendre(")")
        if nom in ("min", "max"):
            if not args:
                raise ErreurCalcul(f"{nom} : au moins un argument")
            return (min if nom == "min" else max)(args)
        if nom == "abs":
            if len(args) != 1:
                raise ErreurCalcul("abs : un argument")
            return abs(args[0])
        if len(args) != 2:
            raise ErreurCalcul("arrondi : deux arguments")
        return _arrondi(*args)


def evaluer(texte: str, variables: dict | None = None) -> Fraction:
    jetons = _jetons(texte)
    lecteur = _Lecteur(jetons, dict(variables or {}))
    resultat = None
    while True:
        while lecteur.est(";"):
            lecteur.prendre()
        if lecteur.voir()[0] == "fin":
            break
        resultat = lecteur.instruction()
        if not (lecteur.est(";") or lecteur.voir()[0] == "fin"):
            raise ErreurCalcul(f"élément inattendu : {lecteur.voir()[1]!r}")
    if resultat is None:
        raise ErreurCalcul("aucune instruction")
    return Fraction(resultat)
