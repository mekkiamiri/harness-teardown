import unittest
from decimal import Decimal as D

from catalogue import Produit
from facture import Facture

STYLO = Produit("ST-01", "Stylo", D("1.20"), "normal")
LIVRE = Produit("LV-01", "Livre", D("3.00"), "reduit")


class TestVisible(unittest.TestCase):
    def test_facture_simple(self):
        f = Facture()
        f.ajouter(STYLO, 2)
        self.assertEqual(f.totaux(), {
            "ht": D("7.30"), "port": D("4.90"), "tva": {"normal": D("1.46")}, "ttc": D("8.76")})

    def test_remise_volume_seuil_inclus(self):
        f = Facture()
        f.ajouter(STYLO, 10)
        self.assertEqual(f.lignes(), [("ST-01", 10, 5, D("11.40"))])

    def test_tva_reduite_arrondi_demi_superieur(self):
        f = Facture()
        f.ajouter(LIVRE, 1)
        # 3,00 x 5,5 % = 0,165 -> 0,17
        self.assertEqual(f.totaux()["tva"]["reduit"], D("0.17"))
