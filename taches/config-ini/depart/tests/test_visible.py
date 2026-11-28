import unittest

from config import ErreurConfig, lire

TEXTE = """\
# configuration de démonstration
[serveur]
hote = exemple.local
port = 8080
actif = oui
url = http://${hote}:${port}/

[client]
serveurs = a, b, c
"""


class TestVisible(unittest.TestCase):
    def setUp(self):
        self.cfg = lire(TEXTE)

    def test_sections(self):
        self.assertEqual(self.cfg.sections(), ["serveur", "client"])

    def test_valeur_simple(self):
        self.assertEqual(self.cfg.get("serveur", "hote"), "exemple.local")

    def test_entier(self):
        self.assertEqual(self.cfg.get_int("serveur", "port"), 8080)

    def test_booleen_francais(self):
        self.assertIs(self.cfg.get_bool("serveur", "actif"), True)

    def test_interpolation(self):
        self.assertEqual(self.cfg.get("serveur", "url"), "http://exemple.local:8080/")

    def test_liste(self):
        self.assertEqual(self.cfg.get_liste("client", "serveurs"), ["a", "b", "c"])

    def test_continuation(self):
        cfg = lire("[a]\nmots = un \\\n    deux \\\n  trois\n")
        self.assertEqual(cfg.get("a", "mots"), "un deux trois")

    def test_cle_avant_section(self):
        with self.assertRaises(ErreurConfig):
            lire("cle = valeur\n")
