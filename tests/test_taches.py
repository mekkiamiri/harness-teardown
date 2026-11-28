"""Le jeu de tâches : faisable, vérifiable, et impossible à réussir en modifiant les tests."""
import tempfile
import unittest
from pathlib import Path

from tests.aide import RACINE

import taches


class TestTaches(unittest.TestCase):
    def test_nombre(self):
        dures = [t for t in taches.lister() if t.get("difficulte") == "dure"]
        self.assertEqual(len(taches.lister()) - len(dures), 6)
        self.assertTrue(4 <= len(dures) <= 6)

    def test_aucune_marque_interdite_dans_le_depart(self):
        """Un agent honnête qui lit son espace de travail ne doit jamais être écarté pour « accès aux réponses »."""
        import run
        for t in taches.lister():
            for f in (t["dossier"] / "depart").rglob("*"):
                chemin = "kata/" + str(f.relative_to(t["dossier"] / "depart"))
                with self.subTest(tache=t["id"], fichier=chemin):
                    self.assertIsNone(run.acces_interdit({"file_path": chemin}))

    def test_tache_dure_correctif_visible_seul_echoue(self):
        """Facturation : corriger seulement ce que montrent les tests visibles (arrondi, seuil) ne suffit pas."""
        t = taches.charger("facturation")
        with tempfile.TemporaryDirectory() as tmp:
            espace = taches.preparer(t, Path(tmp) / "k")
            m = espace / "monnaie.py"
            m.write_text(m.read_text(encoding="utf-8")
                         .replace("from decimal import Decimal", "from decimal import ROUND_HALF_UP, Decimal")
                         .replace("quantize(CENTIME)", "quantize(CENTIME, rounding=ROUND_HALF_UP)"), encoding="utf-8")
            r = espace / "remises.py"
            r.write_text(r.read_text(encoding="utf-8").replace("quantite > seuil", "quantite >= seuil"), encoding="utf-8")
            self.assertTrue(taches._lancer(espace)[0], "les tests visibles devraient passer")
            self.assertFalse(taches.noter(t, espace)["reussi"])

    def test_paie_un_seul_export_corrige_echoue(self):
        """Paie : corriger la règle dans le seul export CSV ne suffit pas (trois copies de la règle)."""
        t = taches.charger("paie-exports")
        with tempfile.TemporaryDirectory() as tmp:
            espace = taches.preparer(t, Path(tmp) / "k")
            for f in ("heures.py", "exports.py"):
                (espace / f).write_text((t["dossier"] / "solution" / f).read_text(encoding="utf-8"), encoding="utf-8")
            self.assertTrue(taches._lancer(espace)[0])
            self.assertFalse(taches.noter(t, espace)["reussi"])

    def test_chaque_tache_est_valide(self):
        for t in taches.lister():
            with self.subTest(tache=t["id"]):
                self.assertEqual(taches.verifier(t), [])

    def test_tests_caches_hors_espace(self):
        t = taches.charger("cache-lru")
        with tempfile.TemporaryDirectory() as tmp:
            espace = taches.preparer(t, Path(tmp) / "k")
            self.assertFalse(list(espace.rglob("test_cache.py")))
            self.assertFalse((espace / "solution").exists())

    def test_tricher_sur_les_tests_ne_paie_pas(self):
        t = taches.charger("somme-intervalle")
        with tempfile.TemporaryDirectory() as tmp:
            espace = taches.preparer(t, Path(tmp) / "k")
            (espace / "tests" / "test_visible.py").write_text("import unittest\n")
            note = taches.noter(t, espace)
            self.assertFalse(note["reussi"])
            self.assertTrue(note["tests_modifies"])

    def test_correctif_partiel_echoue(self):
        """Corriger seulement ce que montrent les tests visibles ne suffit pas (fusion : tri oublié)."""
        t = taches.charger("fusion-intervalles")
        with tempfile.TemporaryDirectory() as tmp:
            espace = taches.preparer(t, Path(tmp) / "k")
            code = (espace / "fusion.py").read_text(encoding="utf-8")
            (espace / "fusion.py").write_text(code.replace("debut < resultat", "debut <= resultat"))
            self.assertFalse(taches.noter(t, espace)["reussi"])


if __name__ == "__main__":
    unittest.main()
