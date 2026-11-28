import unittest

from config import CleAbsente, ErreurConfig, lire


def un(valeur, cle="k"):
    """Lit une section [s] avec une seule clé et renvoie la valeur brute interpolée."""
    return lire(f"[s]\n{cle} = {valeur}\n").get("s", cle)


class TestLignes(unittest.TestCase):
    def test_commentaires_et_vides(self):
        cfg = lire("\n   \n# a\n  ; b\n[s]\n\t# c\nk = v\n")
        self.assertEqual(cfg.cles("s"), ["k"])

    def test_continuation_espaces(self):
        cfg = lire("[s]\nk = a\\\nb\n")
        self.assertEqual(cfg.get("s", "k"), "a b")

    def test_continuation_espaces_de_fin_apres_barre(self):
        cfg = lire("[s]\nk = a   \\   \n     b\n")
        self.assertEqual(cfg.get("s", "k"), "a b")

    def test_continuation_ligne_suivante_avec_diese(self):
        cfg = lire("[s]\nk = a \\\n# pas un commentaire\n")
        self.assertEqual(cfg.get("s", "k"), "a")

    def test_continuation_suivie_de_texte_diese_colle(self):
        cfg = lire("[s]\nk = a \\\nb#c\n")
        self.assertEqual(cfg.get("s", "k"), "a b#c")

    def test_commentaire_finissant_par_barre_ne_continue_pas(self):
        cfg = lire("[s]\n# commentaire \\\nk = v\n")
        self.assertEqual(cfg.get("s", "k"), "v")

    def test_barre_finale_en_fin_de_texte(self):
        cfg = lire("[s]\nk = v \\")
        self.assertEqual(cfg.get("s", "k"), "v")

    def test_continuation_sur_la_cle(self):
        cfg = lire("[s]\nk \\\n = v\n")
        self.assertEqual(cfg.get("s", "k"), "v")

    def test_numero_de_ligne_premiere_ligne_physique(self):
        with self.assertRaises(ErreurConfig) as ctx:
            lire("[s]\nk = a \\\n b\nk = c\n")
        self.assertIn("ligne 4", str(ctx.exception))

    def test_numero_de_ligne_a_partir_de_un(self):
        with self.assertRaises(ErreurConfig) as ctx:
            lire("[s]\n\nligne sans separateur\n")
        self.assertIn("ligne 3", str(ctx.exception))

    def test_numero_ligne_logique_continuee(self):
        with self.assertRaises(ErreurConfig) as ctx:
            lire("[s]\nmauvaise \\\nligne\n")
        self.assertIn("ligne 2", str(ctx.exception))


class TestSections(unittest.TestCase):
    def test_nom_minuscules_et_espaces(self):
        cfg = lire("[  Base ]\nk = v\n")
        self.assertEqual(cfg.sections(), ["base"])
        self.assertEqual(cfg.get("BASE", "K"), "v")

    def test_section_vide_et_ordre(self):
        cfg = lire("[b]\n[a]\nk = 1\n[b]\nj = 2\n")
        self.assertEqual(cfg.sections(), ["b", "a"])
        self.assertEqual(cfg.cles("b"), ["j"])

    def test_commentaire_apres_entete(self):
        cfg = lire("[a] # principale\nk = v\n[b]; autre\nj = w\n")
        self.assertEqual(cfg.sections(), ["a", "b"])

    def test_texte_apres_entete(self):
        with self.assertRaises(ErreurConfig):
            lire("[a] b\nk = v\n")

    def test_nom_vide(self):
        with self.assertRaises(ErreurConfig):
            lire("[  ]\nk = v\n")

    def test_nom_invalide(self):
        with self.assertRaises(ErreurConfig):
            lire("[a.b]\nk = v\n")

    def test_entete_non_ferme(self):
        with self.assertRaises(ErreurConfig):
            lire("[a\nk = v\n")

    def test_cles_section_inconnue(self):
        cfg = lire("[a]\n")
        with self.assertRaises(CleAbsente):
            cfg.cles("b")

    def test_cles_insensible_casse(self):
        cfg = lire("[a]\nK1 = v\nk2 = w\n")
        self.assertEqual(cfg.cles("A"), ["k1", "k2"])


