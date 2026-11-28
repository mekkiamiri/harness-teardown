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


if __name__ == "__main__":
    unittest.main()
