import unittest
from datetime import date as d

from recurrence import occurrences


class TestVisible(unittest.TestCase):
    def test_quotidien_nombre(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "quotidien", intervalle=2, nombre=3),
                         [d(2027, 3, 1), d(2027, 3, 3), d(2027, 3, 5)])

    def test_hebdo_plusieurs_jours(self):
        # le 1er mars 2027 est un lundi
        self.assertEqual(occurrences(d(2027, 3, 1), "hebdo", jours=["lun", "jeu"], nombre=4),
                         [d(2027, 3, 1), d(2027, 3, 4), d(2027, 3, 8), d(2027, 3, 11)])

    def test_jusqu_au_inclus(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "quotidien", jusqu_au=d(2027, 3, 3)),
                         [d(2027, 3, 1), d(2027, 3, 2), d(2027, 3, 3)])

    def test_mensuel_simple(self):
        self.assertEqual(occurrences(d(2027, 1, 15), "mensuel", nombre=3),
                         [d(2027, 1, 15), d(2027, 2, 15), d(2027, 3, 15)])