class TestClesValeurs(unittest.TestCase):
    def test_deux_points(self):
        cfg = lire("[s]\nurl: http://h:80/x\n")
        self.assertEqual(cfg.get("s", "url"), "http://h:80/x")

    def test_premier_separateur(self):
        cfg = lire("[s]\na = b:c\nd: e=f\n")
        self.assertEqual(cfg.get("s", "a"), "b:c")
        self.assertEqual(cfg.get("s", "d"), "e=f")

    def test_cle_minuscules(self):
        cfg = lire("[s]\n  Ma-Cle_2  =  v  \n")
        self.assertEqual(cfg.cles("s"), ["ma-cle_2"])
        self.assertEqual(cfg.get("s", "MA-CLE_2"), "v")

    def test_cle_invalide(self):
        for ligne in ("ma cle = v", "a.b = v", " = v", "é = v"):
            with self.subTest(ligne=ligne), self.assertRaises(ErreurConfig):
                lire(f"[s]\n{ligne}\n")

    def test_valeur_vide(self):
        cfg = lire("[s]\nk =\nj = # rien\n")
        self.assertEqual(cfg.get("s", "k"), "")
        self.assertEqual(cfg.get("s", "j"), "")

    def test_doublon(self):
        with self.assertRaises(ErreurConfig):
            lire("[s]\nk = 1\nk = 2\n")

    def test_doublon_casse(self):
        with self.assertRaises(ErreurConfig):
            lire("[s]\nk = 1\nK = 2\n")

    def test_doublon_section_rouverte(self):
        with self.assertRaises(ErreurConfig) as ctx:
            lire("[s]\nk = 1\n[t]\n[s]\nk = 2\n")
        self.assertIn("ligne 5", str(ctx.exception))

    def test_meme_cle_deux_sections(self):
        cfg = lire("[s]\nk = 1\n[t]\nk = 2\n")
        self.assertEqual(cfg.get("t", "k"), "2")


class TestCommentairesEnFin(unittest.TestCase):
    def test_diese_colle_garde(self):
        self.assertEqual(un("http://hote/page#ancre"), "http://hote/page#ancre")

    def test_point_virgule_colle_garde(self):
        self.assertEqual(un("a;b"), "a;b")

    def test_diese_apres_espace(self):
        self.assertEqual(un("valeur # commentaire"), "valeur")

    def test_point_virgule_apres_tabulation(self):
        self.assertEqual(un("valeur\t; commentaire"), "valeur")

    def test_diese_premier_caractere(self):
        cfg = lire("[s]\nk =#x\n")
        self.assertEqual(cfg.get("s", "k"), "")

    def test_mix(self):
        self.assertEqual(un("a#b c ;d"), "a#b c")


class TestGuillemets(unittest.TestCase):
    def test_espaces_gardes(self):
        self.assertEqual(un('"  a b  "'), "  a b  ")

    def test_diese_dans_guillemets(self):
        self.assertEqual(un('"a # b ; c"'), "a # b ; c")

    def test_commentaire_apres_guillemets(self):
        self.assertEqual(un('"a b"   # c'), "a b")

    def test_echappements(self):
        self.assertEqual(un(r'"x\"y\\z\nw\tv"'), 'x"y\\z\nw\tv')

    def test_echappement_inconnu(self):
        with self.assertRaises(ErreurConfig):
            lire('[s]\nk = "a\\qb"\n')

    def test_non_ferme(self):
        with self.assertRaises(ErreurConfig):
            lire('[s]\nk = "abc\n')

    def test_texte_apres_guillemet(self):
        with self.assertRaises(ErreurConfig):
            lire('[s]\nk = "a" b\n')

    def test_guillemet_final_echappe_non_ferme(self):
        with self.assertRaises(ErreurConfig):
            lire('[s]\nk = "abc\\"\n')

    def test_guillemet_au_milieu_non_special(self):
        self.assertEqual(un('a "b" c'), 'a "b" c')

    def test_apostrophes(self):
        self.assertEqual(un("'a # b'"), "'a")

    def test_vide(self):
        self.assertEqual(un('""'), "")


