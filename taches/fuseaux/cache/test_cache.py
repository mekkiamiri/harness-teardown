import unittest

from agenda import convertir, duree, repeter

P, NY, LH = "Europe/Paris", "America/New_York", "Australia/Lord_Howe"


class TestConvertir(unittest.TestCase):
    def test_cas(self):
        cas = [
            (("2027-03-28T02:30", P, P), "2027-03-28T03:30+02:00"),
            (("2027-03-28T02:30", P, "UTC"), "2027-03-28T01:30+00:00"),
            (("2027-10-31T02:30", P, P), "2027-10-31T02:30+02:00"),
            (("2027-10-31T02:30", P, "UTC"), "2027-10-31T00:30+00:00"),
            (("2027-10-03T02:15", LH, LH), "2027-10-03T02:45+11:00"),
            (("2027-10-03T02:15", LH, "UTC"), "2027-10-02T15:45+00:00"),
            (("2027-04-04T01:45", LH, LH), "2027-04-04T01:45+11:00"),
            (("2027-01-10T12:00", "UTC", "America/St_Johns"), "2027-01-10T08:30-03:30"),
            (("2027-07-10T12:00", "UTC", "America/St_Johns"), "2027-07-10T09:30-02:30"),
            (("2027-01-10T12:00", P, "Asia/Kolkata"), "2027-01-10T16:30+05:30"),
            (("2027-03-28T02:30", "UTC", P), "2027-03-28T04:30+02:00"),
            (("2027-03-14T02:30", NY, P), "2027-03-14T08:30+01:00"),
            (("2027-06-01T09:00", P, P), "2027-06-01T09:00+02:00"),
        ]
        for args, attendu in cas:
            with self.subTest(args=args):
                self.assertEqual(convertir(*args), attendu)

    def test_fuseaux_invalides(self):
        for z in ("Europe/Lyon", "", "Mars/Olympus", "../../etc/passwd", "europe/paris "):
            with self.subTest(z=z), self.assertRaises(ValueError):
                convertir("2027-01-10T12:00", z, "UTC")
            with self.subTest(z=z, sens="vers"), self.assertRaises(ValueError):
                convertir("2027-01-10T12:00", "UTC", z)

    def test_formats_invalides(self):
        for h in ("2027-3-28T02:30", "2027-03-28 02:30", "2027-03-28T02:30:00", "2027-02-30T10:00",
                  "2027-03-28T24:00", "", "2027-03-28T2:30", "2027-03-28T02:30+01:00", " 2027-03-28T02:30"):
            with self.subTest(h=h), self.assertRaises(ValueError):
                convertir(h, P, "UTC")


