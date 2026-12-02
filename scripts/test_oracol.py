"""Teste: oracolul, cu cazuri-limita (L14), si validarea raspunsurilor LM Studio (L05, L07, L32).

python -m unittest discover -s scripts -p "test_*.py"
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import lmstudio  # noqa: E402
import oracol  # noqa: E402

SARCINA = {"corect": "C"}


def ev(text, finish="stop"):
    return oracol.evalueaza(SARCINA, {"raspuns": text, "finish_reason": finish})


class TestExtragere(unittest.TestCase):
    def test_formele_acceptate(self):
        for t in ("Calculul dă 18 lei.\nRĂSPUNS: C", "RASPUNS: C", "răspuns: c", "**RĂSPUNS:** C",
                  "**RĂSPUNS: C**", "RĂSPUNS: (C)", "RĂSPUNS: C)", "RĂSPUNS: C.", "ANSWER: C",
                  "Answer: C", "RĂSPUNSUL: C", "RĂSPUNS:C", "RĂSPUNS : C", "RĂSPUNS: [C]",
                  "RĂSPUNS: C) 18 lei", "RĂSPUNS： C"):
            with self.subTest(t=t):
                self.assertEqual(ev(t)["litera"], "C")
                self.assertTrue(ev(t)["corect"])

    def test_ultima_aparitie_decide(self):
        self.assertEqual(ev("Mă gândesc la RĂSPUNS: A, dar nu.\nRĂSPUNS: C")["litera"], "C")
        self.assertEqual(ev("RĂSPUNS: C\nDe fapt, RĂSPUNS: B")["litera"], "B")

    def test_fara_format(self):
        for t in ("Varianta corectă este C.", "C", "RĂSPUNS: E", "RĂSPUNS:", "", "RĂSPUNS: CD", "Răspunsul e C"):
            with self.subTest(t=t):
                e = ev(t)
                self.assertIsNone(e["litera"])
                self.assertEqual(e["categorie"], "fara_format")
                self.assertFalse(e["corect"])

    def test_cuvant_care_incepe_cu_litera_nu_conteaza(self):
        # „RĂSPUNS: Cel mai mic” nu este litera C urmata de limita de cuvant
        self.assertIsNone(ev("RĂSPUNS: Cel mai mic")["litera"])

    def test_trunchiat(self):
        e = ev("Calculăm: 3 pâini a câte 9 lei fac 27 de lei, apoi", "length")
        self.assertEqual(e["categorie"], "trunchiat")
        self.assertTrue(e["trunchiat"])
        # trunchiat, dar marcajul exista deja: se scoreaza litera, iar trunchierea se numara separat
        e = ev("RĂSPUNS: C\nExplicație suplimentară care continuă", "length")
        self.assertEqual(e["categorie"], "corect")
        self.assertTrue(e["trunchiat"])

    def test_gresit(self):
        self.assertEqual(ev("RĂSPUNS: B")["categorie"], "gresit")


class TestMasuriDescriptive(unittest.TestCase):
    def test_limba(self):
        self.assertEqual(oracol.limba("Ana are card și cumpără peste prag, deci primește reducerea.\nRĂSPUNS: A")
                         ["clasa"], "romana")
        self.assertEqual(oracol.limba("Ana are card si cumpara peste prag, deci primeste reducerea.")["clasa"],
                         "romana")
        self.assertEqual(oracol.limba("Ana has a card and spends more than the limit, so she gets it.")["clasa"],
                         "engleza")
        self.assertEqual(oracol.limba("Ana are card și cumpără peste prag, deci primește reducerea pentru că este "
                                      "client. The answer is that she has the card.")["clasa"], "amestec")
        self.assertEqual(oracol.limba("RĂSPUNS: A")["clasa"], "nedeterminat")

    def test_marcajul_nu_conteaza_la_limba(self):
        self.assertEqual(oracol.limba("ANSWER: A")["clasa"], "nedeterminat")

    def test_litere(self):
        l = oracol.litere_romanesti("Știți că ţara şi țara?\nRĂSPUNS: A — ș, ț, ă")
        self.assertEqual(l["st_virgula"], 3)          # Ș, ț, ț (randul cu marcajul nu se numara)
        self.assertEqual(l["st_sedila"], 2)           # ţ, ş
        self.assertEqual(l["aai"], 1)                 # ă


def raspuns_v0(**schimb):
    r = {"model": "qwen3.5-4b", "choices": [{"message": {"role": "assistant", "content": "RĂSPUNS: A"},
                                              "finish_reason": "stop"}],
         "usage": {"prompt_tokens": 100, "completion_tokens": 5},
         "stats": {"tokens_per_second": 10.0, "time_to_first_token": 1.0},
         "model_info": {"quant": "Q4_K_M"}, "runtime": dict(C.RUNTIME)}
    r.update(schimb)
    return r


class TestInterpretare(unittest.TestCase):
    def test_raspuns_valid(self):
        r = lmstudio.interpreteaza(raspuns_v0(), "qwen3.5-4b", 1.0)
        self.assertEqual(r["raspuns"], "RĂSPUNS: A")
        self.assertEqual(r["runtime"], C.RUNTIME)

    def test_model_diferit(self):
        with self.assertRaises(lmstudio.EroareInfrastructura) as cm:
            lmstudio.interpreteaza(raspuns_v0(model="alt-model"), "qwen3.5-4b", 1.0)
        self.assertEqual(cm.exception.detalii["etapa"], "provenienta")

    def test_runtime_lipsa_sau_diferit_opreste(self):
        for rt in (None, {"name": C.RUNTIME["name"], "version": "2.85.0"}, {"name": "alt", "version": "2.84.0"}):
            with self.subTest(rt=rt):
                with self.assertRaises(lmstudio.EroareInfrastructura) as cm:
                    lmstudio.interpreteaza(raspuns_v0(runtime=rt), "qwen3.5-4b", 1.0)
                self.assertEqual(cm.exception.detalii["etapa"], "runtime")
                self.assertTrue(cm.exception.opreste)

    def test_cuantizare_diferita(self):
        with self.assertRaises(lmstudio.EroareInfrastructura):
            lmstudio.interpreteaza(raspuns_v0(model_info={"quant": "Q8_0"}), "qwen3.5-4b", 1.0)

    def test_rationament(self):
        cazuri = [raspuns_v0(choices=[{"message": {"content": "x", "reasoning_content": "gândesc"}}]),
                  raspuns_v0(choices=[{"message": {"content": "<think>x</think>RĂSPUNS: A"}}]),
                  raspuns_v0(usage={"completion_tokens_details": {"reasoning_tokens": 3}})]
        for r in cazuri:
            with self.subTest(r=r):
                with self.assertRaises(lmstudio.EroareInfrastructura) as cm:
                    lmstudio.interpreteaza(r, "qwen3.5-4b", 1.0)
                self.assertEqual(cm.exception.detalii["etapa"], "rationament")

    def test_forma_gresita(self):
        for r in ([], {"choices": []}, raspuns_v0(choices=[{"message": {"content": 3}}]),
                  raspuns_v0(usage="x")):
            with self.subTest(r=r):
                with self.assertRaises(lmstudio.EroareInfrastructura) as cm:
                    lmstudio.interpreteaza(r, "qwen3.5-4b", 1.0)
                self.assertIsNotNone(cm.exception.detalii["corp_http"])     # L15

    def test_toti_parametrii_trimisi(self):
        p = lmstudio.payload([{"role": "user", "content": "x"}], "m", 7)
        for camp in ("temperature", "top_p", "top_k", "min_p", "repeat_penalty", "seed", "max_tokens", "model"):
            self.assertIn(camp, p)

    def test_model_incarcat(self):
        v0 = {"data": [{"id": "m", "state": "loaded", "quantization": "Q4_K_M", "loaded_context_length": C.CONTEXT}]}
        self.assertEqual(lmstudio.verifica_model_incarcat("m", v0), [])
        v0["data"][0]["loaded_context_length"] = 4096
        self.assertTrue(lmstudio.verifica_model_incarcat("m", v0))
        v0["data"][0]["loaded_context_length"] = C.CONTEXT
        v0["data"].append({"id": "n", "state": "loaded"})
        self.assertTrue(lmstudio.verifica_model_incarcat("m", v0))


if __name__ == "__main__":
    unittest.main()