class TestInterpolation(unittest.TestCase):
    def test_autre_section_casse(self):
        cfg = lire("[Base]\nRacine = /srv\n[app]\nchemin = ${BASE.racine}/app\n")
        self.assertEqual(cfg.get("app", "chemin"), "/srv/app")

    def test_recursive(self):
        cfg = lire("[s]\na = 1\nb = ${a}2\nc = ${b}3\n")
        self.assertEqual(cfg.get("s", "c"), "123")

    def test_recursive_autre_section_reste_dans_la_sienne(self):
        cfg = lire("[s]\nx = S\n[t]\nx = T\ny = ${x}\n[u]\nz = ${t.y}\n")
        self.assertEqual(cfg.get("u", "z"), "T")

    def test_dollar_double(self):
        self.assertEqual(un("prix: 5$$"), "prix: 5$")

    def test_dollar_double_non_relu(self):
        cfg = lire("[s]\nx = X\na = $${x}\nb = ${a}\n")
        self.assertEqual(cfg.get("s", "a"), "${x}")
        self.assertEqual(cfg.get("s", "b"), "${x}")

    def test_substitution_non_relue(self):
        cfg = lire('[s]\nx = X\na = "$${x}"\nb = [${a}]\n')
        self.assertEqual(cfg.get("s", "b"), "[${x}]")

    def test_dollar_seul(self):
        self.assertEqual(un("a $ b $c"), "a $ b $c")

    def test_dollar_final(self):
        self.assertEqual(un("cout 5$"), "cout 5$")

    def test_triple_dollar(self):
        cfg = lire("[s]\nx = X\na = $$${x}\n")
        self.assertEqual(cfg.get("s", "a"), "$X")

    def test_absente(self):
        cfg = lire("[s]\na = ${nope}\n")
        with self.assertRaises(ErreurConfig):
            cfg.get("s", "a")

    def test_absente_avec_defaut_leve_quand_meme(self):
        cfg = lire("[s]\na = ${nope}\n")
        with self.assertRaises(ErreurConfig):
            cfg.get("s", "a", defaut="d")

    def test_cycle(self):
        cfg = lire("[s]\na = ${b}\nb = ${c}\nc = ${a}\n")
        with self.assertRaises(ErreurConfig) as ctx:
            cfg.get("s", "a")
        self.assertIn("cycle", str(ctx.exception))

    def test_auto_reference(self):
        cfg = lire("[s]\na = x${a}\n")
        with self.assertRaises(ErreurConfig) as ctx:
            cfg.get("s", "a")
        self.assertIn("cycle", str(ctx.exception))

    def test_meme_ref_deux_fois_pas_un_cycle(self):
        cfg = lire("[s]\na = 1\nb = ${a}${a}\nc = ${b}-${a}\n")
        self.assertEqual(cfg.get("s", "c"), "11-1")

    def test_non_fermee(self):
        cfg = lire("[s]\na = ${b\nb = 1\n")
        with self.assertRaises(ErreurConfig):
            cfg.get("s", "a")

    def test_interpolation_dans_conversions(self):
        cfg = lire("[s]\nn = 4\nm = ${n}2\nliste = ${n}, x\n")
        self.assertEqual(cfg.get_int("s", "m"), 42)
        self.assertEqual(cfg.get_liste("s", "liste"), ["4", "x"])


class TestAcces(unittest.TestCase):
    def setUp(self):
        self.cfg = lire("[s]\nk = v\nref = ${k}\n")

    def test_absente_leve(self):
        with self.assertRaises(CleAbsente):
            self.cfg.get("s", "nope")
        with self.assertRaises(CleAbsente):
            self.cfg.get("nope", "k")

    def test_cle_absente_est_keyerror_et_erreurconfig(self):
        with self.assertRaises(KeyError):
            self.cfg.get("s", "nope")
        with self.assertRaises(ErreurConfig):
            self.cfg.get("s", "nope")

    def test_defaut_tel_quel(self):
        self.assertEqual(self.cfg.get("s", "nope", defaut="${k}"), "${k}")
        self.assertIsNone(self.cfg.get("s", "nope", defaut=None))
        self.assertEqual(self.cfg.get_int("s", "nope", defaut="12"), "12")
        self.assertIsNone(self.cfg.get_bool("s", "nope", defaut=None))
        self.assertEqual(self.cfg.get_liste("nope", "x", defaut="a,b"), "a,b")

    def test_defaut_ignore_si_present(self):
        self.assertEqual(self.cfg.get("s", "ref", defaut="d"), "v")

    def test_conversions_absentes_levent(self):
        for f in (self.cfg.get_int, self.cfg.get_bool, self.cfg.get_liste):
            with self.subTest(f=f.__name__), self.assertRaises(CleAbsente):
                f("s", "nope")


