import unittest
from decimal import Decimal as D

from catalogue import Produit
from facture import Facture

STYLO = Produit("ST-01", "Stylo", D("1.20"), "normal")
LIVRE = Produit("LV-01", "Livre", D("3.00"), "reduit")


def p(ref, prix, taux="normal"):
    return Produit(ref, ref, D(prix), taux)


def facture(*ajouts, bons=()):
    f = Facture()
    for a in ajouts:
        f.ajouter(*a[:2], **({"remise": a[2]} if len(a) > 2 else {}))
    for b in bons:
        f.appliquer_bon(D(b))
    return f


class TestRegroupement(unittest.TestCase):
    def test_meme_produit_regroupe_et_remise_de_volume(self):
        f = facture((STYLO, 6), (STYLO, 6))
        self.assertEqual(f.lignes(), [("ST-01", 12, 5, D("13.68"))])

    def test_remise_saisie_differente_nouvelle_ligne(self):
        f = facture((STYLO, 6), (STYLO, 6, 15))
        self.assertEqual(f.lignes(), [("ST-01", 6, 0, D("7.20")), ("ST-01", 6, 15, D("6.12"))])

    def test_ordre_d_ajout_conserve(self):
        f = facture((STYLO, 1), (LIVRE, 1), (STYLO, 1))
        self.assertEqual([(r, q) for r, q, _, _ in f.lignes()], [("ST-01", 2), ("LV-01", 1)])


class TestRemises(unittest.TestCase):
    def test_volume_l_emporte_sur_saisie_plus_faible(self):
        self.assertEqual(facture((STYLO, 12, 3)).lignes(), [("ST-01", 12, 5, D("13.68"))])

    def test_saisie_l_emporte_si_plus_forte(self):
        self.assertEqual(facture((STYLO, 12, 8)).lignes(), [("ST-01", 12, 8, D("13.25"))])

    def test_palier_cinquante(self):
        self.assertEqual(facture((STYLO, 50)).lignes(), [("ST-01", 50, 10, D("54.00"))])
        self.assertEqual(facture((STYLO, 49)).lignes(), [("ST-01", 49, 5, D("55.86"))])

    def test_sous_le_seuil(self):
        self.assertEqual(facture((STYLO, 9)).lignes(), [("ST-01", 9, 0, D("10.80"))])

    def test_remise_decimale(self):
        self.assertEqual(facture((STYLO, 4, D("12.5"))).lignes(), [("ST-01", 4, D("12.5"), D("4.20"))])

    def test_remise_arrondi_demi_superieur(self):
        self.assertEqual(facture((p("X", "0.10"), 1, 15)).lignes(), [("X", 1, 15, D("0.09"))])

    def test_remise_totale(self):
        self.assertEqual(facture((STYLO, 3, 100)).totaux()["ht"], D("4.90"))


class TestTVA(unittest.TestCase):
    def test_super_reduit_sans_float(self):
        # 5,00 x 2,1 % = 0,105 -> 0,11
        self.assertEqual(facture((p("X", "5.00", "super-reduit"), 1)).totaux()["tva"]["super-reduit"], D("0.11"))

    def test_intermediaire_demi(self):
        self.assertEqual(facture((p("X", "0.25", "intermediaire"), 1)).totaux()["tva"]["intermediaire"], D("0.03"))

    def test_tva_sur_la_somme_par_taux(self):
        f = facture((p("A", "0.25", "intermediaire"), 1), (p("B", "0.25", "intermediaire"), 1))
        self.assertEqual(f.totaux(), {"ht": D("5.40"), "port": D("4.90"),
                                      "tva": {"intermediaire": D("0.05"), "normal": D("0.98")}, "ttc": D("6.43")})

    def test_tva_somme_par_taux_trois_lignes(self):
        f = facture(*[(p(r, "0.05", "intermediaire"), 1) for r in "ABC"])
        # 0,15 x 10 % = 0,015 -> 0,02 (et non 3 x 0,01)
        self.assertEqual(f.totaux()["tva"], {"intermediaire": D("0.02"), "normal": D("0.98")})

    def test_plusieurs_taux(self):
        f = facture((STYLO, 2), (LIVRE, 1))
        self.assertEqual(f.totaux(), {"ht": D("10.30"), "port": D("4.90"),
                                      "tva": {"normal": D("1.46"), "reduit": D("0.17")}, "ttc": D("11.93")})

    def test_taux_inconnu(self):
        with self.assertRaises(ValueError):
            Produit("Z", "Z", D("1.00"), "luxe")


