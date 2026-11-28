import unittest
from datetime import date as d

from recurrence import occurrences


class TestMensuel(unittest.TestCase):
    def test_trente_et_un(self):
        self.assertEqual(occurrences(d(2027, 1, 31), "mensuel", nombre=4),
                         [d(2027, 1, 31), d(2027, 2, 28), d(2027, 3, 31), d(2027, 4, 30)])

    def test_dernier_jour(self):
        self.assertEqual(occurrences(d(2027, 1, 10), "mensuel", jour_du_mois=-1, nombre=3),
                         [d(2027, 1, 31), d(2027, 2, 28), d(2027, 3, 31)])

    def test_bissextile(self):
        self.assertEqual(occurrences(d(2028, 1, 30), "mensuel", nombre=3),
                         [d(2028, 1, 30), d(2028, 2, 29), d(2028, 3, 30)])

    def test_intervalle_et_mois_court(self):
        self.assertEqual(occurrences(d(2027, 1, 31), "mensuel", intervalle=3, nombre=3),
                         [d(2027, 1, 31), d(2027, 4, 30), d(2027, 7, 31)])

    def test_jour_avant_debut(self):
        self.assertEqual(occurrences(d(2027, 1, 20), "mensuel", jour_du_mois=5, nombre=2),
                         [d(2027, 2, 5), d(2027, 3, 5)])

    def test_jour_avant_debut_intervalle(self):
        self.assertEqual(occurrences(d(2027, 1, 20), "mensuel", jour_du_mois=5, intervalle=2, nombre=2),
                         [d(2027, 3, 5), d(2027, 5, 5)])

    def test_jour_du_mois_31_debut_en_fevrier(self):
        self.assertEqual(occurrences(d(2027, 2, 10), "mensuel", jour_du_mois=31, nombre=3),
                         [d(2027, 2, 28), d(2027, 3, 31), d(2027, 4, 30)])

    def test_jusqu_au(self):
        self.assertEqual(occurrences(d(2027, 1, 15), "mensuel", jusqu_au=d(2027, 3, 15)),
                         [d(2027, 1, 15), d(2027, 2, 15), d(2027, 3, 15)])

    def test_changement_d_annee(self):
        self.assertEqual(occurrences(d(2027, 11, 30), "mensuel", intervalle=2, nombre=3),
                         [d(2027, 11, 30), d(2028, 1, 30), d(2028, 3, 30)])


class TestHebdo(unittest.TestCase):
    def test_semaines_depuis_le_lundi(self):
        # 3 mars 2027 : mercredi ; semaine 0 = du 1er au 7 mars
        self.assertEqual(occurrences(d(2027, 3, 3), "hebdo", jours=["lun", "ven"], intervalle=2, nombre=4),
                         [d(2027, 3, 5), d(2027, 3, 15), d(2027, 3, 19), d(2027, 3, 29)])

    def test_jour_par_defaut(self):
        self.assertEqual(occurrences(d(2027, 3, 4), "hebdo", nombre=3),
                         [d(2027, 3, 4), d(2027, 3, 11), d(2027, 3, 18)])

    def test_ordre_des_jours_indifferent(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "hebdo", jours=["ven", "lun"], nombre=3),
                         [d(2027, 3, 1), d(2027, 3, 5), d(2027, 3, 8)])

    def test_changement_d_annee(self):
        self.assertEqual(occurrences(d(2026, 12, 30), "hebdo", jours=["lun"], nombre=2),
                         [d(2027, 1, 4), d(2027, 1, 11)])

    def test_intervalle_dimanche(self):
        # 7 mars 2027 : dimanche, dernier jour de la semaine 0
        self.assertEqual(occurrences(d(2027, 3, 7), "hebdo", jours=["sam", "dim"], intervalle=3, nombre=3),
                         [d(2027, 3, 7), d(2027, 3, 27), d(2027, 3, 28)])


class TestAnnuel(unittest.TestCase):
    def test_29_fevrier(self):
        self.assertEqual(occurrences(d(2028, 2, 29), "annuel", nombre=5),
                         [d(2028, 2, 29), d(2029, 2, 28), d(2030, 2, 28), d(2031, 2, 28), d(2032, 2, 29)])

    def test_intervalle(self):
        self.assertEqual(occurrences(d(2028, 2, 29), "annuel", intervalle=4, nombre=2),
                         [d(2028, 2, 29), d(2032, 2, 29)])

    def test_jusqu_au(self):
        self.assertEqual(occurrences(d(2027, 6, 1), "annuel", jusqu_au=d(2029, 6, 1)),
                         [d(2027, 6, 1), d(2028, 6, 1), d(2029, 6, 1)])


class TestBornesEtExclusions(unittest.TestCase):
    def test_exclusion_compte_dans_nombre(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "quotidien", nombre=3, exclusions=[d(2027, 3, 2)]),
                         [d(2027, 3, 1), d(2027, 3, 3)])

    def test_exclusion_hors_serie(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "quotidien", nombre=2, exclusions=[d(2027, 3, 9)]),
                         [d(2027, 3, 1), d(2027, 3, 2)])

    def test_nombre_zero(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "quotidien", nombre=0), [])

    def test_jusqu_au_avant_debut(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "quotidien", jusqu_au=d(2027, 2, 1)), [])

    def test_deux_bornes(self):
        self.assertEqual(len(occurrences(d(2027, 3, 1), "quotidien", nombre=10, jusqu_au=d(2027, 3, 3))), 3)
        self.assertEqual(len(occurrences(d(2027, 3, 1), "quotidien", nombre=2, jusqu_au=d(2027, 3, 10))), 2)

    def test_exclusion_avec_jusqu_au(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "quotidien", jusqu_au=d(2027, 3, 3),
                                     exclusions=[d(2027, 3, 3)]),
                         [d(2027, 3, 1), d(2027, 3, 2)])

    def test_exclusions_tuple_ou_ensemble(self):
        self.assertEqual(occurrences(d(2027, 3, 1), "quotidien", nombre=3, exclusions={d(2027, 3, 1)}),
                         [d(2027, 3, 2), d(2027, 3, 3)])


class TestOuvres(unittest.TestCase):
    def test_week_end_reporte_et_doublon(self):
        # 5 mars 2027 : vendredi
        self.assertEqual(occurrences(d(2027, 3, 5), "quotidien", nombre=3, ouvres=True),
                         [d(2027, 3, 5), d(2027, 3, 8)])

    def test_ferie_apres_week_end(self):
        # 1er mai 2027 : samedi ; le lundi 3 est férié
        self.assertEqual(occurrences(d(2027, 5, 1), "quotidien", nombre=1, ouvres=True, feries=[d(2027, 5, 3)]),
                         [d(2027, 5, 4)])

    def test_ferie_en_semaine(self):
        self.assertEqual(occurrences(d(2027, 3, 5), "quotidien", nombre=1, ouvres=True, feries=[d(2027, 3, 5)]),
                         [d(2027, 3, 8)])

    def test_feries_enchaines(self):
        self.assertEqual(occurrences(d(2027, 3, 5), "quotidien", nombre=5, ouvres=True,
                                     feries=[d(2027, 3, 5), d(2027, 3, 8)]),
                         [d(2027, 3, 9)])

    def test_report_au_dela_de_jusqu_au_garde(self):
        self.assertEqual(occurrences(d(2027, 3, 5), "quotidien", jusqu_au=d(2027, 3, 6), ouvres=True),
                         [d(2027, 3, 5), d(2027, 3, 8)])

    def test_exclusion_avant_report(self):
        self.assertEqual(occurrences(d(2027, 3, 6), "quotidien", nombre=2, ouvres=True, exclusions=[d(2027, 3, 8)]),
                         [d(2027, 3, 8)])
        self.assertEqual(occurrences(d(2027, 3, 6), "quotidien", nombre=1, ouvres=True, exclusions=[d(2027, 3, 6)]),
                         [])

    def test_feries_ignores_sans_ouvres(self):
        self.assertEqual(occurrences(d(2027, 3, 6), "quotidien", nombre=1, feries=[d(2027, 3, 6)]),
                         [d(2027, 3, 6)])

    def test_mensuel_ouvre(self):
        # 31 janvier 2027 : dimanche ; 28 février : dimanche ; 31 mars : mercredi
        self.assertEqual(occurrences(d(2027, 1, 31), "mensuel", nombre=3, ouvres=True),
                         [d(2027, 2, 1), d(2027, 3, 1), d(2027, 3, 31)])