class TestConversions(unittest.TestCase):
    def conv(self, methode, valeur):
        return getattr(lire(f"[s]\nk = {valeur}\n"), methode)("s", "k")

    def test_entiers_valides(self):
        for texte, attendu in (("0", 0), ("-12", -12), ("+7", 7), ("1_000", 1000), ("1_2_3", 123), ("007", 7)):
            with self.subTest(texte=texte):
                self.assertEqual(self.conv("get_int", texte), attendu)

    def test_entiers_invalides(self):
        for texte in ("12.5", "0x10", "", "_1", "1_", "1__0", "un", "1e3", "--1", "+", "١٢", '" 12"'):
            with self.subTest(texte=texte), self.assertRaises(ErreurConfig):
                self.conv("get_int", texte)

    def test_booleens(self):
        for texte in ("oui", "VRAI", "True", "yes", "On", "1"):
            with self.subTest(texte=texte):
                self.assertIs(self.conv("get_bool", texte), True)
        for texte in ("non", "Faux", "FALSE", "no", "off", "0"):
            with self.subTest(texte=texte):
                self.assertIs(self.conv("get_bool", texte), False)

    def test_booleens_invalides(self):
        for texte in ("", "peut-être", "2", "y", "n"):
            with self.subTest(texte=texte), self.assertRaises(ErreurConfig):
                self.conv("get_bool", texte)

    def test_listes(self):
        self.assertEqual(self.conv("get_liste", "a, ,b,"), ["a", "b"])
        self.assertEqual(self.conv("get_liste", ""), [])
        self.assertEqual(self.conv("get_liste", " , ,"), [])
        self.assertEqual(self.conv("get_liste", '"x y , z"'), ["x y", "z"])



BASE = """\
[base]
hote = a.local
port = 80
url = http://${hote}:${port}/
liste = x, y

[prod : base]
hote = b.local

[preprod:prod]
port = 8080
autre = ${base.url}
"""