class TestBons(unittest.TestCase):
    def test_reste_sur_la_derniere_ligne(self):
        f = facture(*[(p(r, "10.00"), 1) for r in ("X1", "X2", "X3")], bons=["10.00"])
        self.assertEqual([n for *_, n in f.lignes()], [D("6.67"), D("6.67"), D("6.66")])
        self.assertEqual(f.totaux(), {"ht": D("24.90"), "port": D("4.90"), "tva": {"normal": D("4.98")}, "ttc": D("29.88")})

    def test_part_arrondie_au_demi_superieur(self):
        f = facture((p("A", "0.50"), 1), (p("B", "0.50"), 1), bons=["0.05"])
        self.assertEqual([n for *_, n in f.lignes()], [D("0.47"), D("0.48")])

    def test_prorata(self):
        f = facture((p("A", "10.00"), 1), (p("B", "20.00"), 1), bons=["3.00"])
        self.assertEqual([n for *_, n in f.lignes()], [D("9.00"), D("18.00")])

    def test_bons_cumules(self):
        f = facture((p("A", "10.00"), 1), bons=["1.00", "2.00"])
        self.assertEqual(f.totaux()["ht"], D("11.90"))

    def test_bon_plafonne(self):
        f = facture((STYLO, 1), bons=["5.00"])
        self.assertEqual(f.lignes(), [("ST-01", 1, 0, D("0.00"))])
        self.assertEqual(f.totaux(), {"ht": D("4.90"), "port": D("4.90"), "tva": {"normal": D("0.98")}, "ttc": D("5.88")})

    def test_bon_plafonne_plusieurs_lignes(self):
        f = facture((p("A", "1.00"), 1), (p("B", "2.00", "reduit"), 1), bons=["4.00"])
        self.assertEqual([n for *_, n in f.lignes()], [D("0.00"), D("0.00")])
        self.assertEqual(f.totaux()["ttc"], D("5.88"))

    def test_produit_ajoute_apres_le_bon(self):
        f = Facture()
        f.ajouter(p("A", "10.00"), 1)
        f.appliquer_bon(D("3.00"))
        f.ajouter(p("B", "20.00"), 1)
        self.assertEqual([n for *_, n in f.lignes()], [D("9.00"), D("18.00")])

    def test_bon_negatif(self):
        with self.assertRaises(ValueError):
            Facture().appliquer_bon(D("-1.00"))

    def test_bon_sur_facture_vide(self):
        f = facture(bons=["5.00"])
        self.assertEqual(f.totaux(), {"ht": D("0.00"), "port": D("0.00"), "tva": {}, "ttc": D("0.00")})

    def test_scenario_complet(self):
        f = facture((STYLO, 6), (LIVRE, 2, 10), (STYLO, 6), bons=["1.00"])
        self.assertEqual(f.lignes(), [("ST-01", 12, 5, D("12.96")), ("LV-01", 2, 10, D("5.12"))])
        self.assertEqual(f.totaux(), {"ht": D("22.98"), "port": D("4.90"),
                                      "tva": {"normal": D("3.57"), "reduit": D("0.28")}, "ttc": D("26.83")})


