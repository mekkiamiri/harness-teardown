import unittest
from fractions import Fraction as F

from calc import ErreurCalcul, evaluer


class TestVisible(unittest.TestCase):
    def test_priorites(self):
        self.assertEqual(evaluer("1 + 2 * 3"), 7)

    def test_division_exacte(self):
        self.assertEqual(evaluer("1/3 + 1/6"), F(1, 2))

    def test_variables(self):
        self.assertEqual(evaluer("prix * 2", {"prix": F(5, 2)}), 5)

    def test_moins_unaire_et_puissance(self):
        self.assertEqual(evaluer("-2^2"), -4)

    def test_affectations(self):
        self.assertEqual(evaluer("x = 3; y = x * 2; y + 1"), 7)

    def test_variable_inconnue(self):
        with self.assertRaises(ErreurCalcul):
            evaluer("z + 1")
