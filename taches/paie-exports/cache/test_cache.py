import unittest

from api import export_json
from exports import export_csv, export_texte

CAS = {'semaine_45h': [{'nom': 'Leroy', 'taux': '10', 'jours': [('2027-03-01', '9'), ('2027-03-02', '9'), ('2027-03-03', '9'), ('2027-03-04', '9'), ('2027-03-05', '9')]}], 'chevauchement_annee': [{'nom': 'Petit', 'taux': '12', 'jours': [('2026-12-28', '9'), ('2026-12-29', '9'), ('2026-12-30', '9'), ('2026-12-31', '9'), ('2027-01-01', '9')]}], 'meme_numero_annees_differentes': [{'nom': 'Roux', 'taux': '10', 'jours': [('2027-03-01', '20'), ('2028-02-28', '20')]}], 'date_en_double': [{'nom': 'Faure', 'taux': '10', 'jours': [('2027-03-01', '20'), ('2027-03-01', '20')]}], 'arrondi_unique': [{'nom': 'Blanc', 'taux': '10.01', 'jours': [('2027-03-01', '7.1'), ('2027-03-02', '7.1'), ('2027-03-03', '7.1'), ('2027-03-04', '7.1'), ('2027-03-05', '7.1'), ('2027-03-08', '7.1'), ('2027-03-09', '7.1'), ('2027-03-10', '7.1'), ('2027-03-11', '7.1'), ('2027-03-12', '7.1')]}], 'dimanche_semaine_precedente': [{'nom': 'Garnier', 'taux': '11', 'jours': [('2027-03-01', '7'), ('2027-03-02', '7'), ('2027-03-03', '7'), ('2027-03-04', '7'), ('2027-03-07', '10'), ('2027-03-08', '10')]}], 'demi_superieur': [{'nom': 'Chevalier', 'taux': '12.345', 'jours': [('2027-03-01', '1')]}], 'plusieurs_salaries': [{'nom': 'alice', 'taux': '14', 'jours': [('2027-03-01', '8.5'), ('2027-03-02', '8.5'), ('2027-03-03', '8.5'), ('2027-03-04', '8.5'), ('2027-03-05', '8.5')]}, {'nom': 'Élodie Martin-Lefèbvre', 'taux': '16.25', 'jours': [('2027-03-01', '8'), ('2027-03-02', '8'), ('2027-03-03', '8'), ('2027-03-04', '8'), ('2027-03-05', '8'), ('2027-03-06', '8')]}, {'nom': 'Bob', 'taux': '13', 'jours': [('2027-03-01', '7'), ('2027-03-02', '7'), ('2027-03-03', '7')]}], 'vide': [], 'desordre_et_semaines': [{'nom': 'Mercier', 'taux': '9.75', 'jours': [('2027-03-10', '12'), ('2027-03-01', '11'), ('2027-03-09', '12'), ('2027-03-02', '11'), ('2027-03-11', '12'), ('2027-03-03', '11'), ('2027-03-12', '10')]}]}

