"""Teste: materialul (sarcinile, textele vazute de model, planurile si seed-urile) (L10, L12, L13, L18, L27)."""
from __future__ import annotations

import re
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import construieste_date as CD  # noqa: E402
import plan  # noqa: E402
import prompturi as P  # noqa: E402
import sabloane as S  # noqa: E402

DIAC = re.compile(r"[ăâîșțşţĂÂÎȘȚŞŢ]")


class TestSarcini(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.princ = C.citeste_json(C.cale_sarcini("principal"))
        cls.pilot = C.citeste_json(C.cale_sarcini("pilot"))
        cls.toate = cls.princ["sarcini"] + cls.pilot["sarcini"]

    def test_fisierele_corespund_generatorului(self):
        self.assertEqual(self.princ, CD.construieste_set(S.SABLOANE, CD.INSTANTE_PRINCIPAL, "principal"))
        self.assertEqual(self.pilot, CD.construieste_set(S.SABLOANE_PILOT, CD.INSTANTE_PILOT, "pilot"))

    def test_pilotul_are_sabloane_separate(self):                                         # L13
        self.assertFalse(set(S.SABLOANE) & set(S.SABLOANE_PILOT))
        self.assertFalse({s["sablon"] for s in self.princ["sarcini"]} & {s["sablon"] for s in self.pilot["sarcini"]})

    def test_volum(self):
        self.assertEqual(len(self.princ["sarcini"]), len(S.SABLOANE) * CD.INSTANTE_PRINCIPAL)
        self.assertEqual(Counter(s["tip"] for s in self.princ["sarcini"]),
                         {t: len(S.SABLOANE) * CD.INSTANTE_PRINCIPAL // 3 for t in ("calcul", "extragere", "intelegere")})

    def test_id_uri_si_texte_unice(self):
        self.assertEqual(len({s["id"] for s in self.toate}), len(self.toate))
        texte = [P.text_mesaj(s, "A") for s in self.toate]
        self.assertEqual(len(set(texte)), len(texte))

    def test_variante(self):
        for s in self.toate:
            with self.subTest(s=s["id"]):
                for lb in ("ro", "en"):
                    self.assertEqual(len(s[lb]["optiuni"]), 4)
                    self.assertEqual(len(set(s[lb]["optiuni"])), 4)
                self.assertEqual(len({P.fara_diacritice(o) for o in s["ro"]["optiuni"]}), 4)
                self.assertIn(s["corect"], P.LITERE)

    def test_litera_corecta_echilibrata(self):                                             # L27
        for d in (self.princ, self.pilot):
            k = Counter(s["corect"] for s in d["sarcini"])
            self.assertLessEqual(max(k.values()) - min(k.values()), 1)

    def test_conditia_b_difera_de_a_doar_prin_diacritice(self):                           # L12
        for s in self.toate:
            a, b = P.text_mesaj(s, "A"), P.text_mesaj(s, "B")
            self.assertEqual(len(a), len(b))
            self.assertIsNone(DIAC.search(b))
            for ca, cb in zip(a, b):
                if ca != cb:
                    self.assertIn(ca, P.DIACRITICE)
                    self.assertEqual(P.fara_diacritice(ca), cb)

    def test_destule_diacritice_si_numai_virgula(self):
        for s in self.toate:
            a = P.text_mesaj(s, "A")
            self.assertGreaterEqual(P.numar_diacritice(a), CD.MIN_DIACRITICE)
            self.assertNotRegex(a, "[şţŞŢ]")             # in prompt doar ș/ț cu virgula (Q25 nu e conditie)

    def test_engleza_fara_diacritice_romanesti(self):
        for s in self.toate:
            self.assertIsNone(DIAC.search(P.text_mesaj(s, "C")), s["id"])

    def test_numere_intregi_fara_zecimale(self):
        for s in self.toate:
            for t in (P.text_mesaj(s, "A"), P.text_mesaj(s, "C")):
                self.assertNotRegex(t, r"\d[.,]\d")

    def test_nume_fara_diacritice(self):
        for n in S.FEMEI + S.BARBATI:
            self.assertIsNone(DIAC.search(n))

    def test_aceleasi_numere_in_ro_si_en(self):
        for s in self.toate:
            n_ro = sorted(re.findall(r"\d+", P.text_mesaj(s, "A")))
            n_en = sorted(re.findall(r"\d+", P.text_mesaj(s, "C")))
            self.assertEqual(n_ro, n_en, s["id"])

    def test_instructiunea_fara_exemplu_de_litera(self):                                   # L10
        for instr in (P.INSTRUCTIUNE_RO, P.INSTRUCTIUNE_EN):
            self.assertNotRegex(instr, r"(RĂSPUNS|ANSWER)[:”\"]?\s*[ABCD]\b")
            self.assertNotRegex(instr, r"\b(Ln|X|N)\b")
        for s in self.toate[:5]:
            self.assertTrue(P.text_mesaj(s, "A").endswith(P.INSTRUCTIUNE_RO))
            self.assertTrue(P.text_mesaj(s, "C").endswith(P.INSTRUCTIUNE_EN))

    def test_un_singur_mesaj_de_utilizator(self):
        m = P.mesaje(self.toate[0], "B")
        self.assertEqual([x["role"] for x in m], ["user"])


class TestPlanuri(unittest.TestCase):
    def test_planurile_corespund_generatorului(self):
        gen = plan.construieste_toate()
        for f in C.FAZE:
            self.assertEqual(C.citeste_json(C.cale_plan(f)), gen[f], f)

    def test_seed_uri(self):                                                               # L18
        self.assertEqual(plan.verifica_seeduri(plan.construieste_toate()), [])

    def test_seed_coliziune_detectata(self):
        p = plan.construieste_toate()
        p["minipilot"]["blocuri"][0]["rulari"][0]["seed"] = p["principal"]["blocuri"][0]["rulari"][0]["seed"]
        self.assertTrue(plan.verifica_seeduri(p))

    def test_seed_anterior_detectat(self):
        p = plan.construieste_toate()
        vechi = plan.seeduri_anterioare()[0][0]
        for b in p["principal"]["blocuri"]:
            for r in b["rulari"]:
                if r["sarcina"] == "C01-1":
                    r["seed"] = vechi
        self.assertTrue(any("anterior" in x for x in plan.verifica_seeduri(p)))

    def test_fiecare_pereche_o_data_pe_model(self):
        p = plan.construieste_toate()
        for f in ("pilot", "minipilot", "principal"):
            n = len(C.incarca_sarcini(plan.SET_FAZA[f])) * len(C.CONDITII)
            for b in p[f]["blocuri"]:
                self.assertEqual(len(b["rulari"]), n)
                self.assertEqual(len({r["id"] for r in b["rulari"]}), n)

    def test_repetabilitate_refoloseste_pilotul(self):
        p = plan.construieste_toate()
        seed_pilot = {r["sarcina"]: r["seed"] for r in p["pilot"]["blocuri"][0]["rulari"]}
        for b in p["repetabilitate"]["blocuri"]:
            self.assertEqual(len(b["rulari"]), plan.SARCINI_REPETABILITATE * len(C.CONDITII))
            for r in b["rulari"]:
                self.assertEqual(r["seed"], seed_pilot[r["sarcina"]])

    def test_planurile_executate_nu_depind_de_excluderi(self):                          # Codex 8
        inainte = plan.construieste_toate()
        vechi = C.EXCLUSE_PRINCIPAL
        try:
            C.EXCLUSE_PRINCIPAL = ("G4-26B-A4B",)
            dupa = plan.construieste_toate()
        finally:
            C.EXCLUSE_PRINCIPAL = vechi
        for f in ("pilot", "repetabilitate", "minipilot"):
            self.assertEqual(inainte[f], dupa[f])
        self.assertEqual(len(dupa["principal"]["blocuri"]), len(C.MODELE) - 1)


if __name__ == "__main__":
    unittest.main()
