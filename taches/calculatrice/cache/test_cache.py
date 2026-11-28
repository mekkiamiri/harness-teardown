import unittest
from fractions import Fraction as F

from calc import ErreurCalcul, evaluer


class Base(unittest.TestCase):
    def valeurs(self, cas, variables=None):
        for texte, attendu in cas:
            with self.subTest(texte=texte):
                r = evaluer(texte, variables)
                self.assertIsInstance(r, F)
                self.assertEqual(r, attendu)

    def erreurs(self, textes, variables=None):
        for texte in textes:
            with self.subTest(texte=texte), self.assertRaises(ErreurCalcul):
                evaluer(texte, variables)


class TestNombres(Base):
    def test_type_fraction(self):
        self.valeurs([("2+3", 5), ("7//2", 3), ("4", 4), ("max(1, 2)", 2), ("abs(-3)", 3)])

    def test_decimaux_exacts(self):
        self.valeurs([("3.25", F(13, 4)), ("0.1 + 0.2", F(3, 10)), ("10.50", F(21, 2))])

    def test_nombres_invalides(self):
        self.erreurs([".5", "5.", "1.2.3", "1..2", "3.x"])

    def test_erreur_est_valueerror(self):
        with self.assertRaises(ValueError):
            evaluer("1/0")


class TestPriorites(Base):
    def test_puissance(self):
        self.valeurs([("2^3^2", 512), ("(2^3)^2", 64), ("2^-1", F(1, 2)), ("-2^-2", F(-1, 4)),
                      ("2^-1^2", F(1, 2)), ("2^2*3", 12), ("-3^2+1", -8), ("(-2)^2", 4), ("-(2)^3", -8),
                      ("3*2^2", 12), ("2^--2", 4)])

    def test_unaires(self):
        self.valeurs([("--2", 2), ("-+-2", 2), ("+3", 3), ("2*-3", -6), ("2--3", 5), ("- 4", -4),
                      ("-2*3", -6), ("2^+2", 4)])

    def test_associativite_gauche(self):
        self.valeurs([("10-4-3", 3), ("64/4/2", 8), ("6 % 4 * 2", 4), ("17 // 5 * 2", 6), ("2*3%4", 2),
                      ("100 / 10 // 3", 3)])


class TestDivisions(Base):
    def test_division_entiere_par_defaut(self):
        self.valeurs([("-7//2", -4), ("7//-2", -4), ("7/2//1", 3), ("-7/2 // 1", -4), ("6//3", 2)])

    def test_modulo(self):
        self.valeurs([("-7%2", 1), ("7%-2", -1), ("7/2 % 1", F(1, 2)), ("-7/2 % 1", F(1, 2)),
                      ("7 % 7", 0), ("5/3 % 1/2", F(1, 3))])

    def test_par_zero(self):
        self.erreurs(["1/0", "1//0", "1%0", "1/(2-2)", "0/0"])


class TestPuissances(Base):
    def test_valeurs(self):
        self.valeurs([("0^0", 1), ("(1/2)^-2", 4), ("(2/3)^2", F(4, 9)), ("2^1000", 2 ** 1000),
                      ("2^-1000", F(1, 2 ** 1000)), ("4^(6/3)", 16), ("(-1)^1000", 1)])

    def test_erreurs(self):
        self.erreurs(["0^-1", "2^(1/2)", "2^1001", "2^-1001", "4^0.5"])


class TestFonctions(Base):
    def test_valeurs(self):
        self.valeurs([("min(3, 1, 2)", 1), ("max(1/2, 1/3)", F(1, 2)), ("max(5)", 5), ("abs(-5/2)", F(5, 2)),
                      ("max (1, 2)", 2), ("max(min(1,2), abs(-3))", 3), ("max(1, 2) ^ 2", 4),
                      ("-abs(-2)^2", -4), ("min(1+1, 3*0)", 0)])

    def test_arrondi(self):
        self.valeurs([("arrondi(2.345, 2)", F(47, 20)), ("arrondi(-2.5, 0)", -3), ("arrondi(2.5, 0)", 3),
                      ("arrondi(0.125, 2)", F(13, 100)), ("arrondi(-0.125, 2)", F(-13, 100)),
                      ("arrondi(1/3, 3)", F(333, 1000)), ("arrondi(2/3, 0)", 1), ("arrondi(7, 2)", 7),
                      ("arrondi(1.5, 4/2)", F(3, 2))])

    def test_erreurs(self):
        self.erreurs(["min()", "max()", "abs()", "abs(1, 2)", "arrondi(2)", "arrondi(1, 2, 3)",
                      "arrondi(2, -1)", "arrondi(2, 1/2)", "max(1,)", "max(,1)", "sqrt(4)", "abs + 1",
                      "abs", "max(1", "min(1 2)"])

    def test_nom_de_fonction_dans_les_variables(self):
        self.erreurs(["abs + 1", "max"], {"abs": 1, "max": 2})

    def test_variable_appelee_comme_fonction(self):
        self.erreurs(["x(2)"], {"x": 1})


class TestSyntaxe(Base):
    def test_multiplication_implicite(self):
        self.erreurs(["2(3)", "2 x", "2x", "(1)(2)", "x y"], {"x": 1, "y": 2})

    def test_texte_non_lu_en_entier(self):
        self.erreurs(["1 2", "1 + 2)", "(1 + 2", "1 +", "*2", "()", "2 * (3 + )"])

    def test_vides_et_caracteres(self):
        self.erreurs(["", "   ", ";", " ; ; ", "1 $ 2", "2 ** 3", "1 & 2", "é = 1"])

    def test_espaces(self):
        self.valeurs([(" 1+ 2 *(3 ) ", 7), ("\t2^ 3", 8), ("7 // 2", 3)])


class TestVariablesEtInstructions(Base):
    def test_variables(self):
        self.valeurs([("a + b", F(7, 2)), ("_v2 * 2", 4), ("a ^ 2", 1)], {"a": 1, "b": F(5, 2), "_v2": 2})

    def test_casse(self):
        self.erreurs(["X"], {"x": 1})

    def test_message_contient_le_nom(self):
        with self.assertRaises(ErreurCalcul) as ctx:
            evaluer("1 + inconnue_42")
        self.assertIn("inconnue_42", str(ctx.exception))

    def test_dictionnaire_intact(self):
        d = {"a": 1}
        self.assertEqual(evaluer("a = 5; a", d), 5)
        self.assertEqual(d, {"a": 1})
        self.assertEqual(evaluer("b = 2; b", d), 2)
        self.assertEqual(d, {"a": 1})

    def test_affectations(self):
        self.valeurs([("a = a + 1; a * 2", 4), ("b = 3", 3), ("1;;2;", 2), ("x=1;y=2;x+y", 3),
                      ("x = 2; y = x ^ x; y", 4), ("x = 1; x = x + 1; x = x * 10", 20), (";;5", 5),
                      ("c = 1/3; arrondi(c, 2)", F(33, 100))], {"a": 1})

    def test_variable_definie_plus_loin(self):
        self.erreurs(["y + 1; y = 2"])

    def test_affectations_invalides(self):
        self.erreurs(["max = 3", "abs = 1; 2", "1 = 2", "a = b = 3", "a = ", "= 3", "(a) = 3", "a + 1 = 2"])


if __name__ == "__main__":
    unittest.main()