class TestValidation(unittest.TestCase):
    def test_erreurs(self):
        cas = [
            dict(frequence="mensuelle", nombre=1),
            dict(frequence="quotidien", intervalle=0, nombre=1),
            dict(frequence="mensuel", jours=["lun"], nombre=1),
            dict(frequence="hebdo", jours=["lundi"], nombre=1),
            dict(frequence="hebdo", jours=[], nombre=1),
            dict(frequence="mensuel", jour_du_mois=0, nombre=1),
            dict(frequence="mensuel", jour_du_mois=32, nombre=1),
            dict(frequence="mensuel", jour_du_mois=-2, nombre=1),
            dict(frequence="hebdo", jour_du_mois=3, nombre=1),
            dict(frequence="quotidien"),
            dict(frequence="quotidien", nombre=-1),
        ]
        for c in cas:
            with self.subTest(**{k: str(v) for k, v in c.items()}), self.assertRaises(ValueError):
                occurrences(d(2027, 3, 1), **c)



class TestRang(unittest.TestCase):
    def test_deuxieme_mardi(self):
        self.assertEqual(occurrences(d(2027, 1, 1), "mensuel", jour_semaine="mar", rang=2, nombre=3),
                         [d(2027, 1, 12), d(2027, 2, 9), d(2027, 3, 9)])

    def test_dernier_vendredi(self):
        self.assertEqual(occurrences(d(2027, 1, 1), "mensuel", jour_semaine="ven", rang=-1, nombre=3),
                         [d(2027, 1, 29), d(2027, 2, 26), d(2027, 3, 26)])

    def test_cinquieme_lundi_mois_sautes(self):
        self.assertEqual(occurrences(d(2027, 1, 1), "mensuel", jour_semaine="lun", rang=5, nombre=2),
                         [d(2027, 3, 29), d(2027, 5, 31)])

    def test_rang_moins_cinq(self):
        self.assertEqual(occurrences(d(2027, 1, 1), "mensuel", jour_semaine="lun", rang=-5, nombre=2),
                         [d(2027, 3, 1), d(2027, 5, 3)])

    def test_rang_avant_debut(self):
        self.assertEqual(occurrences(d(2027, 1, 20), "mensuel", jour_semaine="lun", rang=1, nombre=2),
                         [d(2027, 2, 1), d(2027, 3, 1)])

    def test_rang_intervalle_et_jusqu_au(self):
        self.assertEqual(occurrences(d(2027, 1, 1), "mensuel", jour_semaine="lun", rang=5, intervalle=2,
                                     jusqu_au=d(2027, 12, 31)),
                         [d(2027, 3, 29), d(2027, 5, 31), d(2027, 11, 29)])


class TestReports(unittest.TestCase):
    def test_precedent(self):
        self.assertEqual(occurrences(d(2027, 5, 1), "quotidien", nombre=1, ouvres=True, report="precedent"),
                         [d(2027, 4, 30)])

    def test_precedent_doublons_et_avant_debut(self):
        self.assertEqual(occurrences(d(2027, 3, 6), "quotidien", nombre=3, ouvres=True, report="precedent"),
                         [d(2027, 3, 5), d(2027, 3, 8)])

    def test_precedent_avec_ferie(self):
        self.assertEqual(occurrences(d(2027, 3, 7), "quotidien", nombre=1, ouvres=True, report="precedent",
                                     feries=[d(2027, 3, 5)]),
                         [d(2027, 3, 4)])

    def test_suivant_modifie_fin_de_mois(self):
        self.assertEqual(occurrences(d(2027, 7, 31), "mensuel", nombre=1, ouvres=True, report="suivant_modifie"),
                         [d(2027, 7, 30)])

    def test_suivant_modifie_meme_mois(self):
        self.assertEqual(occurrences(d(2027, 3, 6), "quotidien", nombre=1, ouvres=True, report="suivant_modifie"),
                         [d(2027, 3, 8)])

    def test_suivant_modifie_ferie_fin_de_mois(self):
        self.assertEqual(occurrences(d(2027, 4, 30), "quotidien", nombre=1, ouvres=True, report="suivant_modifie",
                                     feries=[d(2027, 4, 30)]),
                         [d(2027, 4, 29)])

    def test_report_sans_ouvres_sans_effet(self):
        self.assertEqual(occurrences(d(2027, 3, 6), "quotidien", nombre=1, report="precedent"), [d(2027, 3, 6)])

    def test_erreurs(self):
        cas = [
            dict(frequence="quotidien", nombre=1, report="avant"),
            dict(frequence="mensuel", nombre=1, rang=2),
            dict(frequence="mensuel", nombre=1, jour_semaine="mar"),
            dict(frequence="hebdo", nombre=1, jour_semaine="mar", rang=1),
            dict(frequence="mensuel", nombre=1, jour_semaine="mar", rang=0),
            dict(frequence="mensuel", nombre=1, jour_semaine="mar", rang=6),
            dict(frequence="mensuel", nombre=1, jour_semaine="mar", rang=-6),
            dict(frequence="mensuel", nombre=1, jour_semaine="mardi", rang=1),
            dict(frequence="mensuel", nombre=1, jour_semaine="mar", rang=1, jour_du_mois=3),
        ]
        for c in cas:
            with self.subTest(**{k: str(v) for k, v in c.items()}), self.assertRaises(ValueError):
                occurrences(d(2027, 3, 1), **c)