class TestHeritage(unittest.TestCase):
    def setUp(self):
        self.cfg = lire(BASE)

    def test_cle_heritee(self):
        self.assertEqual(self.cfg.get("prod", "port"), "80")
        self.assertEqual(self.cfg.get_int("preprod", "port"), 8080)
        self.assertEqual(self.cfg.get_liste("preprod", "liste"), ["x", "y"])

    def test_interpolation_dans_la_section_demandee(self):
        self.assertEqual(self.cfg.get("base", "url"), "http://a.local:80/")
        self.assertEqual(self.cfg.get("prod", "url"), "http://b.local:80/")
        self.assertEqual(self.cfg.get("preprod", "url"), "http://b.local:8080/")

    def test_reference_explicite_garde_sa_section(self):
        self.assertEqual(self.cfg.get("preprod", "autre"), "http://a.local:80/")

    def test_cles_avec_heritage(self):
        self.assertEqual(self.cfg.cles("preprod"), ["port", "autre", "hote", "url", "liste"])
        self.assertEqual(self.cfg.cles("prod"), ["hote", "port", "url", "liste"])

    def test_sections_inchangees(self):
        self.assertEqual(self.cfg.sections(), ["base", "prod", "preprod"])

    def test_defaut_si_absente_partout(self):
        self.assertEqual(self.cfg.get("preprod", "nope", defaut="d"), "d")
        self.assertEqual(self.cfg.get("preprod", "hote", defaut="d"), "b.local")

    def test_parente_declaree_apres(self):
        cfg = lire("[fille : mere]\n[mere]\nk = v\n")
        self.assertEqual(cfg.get("fille", "k"), "v")

    def test_casse_et_espaces(self):
        cfg = lire("[Mere]\nk = v\n[ Fille   :   MERE ]\n")
        self.assertEqual(cfg.get("fille", "K"), "v")

    def test_parente_inconnue(self):
        with self.assertRaises(ErreurConfig) as ctx:
            lire("[a]\nk = v\n[b : c]\n")
        self.assertIn("ligne 3", str(ctx.exception))

    def test_cycles(self):
        for texte in ("[a : a]\n", "[a : b]\n[b : a]\n", "[a : b]\n[b : c]\n[c : a]\n"):
            with self.subTest(texte=texte), self.assertRaises(ErreurConfig) as ctx:
                lire(texte)
            self.assertIn("cycle", str(ctx.exception))

    def test_reouverture(self):
        cfg = lire("[m]\nk = v\n[f : m]\na = 1\n[f]\nb = 2\n[f : m]\nc = 3\n")
        self.assertEqual(cfg.cles("f"), ["a", "b", "c", "k"])
        with self.assertRaises(ErreurConfig):
            lire("[m]\n[n]\n[f : m]\n[f : n]\n")

    def test_noms_invalides(self):
        for texte in ("[a : ]\n", "[ : a]\n[a]\n", "[a : b : c]\n", "[a : b.c]\n"):
            with self.subTest(texte=texte), self.assertRaises(ErreurConfig):
                lire(texte)

    def test_cycle_interpolation_a_travers_heritage(self):
        cfg = lire("[m]\na = ${b}\n[f : m]\nb = ${a}\n")
        with self.assertRaises(ErreurConfig) as ctx:
            cfg.get("f", "a")
        self.assertIn("cycle", str(ctx.exception))
        with self.assertRaises(ErreurConfig):
            cfg.get("m", "a")


class TestDureeTaille(unittest.TestCase):
    def conv(self, methode, valeur):
        return getattr(lire(f"[s]\nk = {valeur}\n"), methode)("s", "k")

    def test_durees(self):
        for texte, attendu in (("1h30min", 5400), ("2j4h", 187200), ("90s", 90), ("0s", 0), ("45", 45),
                               ("1j1h1min1s", 90061), ("3min", 180), ("007s", 7), ("2j30s", 172830)):
            with self.subTest(texte=texte):
                self.assertEqual(self.conv("get_duree", texte), attendu)

    def test_durees_invalides(self):
        for texte in ("", "1h 30min", "30min1h", "1h1h", "30m", "m", "-5s", "1.5h", "1H", "h", "1hmin",
                      "1h30", "s1", "١s"):
            with self.subTest(texte=texte), self.assertRaises(ErreurConfig):
                self.conv("get_duree", texte)

    def test_tailles(self):
        for texte, attendu in (("10", 10), ("10o", 10), ("1 ko", 1000), ("2Mo", 2_000_000), ("1 Go", 10 ** 9),
                               ("1,5 Kio", 1536), ("1.5 kio", 1536), ("0.001 ko", 1), ("3 MIO", 3 * 1024 ** 2),
                               ("1 gio", 1024 ** 3), ("1,25   Ko", 1250), ("0", 0)):
            with self.subTest(texte=texte):
                self.assertEqual(self.conv("get_taille", texte), attendu)

    def test_tailles_invalides(self):
        for texte in ("", "1,5 o", "1.5", "Ko", "1 Ka", "1 Kb", "-1 ko", "1.ko", ".5 ko", "1 000", "1e3",
                      "0.0001 ko", "1,5,0 ko"):
            with self.subTest(texte=texte), self.assertRaises(ErreurConfig):
                self.conv("get_taille", texte)

    def test_defaut_et_absence(self):
        cfg = lire("[s]\n")
        self.assertEqual(cfg.get_duree("s", "k", defaut="1h"), "1h")
        with self.assertRaises(CleAbsente):
            cfg.get_taille("s", "k")

    def test_interpolation_puis_conversion(self):
        cfg = lire("[s]\nn = 90\nd = ${n}min\nt = ${n},5 kio\n")
        self.assertEqual(cfg.get_duree("s", "d"), 5400)
        self.assertEqual(cfg.get_taille("s", "t"), 92672)


if __name__ == "__main__":
    unittest.main()