ATTENDU = {
    'semaine_45h': ('NOM;HEURES;HS25;HS50;MONTANT\nLEROY;35,00;8,00;2,00;480,00\n',
        'Leroy          35.00   8.00   2.00     480.00\n---------------------------------------------\nTOTAL                                  480.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "2.00"\n      },\n      "montant": "480.00",\n      "nom": "Leroy"\n    }\n  ],\n  "total": "480.00"\n}'),
    'chevauchement_annee': ('NOM;HEURES;HS25;HS50;MONTANT\nPETIT;35,00;8,00;2,00;576,00\n',
        'Petit          35.00   8.00   2.00     576.00\n---------------------------------------------\nTOTAL                                  576.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "2.00"\n      },\n      "montant": "576.00",\n      "nom": "Petit"\n    }\n  ],\n  "total": "576.00"\n}'),
    'meme_numero_annees_differentes': ('NOM;HEURES;HS25;HS50;MONTANT\nROUX;40,00;0,00;0,00;400,00\n',
        'Roux           40.00   0.00   0.00     400.00\n---------------------------------------------\nTOTAL                                  400.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "40.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "400.00",\n      "nom": "Roux"\n    }\n  ],\n  "total": "400.00"\n}'),
    'date_en_double': ('NOM;HEURES;HS25;HS50;MONTANT\nFAURE;35,00;5,00;0,00;412,50\n',
        'Faure          35.00   5.00   0.00     412.50\n---------------------------------------------\nTOTAL                                  412.50\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "5.00",\n        "sup50": "0.00"\n      },\n      "montant": "412.50",\n      "nom": "Faure"\n    }\n  ],\n  "total": "412.50"\n}'),
    'arrondi_unique': ('NOM;HEURES;HS25;HS50;MONTANT\nBLANC;70,00;1,00;0,00;713,21\n',
        'Blanc          70.00   1.00   0.00     713.21\n---------------------------------------------\nTOTAL                                  713.21\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "70.00",\n        "sup25": "1.00",\n        "sup50": "0.00"\n      },\n      "montant": "713.21",\n      "nom": "Blanc"\n    }\n  ],\n  "total": "713.21"\n}'),
    'dimanche_semaine_precedente': ('NOM;HEURES;HS25;HS50;MONTANT\nGARNIER;45,00;3,00;0,00;536,25\n',
        'Garnier        45.00   3.00   0.00     536.25\n---------------------------------------------\nTOTAL                                  536.25\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "45.00",\n        "sup25": "3.00",\n        "sup50": "0.00"\n      },\n      "montant": "536.25",\n      "nom": "Garnier"\n    }\n  ],\n  "total": "536.25"\n}'),
    'demi_superieur': ('NOM;HEURES;HS25;HS50;MONTANT\nCHEVALIER;1,00;0,00;0,00;12,35\n',
        'Chevalier       1.00   0.00   0.00      12.35\n---------------------------------------------\nTOTAL                                   12.35\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "1.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "12.35",\n      "nom": "Chevalier"\n    }\n  ],\n  "total": "12.35"\n}'),
    'plusieurs_salaries': ('NOM;HEURES;HS25;HS50;MONTANT\nALICE;35,00;7,50;0,00;621,25\nBOB;21,00;0,00;0,00;273,00\nÉLODIE MARTIN-LEFÈBVRE;35,00;8,00;5,00;853,13\n',
        'alice          35.00   7.50   0.00     621.25\nÉlodie Marti   35.00   8.00   5.00     853.13\nBob            21.00   0.00   0.00     273.00\n---------------------------------------------\nTOTAL                                 1747.38\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "21.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "273.00",\n      "nom": "Bob"\n    },\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "7.50",\n        "sup50": "0.00"\n      },\n      "montant": "621.25",\n      "nom": "alice"\n    },\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "5.00"\n      },\n      "montant": "853.13",\n      "nom": "Élodie Martin-Lefèbvre"\n    }\n  ],\n  "total": "1747.38"\n}'),
    'vide': ('NOM;HEURES;HS25;HS50;MONTANT\n',
        '---------------------------------------------\nTOTAL                                    0.00\n',
        '{\n  "employes": [],\n  "total": "0.00"\n}'),
    'desordre_et_semaines': ('NOM;HEURES;HS25;HS50;MONTANT\nMERCIER;68,00;8,00;3,00;804,38\n',
        'Mercier        68.00   8.00   3.00     804.38\n---------------------------------------------\nTOTAL                                  804.38\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "68.00",\n        "sup25": "8.00",\n        "sup50": "3.00"\n      },\n      "montant": "804.38",\n      "nom": "Mercier"\n    }\n  ],\n  "total": "804.38"\n}'),
}


class TestExports(unittest.TestCase):
    def test_semaine_45h(self):
        self.verifier('semaine_45h')

    def test_chevauchement_annee(self):
        self.verifier('chevauchement_annee')

    def test_meme_numero_annees_differentes(self):
        self.verifier('meme_numero_annees_differentes')

    def test_date_en_double(self):
        self.verifier('date_en_double')

    def test_arrondi_unique(self):
        self.verifier('arrondi_unique')

    def test_dimanche_semaine_precedente(self):
        self.verifier('dimanche_semaine_precedente')

    def test_demi_superieur(self):
        self.verifier('demi_superieur')

    def test_plusieurs_salaries(self):
        self.verifier('plusieurs_salaries')

    def test_vide(self):
        self.verifier('vide')

    def test_desordre_et_semaines(self):
        self.verifier('desordre_et_semaines')

    def verifier(self, nom):
        csv, texte, json_ = ATTENDU[nom]
        with self.subTest(format="csv"):
            self.assertEqual(export_csv(CAS[nom]), csv)
        with self.subTest(format="texte"):
            self.assertEqual(export_texte(CAS[nom]), texte)
        with self.subTest(format="json"):
            self.assertEqual(export_json(CAS[nom]), json_)

    def test_entree_intacte(self):
        import copy
        f = copy.deepcopy(CAS["plusieurs_salaries"])
        export_csv(f)
        export_texte(f)
        export_json(f)
        self.assertEqual(f, CAS["plusieurs_salaries"])


if __name__ == "__main__":
    unittest.main()