CAS_ALEATOIRES = [
    (d(2028, 4, 24), 'hebdo', {'intervalle': 1, 'nombre': 0, 'exclusions': []},
     []),
    (d(2027, 6, 12), 'hebdo', {'intervalle': 1, 'jours': ['mar', 'lun', 'dim', 'sam'], 'jusqu_au': d(2027, 8, 27)},
     [d(2027, 6, 12), d(2027, 6, 13), d(2027, 6, 14), d(2027, 6, 15), d(2027, 6, 19), d(2027, 6, 20), d(2027, 6, 21), d(2027, 6, 22), d(2027, 6, 26), d(2027, 6, 27), d(2027, 6, 28), d(2027, 6, 29), d(2027, 7, 3), d(2027, 7, 4), d(2027, 7, 5), d(2027, 7, 6), d(2027, 7, 10), d(2027, 7, 11), d(2027, 7, 12), d(2027, 7, 13), d(2027, 7, 17), d(2027, 7, 18), d(2027, 7, 19), d(2027, 7, 20), d(2027, 7, 24), d(2027, 7, 25), d(2027, 7, 26), d(2027, 7, 27), d(2027, 7, 31), d(2027, 8, 1), d(2027, 8, 2), d(2027, 8, 3), d(2027, 8, 7), d(2027, 8, 8), d(2027, 8, 9), d(2027, 8, 10), d(2027, 8, 14), d(2027, 8, 15), d(2027, 8, 16), d(2027, 8, 17), d(2027, 8, 21), d(2027, 8, 22), d(2027, 8, 23), d(2027, 8, 24)]),
    (d(2027, 5, 23), 'hebdo', {'intervalle': 2, 'jours': ['mer', 'dim'], 'nombre': 2, 'exclusions': [d(2027, 5, 23), d(2027, 6, 2)], 'ouvres': True, 'report': 'suivant', 'feries': [d(2027, 8, 19), d(2027, 6, 28), d(2027, 6, 5), d(2027, 11, 16), d(2027, 6, 30)]},
     []),
    (d(2027, 5, 12), 'annuel', {'intervalle': 2, 'nombre': 5},
     [d(2027, 5, 12), d(2029, 5, 12), d(2031, 5, 12), d(2033, 5, 12), d(2035, 5, 12)]),
    (d(2028, 3, 12), 'mensuel', {'intervalle': 1, 'jour_semaine': 'mar', 'rang': -1, 'jusqu_au': d(2028, 12, 9), 'ouvres': True, 'report': 'precedent'},
     [d(2028, 3, 28), d(2028, 4, 25), d(2028, 5, 30), d(2028, 6, 27), d(2028, 7, 25), d(2028, 8, 29), d(2028, 9, 26), d(2028, 10, 31), d(2028, 11, 28)]),
    (d(2029, 3, 22), 'annuel', {'intervalle': 3, 'jusqu_au': d(2031, 12, 14), 'ouvres': True, 'report': 'suivant'},
     [d(2029, 3, 22)]),
    (d(2026, 7, 28), 'mensuel', {'intervalle': 1, 'jour_du_mois': 15, 'nombre': 3, 'exclusions': [d(2026, 8, 15)], 'ouvres': True, 'report': 'suivant'},
     [d(2026, 9, 15), d(2026, 10, 15)]),
    (d(2028, 5, 17), 'mensuel', {'intervalle': 1, 'nombre': 5, 'exclusions': [d(2028, 6, 17), d(2028, 5, 17)], 'ouvres': True, 'report': 'suivant'},
     [d(2028, 7, 17), d(2028, 8, 17), d(2028, 9, 18)]),
    (d(2028, 5, 24), 'annuel', {'intervalle': 1, 'jusqu_au': d(2030, 10, 18), 'exclusions': [d(2028, 5, 24)]},
     [d(2029, 5, 24), d(2030, 5, 24)]),
    (d(2029, 2, 22), 'mensuel', {'intervalle': 1, 'jour_du_mois': 1, 'jusqu_au': d(2029, 6, 21), 'exclusions': [d(2029, 6, 1)], 'ouvres': True, 'report': 'suivant', 'feries': [d(2029, 7, 8), d(2029, 3, 31)]},
     [d(2029, 3, 1), d(2029, 4, 2), d(2029, 5, 1)]),
    (d(2029, 1, 18), 'quotidien', {'intervalle': 1, 'jusqu_au': d(2029, 1, 15), 'ouvres': True, 'report': 'precedent', 'feries': [d(2029, 2, 26), d(2029, 3, 22)]},
     []),
    (d(2028, 5, 31), 'annuel', {'intervalle': 2, 'jusqu_au': d(2032, 6, 25), 'ouvres': True, 'report': 'precedent', 'feries': [d(2028, 10, 21), d(2028, 7, 13), d(2028, 6, 29), d(2028, 11, 23), d(2028, 11, 8), d(2028, 6, 3)]},
     [d(2028, 5, 31), d(2030, 5, 31), d(2032, 5, 31)]),
    (d(2027, 11, 28), 'mensuel', {'intervalle': 1, 'jour_du_mois': 15, 'nombre': 3, 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2027, 12, 15), d(2028, 1, 17), d(2028, 2, 15)]),
    (d(2029, 5, 22), 'mensuel', {'intervalle': 2, 'jour_semaine': 'mer', 'rang': 3, 'jusqu_au': d(2030, 6, 14)},
     [d(2029, 7, 18), d(2029, 9, 19), d(2029, 11, 21), d(2030, 1, 16), d(2030, 3, 20), d(2030, 5, 15)]),
    (d(2029, 12, 9), 'quotidien', {'intervalle': 1, 'nombre': 9, 'exclusions': [d(2029, 12, 9)]},
     [d(2029, 12, 10), d(2029, 12, 11), d(2029, 12, 12), d(2029, 12, 13), d(2029, 12, 14), d(2029, 12, 15), d(2029, 12, 16), d(2029, 12, 17)]),
    (d(2029, 9, 24), 'annuel', {'intervalle': 1, 'jusqu_au': d(2032, 7, 4), 'ouvres': True, 'report': 'precedent', 'feries': [d(2030, 3, 17), d(2030, 2, 1), d(2030, 1, 30), d(2029, 11, 9), d(2029, 11, 27), d(2030, 3, 28)]},
     [d(2029, 9, 24), d(2030, 9, 24), d(2031, 9, 24)]),
    (d(2028, 10, 5), 'mensuel', {'intervalle': 1, 'jour_du_mois': 31, 'nombre': 1},
     [d(2028, 10, 31)]),
    (d(2029, 7, 6), 'mensuel', {'intervalle': 1, 'jour_semaine': 'mar', 'rang': 4, 'nombre': 4},
     [d(2029, 7, 24), d(2029, 8, 28), d(2029, 9, 25), d(2029, 10, 23)]),
    (d(2028, 3, 8), 'mensuel', {'intervalle': 1, 'jour_du_mois': -1, 'nombre': 8, 'exclusions': [d(2028, 6, 30), d(2028, 8, 31)], 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2028, 3, 31), d(2028, 4, 28), d(2028, 5, 31), d(2028, 7, 31), d(2028, 9, 29), d(2028, 10, 31)]),
    (d(2029, 1, 12), 'mensuel', {'intervalle': 1, 'jusqu_au': d(2029, 10, 23)},
     [d(2029, 1, 12), d(2029, 2, 12), d(2029, 3, 12), d(2029, 4, 12), d(2029, 5, 12), d(2029, 6, 12), d(2029, 7, 12), d(2029, 8, 12), d(2029, 9, 12), d(2029, 10, 12)]),
    (d(2029, 12, 24), 'hebdo', {'intervalle': 3, 'jours': ['dim', 'mer', 'mar', 'jeu'], 'jusqu_au': d(2030, 2, 2), 'ouvres': True, 'report': 'precedent', 'feries': [d(2030, 6, 20), d(2030, 3, 14), d(2030, 4, 8)]},
     [d(2029, 12, 25), d(2029, 12, 26), d(2029, 12, 27), d(2029, 12, 28), d(2030, 1, 15), d(2030, 1, 16), d(2030, 1, 17), d(2030, 1, 18)]),
    (d(2027, 1, 10), 'hebdo', {'intervalle': 3, 'jours': ['dim', 'lun', 'ven', 'mar'], 'nombre': 2, 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2027, 1, 11), d(2027, 1, 25)]),
    (d(2028, 11, 9), 'annuel', {'intervalle': 2, 'nombre': 5, 'ouvres': True, 'report': 'precedent'},
     [d(2028, 11, 9), d(2030, 11, 8), d(2032, 11, 9), d(2034, 11, 9), d(2036, 11, 7)]),
    (d(2026, 8, 13), 'quotidien', {'intervalle': 1, 'nombre': 6},
     [d(2026, 8, 13), d(2026, 8, 14), d(2026, 8, 15), d(2026, 8, 16), d(2026, 8, 17), d(2026, 8, 18)]),
    (d(2028, 3, 3), 'annuel', {'intervalle': 2, 'jusqu_au': d(2029, 2, 25), 'exclusions': [d(2028, 3, 3)]},
     []),
    (d(2027, 9, 22), 'mensuel', {'intervalle': 1, 'jour_du_mois': 1, 'jusqu_au': d(2028, 4, 21)},
     [d(2027, 10, 1), d(2027, 11, 1), d(2027, 12, 1), d(2028, 1, 1), d(2028, 2, 1), d(2028, 3, 1), d(2028, 4, 1)]),
    (d(2026, 10, 19), 'quotidien', {'intervalle': 1, 'nombre': 6, 'jusqu_au': d(2026, 11, 18), 'exclusions': [d(2026, 10, 22)]},
     [d(2026, 10, 19), d(2026, 10, 20), d(2026, 10, 21), d(2026, 10, 23), d(2026, 10, 24)]),
    (d(2028, 10, 3), 'hebdo', {'intervalle': 2, 'jours': ['jeu', 'sam', 'ven', 'dim'], 'nombre': 9},
     [d(2028, 10, 5), d(2028, 10, 6), d(2028, 10, 7), d(2028, 10, 8), d(2028, 10, 19), d(2028, 10, 20), d(2028, 10, 21), d(2028, 10, 22), d(2028, 11, 2)]),
    (d(2027, 9, 14), 'hebdo', {'intervalle': 2, 'jours': ['jeu'], 'jusqu_au': d(2027, 11, 15), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2028, 2, 28), d(2027, 11, 27), d(2028, 1, 8), d(2027, 10, 27), d(2028, 2, 16)]},
     [d(2027, 9, 16), d(2027, 9, 30), d(2027, 10, 14), d(2027, 10, 28), d(2027, 11, 11)]),
    (d(2029, 12, 3), 'quotidien', {'intervalle': 1, 'nombre': 6, 'ouvres': True, 'report': 'precedent', 'feries': [d(2029, 12, 6), d(2030, 3, 31), d(2029, 12, 22), d(2030, 3, 16)]},
     [d(2029, 12, 3), d(2029, 12, 4), d(2029, 12, 5), d(2029, 12, 7)]),
    (d(2027, 12, 18), 'hebdo', {'intervalle': 1, 'nombre': 6},
     [d(2027, 12, 18), d(2027, 12, 25), d(2028, 1, 1), d(2028, 1, 8), d(2028, 1, 15), d(2028, 1, 22)]),
    (d(2028, 3, 2), 'quotidien', {'intervalle': 1, 'jusqu_au': d(2028, 3, 22), 'ouvres': True, 'report': 'precedent', 'feries': [d(2028, 7, 17), d(2028, 6, 2), d(2028, 4, 28)]},
     [d(2028, 3, 2), d(2028, 3, 3), d(2028, 3, 6), d(2028, 3, 7), d(2028, 3, 8), d(2028, 3, 9), d(2028, 3, 10), d(2028, 3, 13), d(2028, 3, 14), d(2028, 3, 15), d(2028, 3, 16), d(2028, 3, 17), d(2028, 3, 20), d(2028, 3, 21), d(2028, 3, 22)]),
    (d(2029, 8, 20), 'quotidien', {'intervalle': 1, 'jusqu_au': d(2029, 8, 21), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2029, 9, 28), d(2029, 10, 17), d(2029, 9, 19), d(2029, 12, 2), d(2030, 2, 12)]},
     [d(2029, 8, 20), d(2029, 8, 21)]),
    (d(2027, 9, 2), 'quotidien', {'intervalle': 3, 'nombre': 3},
     [d(2027, 9, 2), d(2027, 9, 5), d(2027, 9, 8)]),
    (d(2028, 12, 12), 'quotidien', {'intervalle': 3, 'nombre': 7, 'exclusions': [d(2028, 12, 24)]},
     [d(2028, 12, 12), d(2028, 12, 15), d(2028, 12, 18), d(2028, 12, 21), d(2028, 12, 27), d(2028, 12, 30)]),
    (d(2027, 9, 8), 'hebdo', {'intervalle': 1, 'jours': ['dim', 'ven', 'lun'], 'jusqu_au': d(2027, 11, 6), 'exclusions': [d(2027, 10, 4), d(2027, 10, 24)], 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2027, 10, 15), d(2028, 1, 13), d(2028, 2, 25), d(2028, 1, 22), d(2028, 1, 28)]},
     [d(2027, 9, 10), d(2027, 9, 13), d(2027, 9, 17), d(2027, 9, 20), d(2027, 9, 24), d(2027, 9, 27), d(2027, 10, 1), d(2027, 10, 4), d(2027, 10, 8), d(2027, 10, 11), d(2027, 10, 18), d(2027, 10, 22), d(2027, 10, 25), d(2027, 10, 29), d(2027, 11, 1), d(2027, 11, 5)]),
    (d(2026, 10, 28), 'quotidien', {'intervalle': 3, 'jusqu_au': d(2026, 11, 21)},
     [d(2026, 10, 28), d(2026, 10, 31), d(2026, 11, 3), d(2026, 11, 6), d(2026, 11, 9), d(2026, 11, 12), d(2026, 11, 15), d(2026, 11, 18), d(2026, 11, 21)]),
    (d(2028, 12, 3), 'hebdo', {'intervalle': 1, 'jours': ['mer', 'jeu', 'ven'], 'nombre': 7, 'jusqu_au': d(2028, 12, 6), 'ouvres': True, 'report': 'suivant'},
     [d(2028, 12, 6)]),
    (d(2028, 7, 2), 'annuel', {'intervalle': 1, 'nombre': 1, 'jusqu_au': d(2029, 8, 11), 'exclusions': [d(2028, 7, 2)], 'ouvres': True, 'report': 'suivant'},
     []),
    (d(2028, 2, 13), 'mensuel', {'intervalle': 2, 'jusqu_au': d(2028, 12, 1), 'exclusions': [d(2028, 10, 13)], 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2028, 2, 14), d(2028, 4, 13), d(2028, 6, 13), d(2028, 8, 14)]),
    (d(2028, 11, 14), 'mensuel', {'intervalle': 1, 'jour_semaine': 'ven', 'rang': 3, 'nombre': 8, 'exclusions': [d(2028, 11, 17), d(2029, 3, 16)]},
     [d(2028, 12, 15), d(2029, 1, 19), d(2029, 2, 16), d(2029, 4, 20), d(2029, 5, 18), d(2029, 6, 15)]),
    (d(2029, 12, 24), 'quotidien', {'intervalle': 3, 'nombre': 7, 'ouvres': True, 'report': 'suivant'},
     [d(2029, 12, 24), d(2029, 12, 27), d(2029, 12, 31), d(2030, 1, 2), d(2030, 1, 7), d(2030, 1, 8), d(2030, 1, 11)]),
    (d(2027, 2, 19), 'quotidien', {'intervalle': 1, 'nombre': 7, 'exclusions': [d(2027, 2, 20)]},
     [d(2027, 2, 19), d(2027, 2, 21), d(2027, 2, 22), d(2027, 2, 23), d(2027, 2, 24), d(2027, 2, 25)]),
    (d(2026, 7, 18), 'quotidien', {'intervalle': 2, 'jusqu_au': d(2026, 7, 16)},
     []),
    (d(2028, 2, 26), 'quotidien', {'intervalle': 2, 'jusqu_au': d(2028, 3, 16), 'ouvres': True, 'report': 'suivant'},
     [d(2028, 2, 28), d(2028, 3, 1), d(2028, 3, 3), d(2028, 3, 6), d(2028, 3, 7), d(2028, 3, 9), d(2028, 3, 13), d(2028, 3, 15)]),
    (d(2029, 6, 7), 'mensuel', {'intervalle': 3, 'nombre': 9, 'ouvres': True, 'report': 'precedent'},
     [d(2029, 6, 7), d(2029, 9, 7), d(2029, 12, 7), d(2030, 3, 7), d(2030, 6, 7), d(2030, 9, 6), d(2030, 12, 6), d(2031, 3, 7), d(2031, 6, 6)]),
    (d(2028, 11, 25), 'hebdo', {'intervalle': 1, 'jours': ['ven', 'mer', 'jeu'], 'nombre': 1, 'jusqu_au': d(2029, 2, 17), 'exclusions': [d(2028, 11, 29)], 'ouvres': True, 'report': 'suivant', 'feries': [d(2029, 5, 29), d(2029, 5, 31), d(2028, 12, 26)]},
     []),
    (d(2026, 9, 1), 'hebdo', {'intervalle': 1, 'jours': ['mar', 'lun', 'ven', 'mer'], 'nombre': 8, 'exclusions': [d(2026, 9, 8), d(2026, 9, 14)], 'ouvres': True, 'report': 'precedent'},
     [d(2026, 9, 1), d(2026, 9, 2), d(2026, 9, 4), d(2026, 9, 7), d(2026, 9, 9), d(2026, 9, 11)]),
    (d(2029, 6, 29), 'mensuel', {'intervalle': 3, 'nombre': 1, 'exclusions': [d(2029, 6, 29)]},
     []),
    (d(2027, 3, 17), 'mensuel', {'intervalle': 3, 'jour_semaine': 'lun', 'rang': 2, 'nombre': 7, 'exclusions': [d(2028, 9, 11), d(2028, 3, 13)], 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2027, 9, 14), d(2027, 5, 4), d(2027, 8, 13), d(2027, 4, 20), d(2027, 6, 9)]},
     [d(2027, 6, 14), d(2027, 9, 13), d(2027, 12, 13), d(2028, 6, 12), d(2028, 12, 11)]),
    (d(2026, 4, 26), 'hebdo', {'intervalle': 1, 'jours': ['ven', 'lun'], 'nombre': 9, 'ouvres': True, 'report': 'precedent', 'feries': [d(2026, 8, 12), d(2026, 7, 12), d(2026, 6, 13)]},
     [d(2026, 4, 27), d(2026, 5, 1), d(2026, 5, 4), d(2026, 5, 8), d(2026, 5, 11), d(2026, 5, 15), d(2026, 5, 18), d(2026, 5, 22), d(2026, 5, 25)]),
    (d(2026, 5, 30), 'annuel', {'intervalle': 1, 'nombre': 6, 'exclusions': [d(2029, 5, 30)]},
     [d(2026, 5, 30), d(2027, 5, 30), d(2028, 5, 30), d(2030, 5, 30), d(2031, 5, 30)]),
    (d(2026, 2, 12), 'mensuel', {'intervalle': 3, 'jour_du_mois': 30, 'nombre': 8, 'jusqu_au': d(2026, 3, 26), 'ouvres': True, 'report': 'suivant'},
     [d(2026, 3, 2)]),
    (d(2026, 3, 2), 'hebdo', {'intervalle': 3, 'jours': ['ven', 'dim'], 'nombre': 4, 'exclusions': [d(2026, 3, 29)]},
     [d(2026, 3, 6), d(2026, 3, 8), d(2026, 3, 27)]),
    (d(2027, 12, 13), 'annuel', {'intervalle': 3, 'jusqu_au': d(2032, 1, 19), 'exclusions': [d(2027, 12, 13)]},
     [d(2030, 12, 13)]),
    (d(2027, 12, 7), 'mensuel', {'intervalle': 3, 'jour_du_mois': 2, 'nombre': 9, 'ouvres': True, 'report': 'suivant', 'feries': [d(2028, 5, 12), d(2028, 5, 5), d(2028, 4, 23)]},
     [d(2028, 3, 2), d(2028, 6, 2), d(2028, 9, 4), d(2028, 12, 4), d(2029, 3, 2), d(2029, 6, 4), d(2029, 9, 3), d(2029, 12, 3), d(2030, 3, 4)]),
    (d(2027, 1, 17), 'annuel', {'intervalle': 1, 'jusqu_au': d(2032, 7, 6), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2027, 5, 31), d(2027, 7, 26), d(2027, 5, 5), d(2027, 5, 28), d(2027, 5, 27), d(2027, 4, 6)]},
     [d(2027, 1, 18), d(2028, 1, 17), d(2029, 1, 17), d(2030, 1, 17), d(2031, 1, 17), d(2032, 1, 19)]),
    (d(2027, 7, 9), 'quotidien', {'intervalle': 1, 'nombre': 8, 'jusqu_au': d(2027, 7, 7)},
     []),
    (d(2027, 11, 8), 'quotidien', {'intervalle': 1, 'nombre': 4, 'exclusions': [d(2027, 11, 10), d(2027, 11, 9)], 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2028, 3, 11), d(2027, 11, 26), d(2028, 2, 19), d(2028, 1, 6), d(2028, 3, 6), d(2028, 3, 11)]},
     [d(2027, 11, 8), d(2027, 11, 11)]),
    (d(2027, 12, 30), 'hebdo', {'intervalle': 1, 'jours': ['dim'], 'nombre': 3},
     [d(2028, 1, 2), d(2028, 1, 9), d(2028, 1, 16)]),
    (d(2029, 4, 29), 'quotidien', {'intervalle': 1, 'jusqu_au': d(2029, 5, 28), 'ouvres': True, 'report': 'precedent', 'feries': [d(2029, 11, 9), d(2029, 7, 4), d(2029, 6, 5), d(2029, 11, 12), d(2029, 8, 29), d(2029, 8, 9)]},
     [d(2029, 4, 27), d(2029, 4, 30), d(2029, 5, 1), d(2029, 5, 2), d(2029, 5, 3), d(2029, 5, 4), d(2029, 5, 7), d(2029, 5, 8), d(2029, 5, 9), d(2029, 5, 10), d(2029, 5, 11), d(2029, 5, 14), d(2029, 5, 15), d(2029, 5, 16), d(2029, 5, 17), d(2029, 5, 18), d(2029, 5, 21), d(2029, 5, 22), d(2029, 5, 23), d(2029, 5, 24), d(2029, 5, 25), d(2029, 5, 28)]),
    (d(2027, 2, 20), 'quotidien', {'intervalle': 1, 'nombre': 1, 'exclusions': [d(2027, 2, 20)], 'ouvres': True, 'report': 'precedent'},
     []),
    (d(2027, 9, 7), 'mensuel', {'intervalle': 3, 'jour_semaine': 'ven', 'rang': 1, 'nombre': 0, 'exclusions': [], 'ouvres': True, 'report': 'precedent', 'feries': [d(2027, 10, 26), d(2028, 2, 29), d(2027, 12, 15)]},
     []),
    (d(2029, 7, 2), 'quotidien', {'intervalle': 3, 'nombre': 4, 'jusqu_au': d(2029, 7, 22), 'exclusions': [d(2029, 7, 5)]},
     [d(2029, 7, 2), d(2029, 7, 8), d(2029, 7, 11)]),
    (d(2028, 8, 6), 'quotidien', {'intervalle': 1, 'jusqu_au': d(2028, 8, 29), 'exclusions': [d(2028, 8, 16), d(2028, 8, 15)]},
     [d(2028, 8, 6), d(2028, 8, 7), d(2028, 8, 8), d(2028, 8, 9), d(2028, 8, 10), d(2028, 8, 11), d(2028, 8, 12), d(2028, 8, 13), d(2028, 8, 14), d(2028, 8, 17), d(2028, 8, 18), d(2028, 8, 19), d(2028, 8, 20), d(2028, 8, 21), d(2028, 8, 22), d(2028, 8, 23), d(2028, 8, 24), d(2028, 8, 25), d(2028, 8, 26), d(2028, 8, 27), d(2028, 8, 28), d(2028, 8, 29)]),
    (d(2026, 4, 16), 'quotidien', {'intervalle': 1, 'nombre': 3},
     [d(2026, 4, 16), d(2026, 4, 17), d(2026, 4, 18)]),
    (d(2029, 1, 22), 'quotidien', {'intervalle': 2, 'nombre': 6, 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2029, 1, 22), d(2029, 1, 24), d(2029, 1, 26), d(2029, 1, 29), d(2029, 1, 30), d(2029, 2, 1)]),
    (d(2028, 2, 2), 'mensuel', {'intervalle': 3, 'jour_du_mois': 14, 'jusqu_au': d(2028, 8, 23), 'ouvres': True, 'report': 'precedent', 'feries': [d(2028, 8, 14), d(2028, 4, 24), d(2028, 2, 14), d(2028, 7, 5), d(2028, 6, 24)]},
     [d(2028, 2, 11), d(2028, 5, 12), d(2028, 8, 11)]),
    (d(2028, 5, 18), 'mensuel', {'intervalle': 1, 'jour_semaine': 'jeu', 'rang': -1, 'jusqu_au': d(2029, 4, 14)},
     [d(2028, 5, 25), d(2028, 6, 29), d(2028, 7, 27), d(2028, 8, 31), d(2028, 9, 28), d(2028, 10, 26), d(2028, 11, 30), d(2028, 12, 28), d(2029, 1, 25), d(2029, 2, 22), d(2029, 3, 29)]),
    (d(2029, 4, 17), 'quotidien', {'intervalle': 1, 'nombre': 8, 'jusqu_au': d(2029, 5, 8), 'exclusions': [d(2029, 4, 18), d(2029, 4, 23)]},
     [d(2029, 4, 17), d(2029, 4, 19), d(2029, 4, 20), d(2029, 4, 21), d(2029, 4, 22), d(2029, 4, 24)]),
    (d(2027, 8, 30), 'mensuel', {'intervalle': 2, 'jour_du_mois': -1, 'nombre': 4, 'exclusions': [d(2028, 2, 29)], 'ouvres': True, 'report': 'suivant', 'feries': [d(2027, 12, 30), d(2027, 10, 27), d(2027, 12, 21), d(2028, 2, 19), d(2028, 3, 10)]},
     [d(2027, 8, 31), d(2027, 11, 1), d(2027, 12, 31)]),
    (d(2028, 1, 4), 'annuel', {'intervalle': 1, 'nombre': 0, 'jusqu_au': d(2028, 7, 10), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2028, 7, 3)]},
     []),
    (d(2026, 1, 2), 'hebdo', {'intervalle': 1, 'jours': ['mar', 'dim'], 'nombre': 1, 'exclusions': [d(2026, 1, 4)], 'ouvres': True, 'report': 'suivant_modifie'},
     []),
    (d(2028, 2, 25), 'mensuel', {'intervalle': 2, 'nombre': 0, 'exclusions': [], 'ouvres': True, 'report': 'suivant', 'feries': [d(2028, 5, 21), d(2028, 4, 6)]},
     []),
    (d(2028, 6, 7), 'mensuel', {'intervalle': 1, 'jour_semaine': 'sam', 'rang': -2, 'jusqu_au': d(2028, 11, 12), 'exclusions': [d(2028, 7, 22)]},
     [d(2028, 6, 17), d(2028, 8, 19), d(2028, 9, 23), d(2028, 10, 21)]),
    (d(2028, 7, 21), 'mensuel', {'intervalle': 2, 'jour_du_mois': -1, 'nombre': 8, 'exclusions': [d(2029, 9, 30), d(2029, 3, 31)], 'ouvres': True, 'report': 'suivant'},
     [d(2028, 7, 31), d(2028, 10, 2), d(2028, 11, 30), d(2029, 1, 31), d(2029, 5, 31), d(2029, 7, 31)]),
    (d(2026, 12, 15), 'hebdo', {'intervalle': 1, 'jours': ['mer', 'sam', 'jeu'], 'nombre': 9, 'jusqu_au': d(2026, 12, 31), 'ouvres': True, 'report': 'precedent', 'feries': [d(2027, 3, 14), d(2027, 5, 5)]},
     [d(2026, 12, 16), d(2026, 12, 17), d(2026, 12, 18), d(2026, 12, 23), d(2026, 12, 24), d(2026, 12, 25), d(2026, 12, 30), d(2026, 12, 31)]),
    (d(2029, 3, 24), 'mensuel', {'intervalle': 3, 'jour_semaine': 'mer', 'rang': -1, 'jusqu_au': d(2030, 4, 17), 'exclusions': [d(2029, 6, 27)]},
     [d(2029, 3, 28), d(2029, 9, 26), d(2029, 12, 26), d(2030, 3, 27)]),
    (d(2026, 6, 4), 'annuel', {'intervalle': 1, 'nombre': 4, 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2026, 6, 6)]},
     [d(2026, 6, 4), d(2027, 6, 4), d(2028, 6, 5), d(2029, 6, 4)]),
    (d(2027, 6, 14), 'hebdo', {'intervalle': 3, 'jours': ['jeu', 'sam', 'mar', 'ven'], 'nombre': 8},
     [d(2027, 6, 15), d(2027, 6, 17), d(2027, 6, 18), d(2027, 6, 19), d(2027, 7, 6), d(2027, 7, 8), d(2027, 7, 9), d(2027, 7, 10)]),
    (d(2027, 1, 18), 'mensuel', {'intervalle': 1, 'jour_semaine': 'mer', 'rang': -1, 'nombre': 4, 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2027, 1, 27), d(2027, 2, 24), d(2027, 3, 31), d(2027, 4, 28)]),
    (d(2026, 3, 1), 'mensuel', {'intervalle': 3, 'jour_semaine': 'ven', 'rang': 1, 'jusqu_au': d(2026, 11, 18), 'exclusions': [d(2026, 3, 6)], 'ouvres': True, 'report': 'precedent', 'feries': [d(2026, 3, 1), d(2026, 5, 17), d(2026, 3, 3), d(2026, 7, 5)]},
     [d(2026, 6, 5), d(2026, 9, 4)]),
    (d(2026, 11, 6), 'mensuel', {'intervalle': 1, 'jour_semaine': 'dim', 'rang': 4, 'nombre': 4, 'jusqu_au': d(2027, 1, 24), 'exclusions': [d(2027, 1, 24)]},
     [d(2026, 11, 22), d(2026, 12, 27)]),
    (d(2026, 1, 9), 'annuel', {'intervalle': 2, 'jusqu_au': d(2026, 12, 2), 'exclusions': [d(2026, 1, 9)]},
     []),
    (d(2029, 10, 26), 'annuel', {'intervalle': 1, 'nombre': 5, 'jusqu_au': d(2034, 8, 17), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2030, 3, 21), d(2030, 4, 15), d(2029, 11, 1), d(2030, 2, 15), d(2030, 2, 14), d(2029, 12, 30)]},
     [d(2029, 10, 26), d(2030, 10, 28), d(2031, 10, 27), d(2032, 10, 26), d(2033, 10, 26)]),
    (d(2027, 12, 3), 'mensuel', {'intervalle': 3, 'jour_semaine': 'dim', 'rang': -2, 'nombre': 7, 'exclusions': [d(2028, 9, 17), d(2029, 6, 17)], 'ouvres': True, 'report': 'precedent', 'feries': [d(2028, 2, 8), d(2027, 12, 29), d(2028, 1, 10)]},
     [d(2027, 12, 17), d(2028, 3, 17), d(2028, 6, 16), d(2028, 12, 22), d(2029, 3, 16)]),
    (d(2026, 1, 18), 'mensuel', {'intervalle': 1, 'jusqu_au': d(2026, 4, 11), 'exclusions': [d(2026, 3, 18)]},
     [d(2026, 1, 18), d(2026, 2, 18)]),
    (d(2028, 11, 20), 'quotidien', {'intervalle': 2, 'nombre': 5, 'jusqu_au': d(2028, 12, 4), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2029, 5, 5), d(2029, 3, 15)]},
     [d(2028, 11, 20), d(2028, 11, 22), d(2028, 11, 24), d(2028, 11, 27), d(2028, 11, 28)]),
    (d(2026, 3, 11), 'mensuel', {'intervalle': 1, 'jour_semaine': 'sam', 'rang': 2, 'jusqu_au': d(2026, 7, 20), 'ouvres': True, 'report': 'suivant'},
     [d(2026, 3, 16), d(2026, 4, 13), d(2026, 5, 11), d(2026, 6, 15), d(2026, 7, 13)]),
    (d(2027, 12, 1), 'hebdo', {'intervalle': 1, 'jours': ['jeu'], 'nombre': 3, 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2028, 5, 11), d(2028, 3, 14), d(2028, 3, 25), d(2027, 12, 18), d(2027, 12, 10), d(2028, 1, 13)]},
     [d(2027, 12, 2), d(2027, 12, 9), d(2027, 12, 16)]),
    (d(2026, 3, 28), 'mensuel', {'intervalle': 2, 'jour_du_mois': 29, 'nombre': 8, 'jusqu_au': d(2026, 4, 24), 'ouvres': True, 'report': 'precedent', 'feries': [d(2026, 7, 28), d(2026, 9, 9), d(2026, 9, 6), d(2026, 7, 20), d(2026, 8, 24), d(2026, 5, 13)]},
     [d(2026, 3, 27)]),
    (d(2026, 5, 17), 'annuel', {'intervalle': 2, 'nombre': 0, 'exclusions': [], 'ouvres': True, 'report': 'suivant', 'feries': [d(2026, 8, 9), d(2026, 5, 25), d(2026, 5, 31), d(2026, 12, 1), d(2026, 9, 26), d(2026, 7, 20)]},
     []),
    (d(2026, 2, 5), 'mensuel', {'intervalle': 1, 'jour_semaine': 'mer', 'rang': 2, 'nombre': 2},
     [d(2026, 2, 11), d(2026, 3, 11)]),
    (d(2029, 4, 7), 'mensuel', {'intervalle': 1, 'jour_semaine': 'dim', 'rang': 4, 'nombre': 9, 'jusqu_au': d(2029, 12, 29), 'ouvres': True, 'report': 'suivant'},
     [d(2029, 4, 23), d(2029, 5, 28), d(2029, 6, 25), d(2029, 7, 23), d(2029, 8, 27), d(2029, 9, 24), d(2029, 10, 29), d(2029, 11, 26), d(2029, 12, 24)]),
    (d(2026, 2, 19), 'hebdo', {'intervalle': 1, 'jours': ['mer', 'lun', 'ven', 'sam'], 'nombre': 2},
     [d(2026, 2, 20), d(2026, 2, 21)]),
    (d(2027, 2, 22), 'quotidien', {'intervalle': 3, 'jusqu_au': d(2027, 3, 5), 'ouvres': True, 'report': 'suivant', 'feries': [d(2027, 5, 29), d(2027, 7, 5), d(2027, 6, 26)]},
     [d(2027, 2, 22), d(2027, 2, 25), d(2027, 3, 1), d(2027, 3, 3)]),
    (d(2026, 1, 8), 'quotidien', {'intervalle': 1, 'jusqu_au': d(2026, 1, 12), 'exclusions': [d(2026, 1, 12)], 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2026, 1, 8), d(2026, 1, 9), d(2026, 1, 12)]),
    (d(2029, 12, 7), 'annuel', {'intervalle': 3, 'nombre': 6, 'exclusions': [d(2044, 12, 7), d(2035, 12, 7)], 'ouvres': True, 'report': 'suivant', 'feries': [d(2030, 5, 14), d(2030, 4, 29), d(2030, 3, 31), d(2030, 4, 8), d(2030, 4, 3), d(2030, 3, 4)]},
     [d(2029, 12, 7), d(2032, 12, 7), d(2038, 12, 7), d(2041, 12, 9)]),
    (d(2026, 6, 22), 'quotidien', {'intervalle': 1, 'jusqu_au': d(2026, 6, 22)},
     [d(2026, 6, 22)]),
    (d(2027, 3, 25), 'hebdo', {'intervalle': 3, 'jours': ['lun', 'jeu', 'mer', 'ven'], 'nombre': 3, 'ouvres': True, 'report': 'precedent', 'feries': [d(2027, 6, 28)]},
     [d(2027, 3, 25), d(2027, 3, 26), d(2027, 4, 12)]),
    (d(2028, 8, 4), 'mensuel', {'intervalle': 1, 'jour_du_mois': 15, 'jusqu_au': d(2028, 8, 13)},
     []),
    (d(2029, 9, 6), 'hebdo', {'intervalle': 1, 'jours': ['dim', 'ven'], 'jusqu_au': d(2029, 10, 13), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2029, 9, 15), d(2030, 1, 21), d(2030, 1, 24), d(2030, 2, 11), d(2029, 10, 30), d(2030, 1, 7)]},
     [d(2029, 9, 7), d(2029, 9, 10), d(2029, 9, 14), d(2029, 9, 17), d(2029, 9, 21), d(2029, 9, 24), d(2029, 9, 28), d(2029, 10, 5), d(2029, 10, 8), d(2029, 10, 12)]),
    (d(2028, 4, 26), 'hebdo', {'intervalle': 3, 'jours': ['sam', 'mar'], 'jusqu_au': d(2028, 5, 9), 'exclusions': [d(2028, 4, 29)], 'ouvres': True, 'report': 'suivant_modifie'},
     []),
    (d(2029, 3, 17), 'hebdo', {'intervalle': 1, 'jours': ['jeu', 'mar', 'mer', 'ven'], 'jusqu_au': d(2029, 5, 26), 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2029, 3, 20), d(2029, 3, 21), d(2029, 3, 22), d(2029, 3, 23), d(2029, 3, 27), d(2029, 3, 28), d(2029, 3, 29), d(2029, 3, 30), d(2029, 4, 3), d(2029, 4, 4), d(2029, 4, 5), d(2029, 4, 6), d(2029, 4, 10), d(2029, 4, 11), d(2029, 4, 12), d(2029, 4, 13), d(2029, 4, 17), d(2029, 4, 18), d(2029, 4, 19), d(2029, 4, 20), d(2029, 4, 24), d(2029, 4, 25), d(2029, 4, 26), d(2029, 4, 27), d(2029, 5, 1), d(2029, 5, 2), d(2029, 5, 3), d(2029, 5, 4), d(2029, 5, 8), d(2029, 5, 9), d(2029, 5, 10), d(2029, 5, 11), d(2029, 5, 15), d(2029, 5, 16), d(2029, 5, 17), d(2029, 5, 18), d(2029, 5, 22), d(2029, 5, 23), d(2029, 5, 24), d(2029, 5, 25)]),
    (d(2027, 11, 9), 'mensuel', {'intervalle': 1, 'jour_du_mois': 1, 'nombre': 7, 'ouvres': True, 'report': 'precedent', 'feries': [d(2027, 11, 10), d(2028, 2, 29), d(2027, 11, 24), d(2028, 2, 24), d(2027, 12, 4)]},
     [d(2027, 12, 1), d(2027, 12, 31), d(2028, 2, 1), d(2028, 3, 1), d(2028, 3, 31), d(2028, 5, 1), d(2028, 6, 1)]),
    (d(2027, 2, 19), 'mensuel', {'intervalle': 2, 'jour_semaine': 'mar', 'rang': 5, 'jusqu_au': d(2027, 7, 12), 'exclusions': [d(2027, 6, 29)], 'ouvres': True, 'report': 'precedent', 'feries': [d(2027, 8, 5), d(2027, 4, 26), d(2027, 8, 15)]},
     []),
    (d(2029, 12, 27), 'mensuel', {'intervalle': 1, 'jour_semaine': 'dim', 'rang': -2, 'nombre': 4, 'ouvres': True, 'report': 'precedent', 'feries': [d(2030, 1, 8), d(2030, 3, 22)]},
     [d(2030, 1, 18), d(2030, 2, 15), d(2030, 3, 21), d(2030, 4, 19)]),
    (d(2028, 9, 10), 'mensuel', {'intervalle': 1, 'jour_du_mois': -1, 'nombre': 3, 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2028, 10, 18), d(2028, 9, 10), d(2028, 11, 9), d(2029, 2, 2), d(2028, 12, 18), d(2029, 1, 22)]},
     [d(2028, 9, 29), d(2028, 10, 31), d(2028, 11, 30)]),
    (d(2027, 6, 26), 'quotidien', {'intervalle': 2, 'jusqu_au': d(2027, 6, 23), 'exclusions': [], 'ouvres': True, 'report': 'suivant'},
     []),
    (d(2027, 1, 31), 'mensuel', {'intervalle': 1, 'jour_semaine': 'ven', 'rang': -2, 'nombre': 7, 'ouvres': True, 'report': 'precedent', 'feries': [d(2027, 6, 27), d(2027, 2, 25), d(2027, 6, 12), d(2027, 5, 8), d(2027, 3, 29)]},
     [d(2027, 2, 19), d(2027, 3, 19), d(2027, 4, 23), d(2027, 5, 21), d(2027, 6, 18), d(2027, 7, 23), d(2027, 8, 20)]),
    (d(2027, 8, 8), 'mensuel', {'intervalle': 1, 'jour_semaine': 'jeu', 'rang': -5, 'nombre': 1, 'jusqu_au': d(2028, 4, 28)},
     [d(2027, 9, 2)]),
    (d(2027, 5, 4), 'annuel', {'intervalle': 1, 'jusqu_au': d(2027, 12, 18)},
     [d(2027, 5, 4)]),
    (d(2026, 5, 14), 'quotidien', {'intervalle': 1, 'nombre': 1, 'jusqu_au': d(2026, 5, 23)},
     [d(2026, 5, 14)]),
    (d(2028, 2, 9), 'mensuel', {'intervalle': 1, 'nombre': 8, 'ouvres': True, 'report': 'precedent'},
     [d(2028, 2, 9), d(2028, 3, 9), d(2028, 4, 7), d(2028, 5, 9), d(2028, 6, 9), d(2028, 7, 7), d(2028, 8, 9), d(2028, 9, 8)]),
    (d(2029, 3, 23), 'annuel', {'intervalle': 1, 'jusqu_au': d(2032, 12, 7), 'ouvres': True, 'report': 'suivant_modifie'},
     [d(2029, 3, 23), d(2030, 3, 25), d(2031, 3, 24), d(2032, 3, 23)]),
    (d(2028, 1, 16), 'mensuel', {'intervalle': 1, 'jour_semaine': 'mar', 'rang': 1, 'jusqu_au': d(2028, 8, 24)},
     [d(2028, 2, 1), d(2028, 3, 7), d(2028, 4, 4), d(2028, 5, 2), d(2028, 6, 6), d(2028, 7, 4), d(2028, 8, 1)]),
    (d(2028, 3, 28), 'mensuel', {'intervalle': 2, 'jour_du_mois': 10, 'nombre': 4, 'exclusions': [d(2028, 9, 10)]},
     [d(2028, 5, 10), d(2028, 7, 10), d(2028, 11, 10)]),
    (d(2029, 10, 16), 'mensuel', {'intervalle': 1, 'jour_du_mois': 1, 'nombre': 3, 'exclusions': [d(2029, 11, 1)]},
     [d(2029, 12, 1), d(2030, 1, 1)]),
    (d(2029, 10, 22), 'mensuel', {'intervalle': 1, 'jour_semaine': 'sam', 'rang': 2, 'nombre': 3, 'jusqu_au': d(2030, 8, 28), 'ouvres': True, 'report': 'suivant'},
     [d(2029, 11, 12), d(2029, 12, 10), d(2030, 1, 14)]),
    (d(2028, 3, 14), 'mensuel', {'intervalle': 1, 'nombre': 5},
     [d(2028, 3, 14), d(2028, 4, 14), d(2028, 5, 14), d(2028, 6, 14), d(2028, 7, 14)]),
    (d(2029, 11, 5), 'mensuel', {'intervalle': 1, 'nombre': 4, 'exclusions': [d(2030, 1, 5)]},
     [d(2029, 11, 5), d(2029, 12, 5), d(2030, 2, 5)]),
    (d(2029, 2, 20), 'mensuel', {'intervalle': 2, 'jour_semaine': 'lun', 'rang': 3, 'nombre': 2, 'exclusions': [d(2029, 6, 18), d(2029, 4, 16)], 'ouvres': True, 'report': 'suivant', 'feries': [d(2029, 6, 16), d(2029, 6, 3), d(2029, 5, 27)]},
     []),
    (d(2026, 6, 15), 'hebdo', {'intervalle': 3, 'nombre': 7, 'jusqu_au': d(2026, 6, 24), 'exclusions': [d(2026, 6, 15)]},
     []),
    (d(2026, 12, 20), 'quotidien', {'intervalle': 2, 'nombre': 9, 'jusqu_au': d(2027, 1, 11), 'exclusions': [d(2026, 12, 24), d(2026, 12, 30)]},
     [d(2026, 12, 20), d(2026, 12, 22), d(2026, 12, 26), d(2026, 12, 28), d(2027, 1, 1), d(2027, 1, 3), d(2027, 1, 5)]),
    (d(2026, 10, 24), 'mensuel', {'intervalle': 1, 'jour_du_mois': 15, 'jusqu_au': d(2027, 1, 17), 'ouvres': True, 'report': 'precedent', 'feries': [d(2026, 11, 23)]},
     [d(2026, 11, 13), d(2026, 12, 15), d(2027, 1, 15)]),
    (d(2029, 3, 2), 'hebdo', {'intervalle': 1, 'jours': ['lun', 'dim'], 'jusqu_au': d(2029, 3, 7), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2029, 7, 5), d(2029, 5, 1), d(2029, 3, 18), d(2029, 9, 3), d(2029, 4, 16), d(2029, 3, 12)]},
     [d(2029, 3, 5)]),
    (d(2028, 1, 6), 'quotidien', {'intervalle': 2, 'jusqu_au': d(2028, 1, 14)},
     [d(2028, 1, 6), d(2028, 1, 8), d(2028, 1, 10), d(2028, 1, 12), d(2028, 1, 14)]),
    (d(2029, 11, 8), 'mensuel', {'intervalle': 1, 'jour_semaine': 'jeu', 'rang': -2, 'nombre': 6, 'jusqu_au': d(2029, 12, 29)},
     [d(2029, 11, 22), d(2029, 12, 20)]),
    (d(2026, 6, 2), 'quotidien', {'intervalle': 3, 'nombre': 4, 'ouvres': True, 'report': 'suivant', 'feries': [d(2026, 9, 12), d(2026, 9, 16), d(2026, 11, 11), d(2026, 9, 24)]},
     [d(2026, 6, 2), d(2026, 6, 5), d(2026, 6, 8), d(2026, 6, 11)]),
    (d(2029, 1, 18), 'annuel', {'intervalle': 3, 'nombre': 8, 'ouvres': True, 'report': 'suivant', 'feries': [d(2029, 3, 4)]},
     [d(2029, 1, 18), d(2032, 1, 19), d(2035, 1, 18), d(2038, 1, 18), d(2041, 1, 18), d(2044, 1, 18), d(2047, 1, 18), d(2050, 1, 18)]),
    (d(2028, 1, 8), 'mensuel', {'intervalle': 3, 'jour_du_mois': 2, 'nombre': 3, 'jusqu_au': d(2029, 1, 4), 'ouvres': True, 'report': 'suivant'},
     [d(2028, 4, 3), d(2028, 7, 3), d(2028, 10, 2)]),
    (d(2029, 5, 4), 'annuel', {'intervalle': 1, 'nombre': 8},
     [d(2029, 5, 4), d(2030, 5, 4), d(2031, 5, 4), d(2032, 5, 4), d(2033, 5, 4), d(2034, 5, 4), d(2035, 5, 4), d(2036, 5, 4)]),
    (d(2028, 4, 29), 'mensuel', {'intervalle': 2, 'jour_semaine': 'dim', 'rang': 2, 'nombre': 7, 'jusqu_au': d(2029, 5, 9), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2028, 10, 26), d(2028, 10, 25)]},
     [d(2028, 6, 12), d(2028, 8, 14), d(2028, 10, 9), d(2028, 12, 11), d(2029, 2, 12), d(2029, 4, 9)]),
    (d(2029, 2, 5), 'annuel', {'intervalle': 3, 'jusqu_au': d(2033, 3, 9), 'exclusions': [d(2029, 2, 5)], 'ouvres': True, 'report': 'precedent', 'feries': [d(2029, 6, 15), d(2029, 8, 19)]},
     [d(2032, 2, 5)]),
    (d(2029, 4, 28), 'hebdo', {'intervalle': 1, 'jours': ['sam'], 'nombre': 9, 'jusqu_au': d(2029, 5, 24), 'ouvres': True, 'report': 'suivant'},
     [d(2029, 4, 30), d(2029, 5, 7), d(2029, 5, 14), d(2029, 5, 21)]),
    (d(2026, 4, 10), 'annuel', {'intervalle': 2, 'jusqu_au': d(2030, 10, 19), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2026, 9, 28), d(2026, 9, 7)]},
     [d(2026, 4, 10), d(2028, 4, 10), d(2030, 4, 10)]),
    (d(2028, 9, 18), 'annuel', {'intervalle': 3, 'jusqu_au': d(2030, 12, 11)},
     [d(2028, 9, 18)]),
    (d(2028, 3, 25), 'annuel', {'intervalle': 1, 'nombre': 5, 'exclusions': [d(2032, 3, 25), d(2028, 3, 25)]},
     [d(2029, 3, 25), d(2030, 3, 25), d(2031, 3, 25)]),
    (d(2027, 4, 22), 'hebdo', {'intervalle': 3, 'jours': ['jeu', 'ven', 'mar'], 'nombre': 5, 'jusqu_au': d(2027, 7, 19)},
     [d(2027, 4, 22), d(2027, 4, 23), d(2027, 5, 11), d(2027, 5, 13), d(2027, 5, 14)]),
    (d(2029, 11, 21), 'quotidien', {'intervalle': 1, 'nombre': 4, 'ouvres': True, 'report': 'precedent', 'feries': [d(2029, 12, 10)]},
     [d(2029, 11, 21), d(2029, 11, 22), d(2029, 11, 23)]),
    (d(2026, 9, 30), 'quotidien', {'intervalle': 2, 'nombre': 9, 'exclusions': [d(2026, 10, 10), d(2026, 10, 4)], 'ouvres': True, 'report': 'suivant'},
     [d(2026, 9, 30), d(2026, 10, 2), d(2026, 10, 6), d(2026, 10, 8), d(2026, 10, 12), d(2026, 10, 14), d(2026, 10, 16)]),
    (d(2029, 5, 16), 'mensuel', {'intervalle': 3, 'jour_du_mois': 15, 'nombre': 4, 'jusqu_au': d(2030, 6, 9), 'exclusions': [d(2029, 11, 15), d(2029, 8, 15)], 'ouvres': True, 'report': 'precedent', 'feries': [d(2029, 7, 23), d(2029, 6, 5), d(2029, 9, 28), d(2029, 6, 12), d(2029, 7, 23), d(2029, 10, 31)]},
     [d(2030, 2, 15), d(2030, 5, 15)]),
    (d(2026, 8, 24), 'annuel', {'intervalle': 2, 'nombre': 2, 'exclusions': [d(2028, 8, 24)]},
     [d(2026, 8, 24)]),
    (d(2028, 6, 6), 'mensuel', {'intervalle': 1, 'jour_du_mois': 31, 'jusqu_au': d(2028, 9, 19), 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2028, 10, 10), d(2028, 7, 17), d(2028, 10, 31), d(2028, 7, 31), d(2028, 7, 23)]},
     [d(2028, 6, 30), d(2028, 7, 28), d(2028, 8, 31)]),
    (d(2029, 5, 11), 'mensuel', {'intervalle': 2, 'jour_du_mois': 31, 'jusqu_au': d(2030, 3, 25), 'exclusions': [d(2029, 7, 31)], 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2029, 7, 2), d(2029, 9, 27)]},
     [d(2029, 5, 31), d(2029, 9, 28), d(2029, 11, 30), d(2030, 1, 31)]),
    (d(2027, 1, 26), 'hebdo', {'intervalle': 3, 'jours': ['dim', 'sam', 'mar', 'lun'], 'nombre': 1},
     [d(2027, 1, 26)]),
    (d(2028, 2, 5), 'mensuel', {'intervalle': 1, 'jour_semaine': 'lun', 'rang': 2, 'jusqu_au': d(2028, 12, 18)},
     [d(2028, 2, 14), d(2028, 3, 13), d(2028, 4, 10), d(2028, 5, 8), d(2028, 6, 12), d(2028, 7, 10), d(2028, 8, 14), d(2028, 9, 11), d(2028, 10, 9), d(2028, 11, 13), d(2028, 12, 11)]),
    (d(2027, 8, 29), 'mensuel', {'intervalle': 1, 'nombre': 5, 'jusqu_au': d(2028, 7, 18), 'ouvres': True, 'report': 'precedent', 'feries': [d(2027, 10, 24), d(2027, 10, 7), d(2027, 11, 25)]},
     [d(2027, 8, 27), d(2027, 9, 29), d(2027, 10, 29), d(2027, 11, 29), d(2027, 12, 29)]),
    (d(2029, 2, 16), 'mensuel', {'intervalle': 3, 'jour_semaine': 'jeu', 'rang': -1, 'jusqu_au': d(2029, 12, 13)},
     [d(2029, 2, 22), d(2029, 5, 31), d(2029, 8, 30), d(2029, 11, 29)]),
    (d(2028, 5, 12), 'hebdo', {'intervalle': 1, 'nombre': 9, 'ouvres': True, 'report': 'suivant_modifie', 'feries': [d(2028, 8, 3), d(2028, 11, 3), d(2028, 9, 22)]},
     [d(2028, 5, 12), d(2028, 5, 19), d(2028, 5, 26), d(2028, 6, 2), d(2028, 6, 9), d(2028, 6, 16), d(2028, 6, 23), d(2028, 6, 30), d(2028, 7, 7)]),
]



class TestAleatoires(unittest.TestCase):
    """150 cas tirés au hasard (graine fixe), toutes options mêlées."""

    def test_cas_aleatoires(self):
        for i, (debut, frequence, options, attendu) in enumerate(CAS_ALEATOIRES):
            with self.subTest(cas=i, debut=debut, frequence=frequence, **{k: str(v) for k, v in options.items()}):
                self.assertEqual(occurrences(debut, frequence, **options), attendu)


if __name__ == "__main__":
    unittest.main()
