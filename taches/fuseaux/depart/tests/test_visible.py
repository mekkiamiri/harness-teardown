import unittest

from agenda import convertir, duree, repeter


class TestVisible(unittest.TestCase):
    def test_conversion_hiver(self):
        self.assertEqual(convertir("2027-01-15T15:00", "Europe/Paris", "America/New_York"), "2027-01-15T09:00-05:00")

    def test_duree_simple(self):
        self.assertEqual(duree("2027-06-01T09:00", "2027-06-01T10:30", "Europe/Paris"), 90)

    def test_repeter_tous_les_jours(self):
        self.assertEqual(repeter("2027-06-01T09:00", "UTC", "1j", 2), ["2027-06-01T09:00+00:00", "2027-06-02T09:00+00:00"])
