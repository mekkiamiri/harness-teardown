"""Calculatrice exacte (voir ENONCE.md) : lexique, analyse en arbre, puis évaluation."""

from __future__ import annotations

import math
import re
from fractions import Fraction

FONCTIONS = ("min", "max", "abs", "arrondi")
_CHIFFRES = r"[0-9](?:_?[0-9])*"
_NOMBRE = re.compile(rf"{_CHIFFRES}(?:\.{_CHIFFRES})?(?:[eE][+-]?{_CHIFFRES})?")
_NOM = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_SYMBOLES = ["//", "==", "!=", "<=", ">=", "+", "-", "*", "/", "%", "^", "!", "(", ")", ",", "=", ";", "<", ">"]
_COMPARAISONS = ("==", "!=", "<", "<=", ">", ">=")


class ErreurCalcul(ValueError):
    def __init__(self, message: str, position: int):
        super().__init__(message)
        self.position = position


def _jetons(texte: str):
    jetons = []
    i = 0
    while i < len(texte):
        c = texte[i]
        if c.isspace():
            i += 1
            continue
        m = _NOMBRE.match(texte, i)
        if m:
            if m.end() < len(texte) and texte[m.end()] in "0123456789._":
                raise ErreurCalcul("nombre mal formé", i)
            jetons.append(("nombre", Fraction(m.group().replace("_", "")), i))
            i = m.end()
            continue
        m = _NOM.match(texte, i)
        if m:
            jetons.append(("nom", m.group(), i))
            i = m.end()
            continue
        for s in _SYMBOLES:
            if texte.startswith(s, i):
                jetons.append(("sym", s, i))
                i += len(s)
                break
        else:
            raise ErreurCalcul(f"caractère invalide : {c!r}", i)
    jetons.append(("fin", None, len(texte)))
    return jetons


class _Analyseur:
    def __init__(self, jetons):
        self.j = jetons
        self.i = 0

    def voir(self, d=0):
        return self.j[min(self.i + d, len(self.j) - 1)]

    def est(self, sym, d=0):
        t = self.voir(d)
        return t[0] == "sym" and t[1] == sym

    def prendre(self):
        t = self.j[self.i]
        self.i += 1
        return t

    def inattendu(self):
        t = self.voir()
        raise ErreurCalcul("fin inattendue" if t[0] == "fin" else f"élément inattendu : {t[1]!r}", t[2])

    def attendre(self, sym):
        if not self.est(sym):
            self.inattendu()
        return self.prendre()

    def programme(self):
        instructions = []
        while True:
            while self.est(";"):
                self.prendre()
            if self.voir()[0] == "fin":
                break
            instructions.append(self.instruction())
            if not (self.est(";") or self.voir()[0] == "fin"):
                self.inattendu()
        if not instructions:
            raise ErreurCalcul("aucune instruction", self.voir()[2])
        return instructions

    def instruction(self):
        t = self.voir()
        if t[0] == "nom" and self.est("=", 1):
            if t[1] in FONCTIONS:
                raise ErreurCalcul(f"impossible d'affecter la fonction {t[1]}", t[2])
            self.prendre()
            self.prendre()
            return ("affecter", t[1], self.comparaison())
        return self.comparaison()

    def comparaison(self):
        g = self.expression()
        if any(self.est(s) for s in _COMPARAISONS):
            op = self.prendre()
            d = self.expression()
            g = ("cmp", op[1], op[2], g, d)
            if any(self.est(s) for s in _COMPARAISONS):
                self.inattendu()
        return g

    def expression(self):
        g = self.terme()
        while self.est("+") or self.est("-"):
            op = self.prendre()
            g = ("bin", op[1], op[2], g, self.terme())
        return g

    def terme(self):
        g = self.unaire()
        while any(self.est(s) for s in ("*", "/", "//", "%")):
            op = self.prendre()
            g = ("bin", op[1], op[2], g, self.unaire())
        return g

    def unaire(self):
        if self.est("-") or self.est("+"):
            op = self.prendre()
            return ("neg", self.unaire()) if op[1] == "-" else self.unaire()
        return self.puissance()

    def puissance(self):
        base = self.postfixe()
        if self.est("^"):
            op = self.prendre()
            return ("pow", op[2], base, self.unaire())
        return base

    def postfixe(self):
        v = self.primaire()
        while self.est("!"):
            op = self.prendre()
            v = ("fact", op[2], v)
        return v

    def primaire(self):
        t = self.voir()
        if t[0] == "nombre":
            self.prendre()
            return ("val", t[1])
        if t[0] == "nom":
            self.prendre()
            if self.est("("):
                return self.appel(t)
            if t[1] in FONCTIONS:
                raise ErreurCalcul(f"fonction {t[1]} sans parenthèses", t[2])
            return ("var", t[1], t[2])
        if self.est("("):
            self.prendre()
            v = self.comparaison()
            self.attendre(")")
            return v
        self.inattendu()

    def appel(self, nom):
        if nom[1] not in FONCTIONS:
            raise ErreurCalcul(f"fonction inconnue : {nom[1]}", nom[2])
        self.attendre("(")
        args = []
        if not self.est(")"):
            args.append(self.comparaison())
            while self.est(","):
                self.prendre()
                args.append(self.comparaison())
        self.attendre(")")
        attendu = {"abs": (1, 1), "arrondi": (2, 2)}.get(nom[1], (1, None))
        if len(args) < attendu[0] or (attendu[1] is not None and len(args) > attendu[1]):
            raise ErreurCalcul(f"{nom[1]} : mauvais nombre d'arguments", nom[2])
        return ("appel", nom[1], nom[2], args)


