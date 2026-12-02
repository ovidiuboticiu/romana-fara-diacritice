"""Teste: statistica si regulile de verdict (PROTOCOL 6; Codex 7, ChatGPT C06, C07, C09)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import statistica as ST  # noqa: E402

STRATURI = {"calcul": ["C1", "C2"], "extragere": ["E1", "E2"]}


def agregat(perechi):
    return ST.diferente_pe_sablon(perechi)


class TestStatistica(unittest.TestCase):
    def test_model_fara_perechi_face_media_neestimabila(self):
        ag = agregat({"m1": {"C1": [(1, 0)], "C2": [(1, 0)], "E1": [(1, 1)], "E2": [(0, 0)]}, "m2": {}})
        r = ST.bootstrap(ag, ["m1", "m2"], STRATURI, b=200)
        self.assertIsNone(r["estimare"])
        self.assertIsNone(r["ic95"])
        self.assertEqual(ST.verdict(r["estimare"], r["ic95"]), "neestimabil")
        self.assertEqual(r["replici_neestimabile"], 200)

    def test_media_neponderata_pe_modele(self):
        ag = agregat({"m1": {t: [(1, 0)] for t in ("C1", "C2", "E1", "E2")},
                      "m2": {t: [(1, 1)] for t in ("C1", "C2", "E1", "E2")}})
        est, pm = ST.estimare(ag, ["m1", "m2"], ["C1", "C2", "E1", "E2"])
        self.assertEqual(pm, {"m1": 100.0, "m2": 0.0})
        self.assertEqual(est, 50.0)

    def test_bootstrap_stratificat_pastreaza_tipurile(self):
        # tipul „calcul” are efect +100, „extragere” 0: orice replica stratificata da exact 50
        ag = agregat({"m1": {"C1": [(1, 0)], "C2": [(1, 0)], "E1": [(1, 1)], "E2": [(0, 0)]}})
        r = ST.bootstrap(ag, ["m1"], STRATURI, b=300)
        self.assertEqual(r["ic95"], [50.0, 50.0])

    def test_verdict_limite_stricte(self):
        self.assertEqual(ST.verdict(0.0, [-4.9, 4.9]), "practic echivalente")
        self.assertEqual(ST.verdict(0.0, [-5.0, 4.9]), "neconcludent")
        self.assertEqual(ST.verdict(5.2, [0.3, 10.1]), "prima conditie mai buna")
        self.assertEqual(ST.verdict(4.99, [0.3, 9.0]), "neconcludent")
        self.assertEqual(ST.verdict(-6.0, [-11.0, -0.1]), "a doua conditie mai buna")
        self.assertEqual(ST.verdict(2.0, [0.5, 3.5]), "practic echivalente")
        self.assertEqual(ST.verdict(None, None), "neestimabil")


if __name__ == "__main__":
    unittest.main()