class TestValidation(unittest.TestCase):
    def test_quantites_invalides(self):
        for q in (0, -1, 1.5, "2"):
            with self.subTest(q=q), self.assertRaises(ValueError):
                Facture().ajouter(STYLO, q)

    def test_remises_invalides(self):
        for r in (-1, 101, D("100.01")):
            with self.subTest(r=r), self.assertRaises(ValueError):
                Facture().ajouter(STYLO, 1, remise=r)

    def test_facture_vide(self):
        self.assertEqual(Facture().totaux(), {"ht": D("0.00"), "port": D("0.00"), "tva": {}, "ttc": D("0.00")})
        self.assertEqual(Facture().lignes(), [])



def pf(ref, prix, famille, taux="normal"):
    return Produit(ref, ref, D(prix), taux, famille=famille)


class TestFamilles(unittest.TestCase):
    def test_famille_cumulee(self):
        f = facture((pf("STF", "1.20", "papeterie"), 6), (pf("CAF", "2.00", "papeterie"), 4))
        self.assertEqual(f.lignes(), [("STF", 6, 5, D("6.84")), ("CAF", 4, 5, D("7.60"))])

    def test_famille_remises_saisies_differentes(self):
        stf = pf("STF", "1.20", "papeterie")
        f = facture((stf, 6), (stf, 6, 3))
        self.assertEqual(f.lignes(), [("STF", 6, 5, D("6.84")), ("STF", 6, 5, D("6.84"))])

    def test_famille_palier_cinquante(self):
        f = facture((pf("A", "1.00", "f"), 30), (pf("B", "1.00", "f"), 20, 7))
        self.assertEqual([t for _, _, t, _ in f.lignes()], [10, 10])

    def test_sans_famille_ne_compte_pas(self):
        f = facture((STYLO, 6), (pf("CAF", "2.00", "papeterie"), 6))
        self.assertEqual([t for _, _, t, _ in f.lignes()], [0, 0])

    def test_familles_distinctes(self):
        f = facture((pf("A", "1.00", "a"), 6), (pf("B", "1.00", "b"), 6))
        self.assertEqual([t for _, _, t, _ in f.lignes()], [0, 0])

    def test_sans_famille_par_ligne(self):
        f = facture((STYLO, 6), (STYLO, 6, 1))
        self.assertEqual([t for _, _, t, _ in f.lignes()], [0, 1])


class TestPort(unittest.TestCase):
    def test_franco_a_cinquante(self):
        self.assertEqual(facture((p("X", "50.00"), 1)).totaux(),
                         {"ht": D("50.00"), "port": D("0.00"), "tva": {"normal": D("10.00")}, "ttc": D("60.00")})

    def test_juste_sous_le_franco(self):
        self.assertEqual(facture((p("X", "49.99", "reduit"), 1)).totaux(),
                         {"ht": D("54.89"), "port": D("4.90"), "tva": {"reduit": D("2.75"), "normal": D("0.98")},
                          "ttc": D("58.62")})

    def test_franco_apres_bon(self):
        self.assertEqual(facture((p("X", "60.00"), 1), bons=["15.00"]).totaux(),
                         {"ht": D("49.90"), "port": D("4.90"), "tva": {"normal": D("9.98")}, "ttc": D("59.88")})

    def test_bon_ne_mange_pas_le_port(self):
        self.assertEqual(facture((p("X", "10.00"), 1), bons=["100.00"]).totaux()["ht"], D("4.90"))

    def test_franco_avec_remise_de_famille(self):
        f = facture((pf("A", "5.00", "f"), 5), (pf("B", "5.00", "f"), 5))
        # 10 unités de la famille : 5 %, 2 x 23,75 = 47,50 < 50 : port dû
        self.assertEqual(f.totaux()["port"], D("4.90"))

    def test_port_absent_de_lignes(self):
        self.assertEqual(len(facture((STYLO, 1)).lignes()), 1)


if __name__ == "__main__":
    unittest.main()