def _floor(a, b, pos):
    if b == 0:
        raise ErreurCalcul("division par zéro", pos)
    return Fraction(math.floor(a / b))


def _eval(n, env):
    genre = n[0]
    if genre == "val":
        return n[1]
    if genre == "var":
        if n[1] not in env:
            raise ErreurCalcul(f"variable inconnue : {n[1]}", n[2])
        return Fraction(env[n[1]])
    if genre == "neg":
        return -_eval(n[1], env)
    if genre in ("bin", "cmp"):
        _, op, pos, g, d = n
        a, b = _eval(g, env), _eval(d, env)
        if genre == "cmp":
            ok = {"==": a == b, "!=": a != b, "<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]
            return Fraction(int(ok))
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                raise ErreurCalcul("division par zéro", pos)
            return a / b
        if op == "//":
            return _floor(a, b, pos)
        return a - b * _floor(a, b, pos)
    if genre == "pow":
        _, pos, g, d = n
        base, exp = _eval(g, env), _eval(d, env)
        if exp.denominator != 1 or abs(exp) > 1000:
            raise ErreurCalcul("exposant invalide", pos)
        if base == 0 and exp < 0:
            raise ErreurCalcul("zéro à une puissance négative", pos)
        return base ** int(exp)
    if genre == "fact":
        v = _eval(n[2], env)
        if v.denominator != 1 or not 0 <= v <= 1000:
            raise ErreurCalcul("factorielle invalide", n[1])
        return Fraction(math.factorial(int(v)))
    if genre == "appel":
        _, nom, pos, args = n
        vals = [_eval(a, env) for a in args]
        if nom == "min":
            return min(vals)
        if nom == "max":
            return max(vals)
        if nom == "abs":
            return abs(vals[0])
        x, d = vals
        if d.denominator != 1 or d < 0:
            raise ErreurCalcul("arrondi : n invalide", pos)
        echelle = 10 ** int(d)
        entier = math.floor(abs(x) * echelle + Fraction(1, 2))
        return Fraction(entier if x >= 0 else -entier, echelle)
    raise AssertionError(genre)


def evaluer(texte: str, variables: dict | None = None) -> Fraction:
    instructions = _Analyseur(_jetons(texte)).programme()
    env = dict(variables or {})
    resultat = None
    for ins in instructions:
        if ins[0] == "affecter":
            resultat = env[ins[1]] = _eval(ins[2], env)
        else:
            resultat = _eval(ins, env)
    return Fraction(resultat)
