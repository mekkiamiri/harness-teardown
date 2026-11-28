import json
import unittest

from api import export_json
from exports import export_csv, export_texte

DURAND = {"nom": "Durand", "taux": "15.50",
          "jours": [(f"2027-03-0{j}", "7") for j in range(1, 6)]}
MARTIN = {"nom": "Martin", "taux": "20",
          "jours": [("2027-03-01", "10"), ("2027-03-02", "10"), ("2027-03-03", "5")]}


class TestFormats(unittest.TestCase):
    """Les formats actuels, au caractère près (cas sans heures supplémentaires)."""

    def test_csv(self):
        self.assertEqual(export_csv([DURAND]), "NOM;HEURES;HS25;HS50;MONTANT\nDURAND;35,00;0,00;0,00;542,50\n")

    def test_texte(self):
        self.assertEqual(export_texte([DURAND]),
                         "Durand         35.00   0.00   0.00     542.50\n"
                         "---------------------------------------------\n"
                         "TOTAL                                  542.50\n")

    def test_json(self):
        self.assertEqual(export_json([DURAND]), json.dumps(
            {"employes": [{"heures": {"normales": "35.00", "sup25": "0.00", "sup50": "0.00"},
                           "montant": "542.50", "nom": "Durand"}], "total": "542.50"}, indent=2))


class TestRegleHebdomadaire(unittest.TestCase):
    def test_pas_d_heures_sup_sous_35_h_par_semaine(self):
        self.assertEqual(export_csv([MARTIN]), "NOM;HEURES;HS25;HS50;MONTANT\nMARTIN;25,00;0,00;0,00;500,00\n")