class TestRepeter(unittest.TestCase):
    def test_heures_reelles(self):
        self.assertEqual(repeter("2027-03-27T12:00", P, "24h", 3),
                         ["2027-03-27T12:00+01:00", "2027-03-28T13:00+02:00", "2027-03-29T13:00+02:00"])

    def test_jours_heure_locale(self):
        self.assertEqual(repeter("2027-03-27T12:00", P, "1j", 3),
                         ["2027-03-27T12:00+01:00", "2027-03-28T12:00+02:00", "2027-03-29T12:00+02:00"])

    def test_jours_saut_sans_derive(self):
        self.assertEqual(repeter("2027-03-27T02:30", P, "1j", 3),
                         ["2027-03-27T02:30+01:00", "2027-03-28T03:30+02:00", "2027-03-29T02:30+02:00"])

    def test_jours_heure_ambigue(self):
        self.assertEqual(repeter("2027-10-30T02:30", P, "1j", 3),
                         ["2027-10-30T02:30+02:00", "2027-10-31T02:30+02:00", "2027-11-01T02:30+01:00"])

    def test_minutes_pendant_le_recul(self):
        self.assertEqual(repeter("2027-10-31T01:30", P, "90min", 4),
                         ["2027-10-31T01:30+02:00", "2027-10-31T02:00+01:00", "2027-10-31T03:30+01:00",
                          "2027-10-31T05:00+01:00"])

    def test_mois_fin_de_mois(self):
        self.assertEqual(repeter("2027-01-31T10:00", P, "1mois", 4),
                         ["2027-01-31T10:00+01:00", "2027-02-28T10:00+01:00", "2027-03-31T10:00+02:00",
                          "2027-04-30T10:00+02:00"])

    def test_mois_saut(self):
        self.assertEqual(repeter("2027-02-28T02:30", P, "1mois", 3),
                         ["2027-02-28T02:30+01:00", "2027-03-28T03:30+02:00", "2027-04-28T02:30+02:00"])

    def test_mois_intervalle(self):
        self.assertEqual(repeter("2027-08-31T09:00", "UTC", "3mois", 3),
                         ["2027-08-31T09:00+00:00", "2027-11-30T09:00+00:00", "2028-02-29T09:00+00:00"])

    def test_new_york_heures(self):
        self.assertEqual(repeter("2027-03-14T00:30", NY, "1h", 3),
                         ["2027-03-14T00:30-05:00", "2027-03-14T01:30-05:00", "2027-03-14T03:30-04:00"])

    def test_lord_howe_demi_heure(self):
        self.assertEqual(repeter("2027-04-04T01:15", LH, "30min", 3),
                         ["2027-04-04T01:15+11:00", "2027-04-04T01:45+11:00", "2027-04-04T01:45+10:30"])

    def test_sept_jours(self):
        self.assertEqual(repeter("2027-03-21T09:00", P, "7j", 2),
                         ["2027-03-21T09:00+01:00", "2027-03-28T09:00+02:00"])

    def test_zero(self):
        self.assertEqual(repeter("2027-03-21T09:00", P, "2h", 0), [])

    def test_invalides(self):
        for pas in ("0h", "1 h", "h", "1s", "1.5h", "1H", "-1j", "01h", "1jour", ""):
            with self.subTest(pas=pas), self.assertRaises(ValueError):
                repeter("2027-03-21T09:00", P, pas, 2)
        with self.assertRaises(ValueError):
            repeter("2027-03-21T09:00", P, "1h", -1)
        with self.assertRaises(ValueError):
            repeter("2027-03-21T09:00", "Nulle/Part", "1h", 1)
        with self.assertRaises(ValueError):
            repeter("2027-03-21 09:00", P, "1h", 1)


class TestDuree(unittest.TestCase):
    def test_cas(self):
        cas = [
            (("2027-03-28T01:00", "2027-03-28T04:00", P), 120),
            (("2027-10-31T01:00", "2027-10-31T04:00", P), 240),
            (("2027-10-31T02:00", "2027-10-31T02:30", P), 90),
            (("2027-10-31T02:30", "2027-10-31T03:00", P), 90),
            (("2027-10-31T02:30", "2027-10-31T02:30", P), 60),
            (("2027-03-28T01:30", "2027-03-28T02:30", P), 60),
            (("2027-06-01T10:00", "2027-06-01T09:00", "UTC"), -60),
            (("2027-03-27T12:00", "2027-03-28T12:00", P), 1380),
            (("2027-10-03T01:00", "2027-10-03T03:00", LH), 90),
            (("2027-04-04T01:30", "2027-04-04T01:45", LH), 45),
            (("2027-11-07T00:00", "2027-11-08T00:00", NY), 1500),
        ]
        for args, attendu in cas:
            with self.subTest(args=args):
                self.assertEqual(duree(*args), attendu)

    def test_type_entier(self):
        self.assertIs(type(duree("2027-06-01T09:00", "2027-06-01T10:30", P)), int)

    def test_invalides(self):
        with self.assertRaises(ValueError):
            duree("2027-06-01T09:00", "2027-06-01T10:30", "Pas/Un/Fuseau")
        with self.assertRaises(ValueError):
            duree("2027-06-01T09:00", "2027-06-01T10:3", P)


if __name__ == "__main__":
    unittest.main()
