"""Teste: oracolul, cu cazuri-limita (L14), si validarea raspunsurilor LM Studio (L05, L07, L32).

python -m unittest discover -s scripts -p "test_*.py"
"""
from __future__ import annotations

import subprocess
import sys
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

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
                  "RĂSPUNS: C) 18 lei", "RĂSPUNS： C", "**RĂSPUNS**: C", "RĂSPUNS: c.", "RĂSPUNS: C, deoarece",
                  unicodedata.normalize("NFD", "RĂSPUNS: C"), "__RĂSPUNS:__ C"):
            with self.subTest(t=t):
                self.assertEqual(ev(t)["litera"], "C")
                self.assertTrue(ev(t)["corect"])

    def test_ultimul_marcaj_decide(self):                                              # Codex 6
        self.assertEqual(ev("Mă gândesc la RĂSPUNS: A, dar nu.\nRĂSPUNS: C")["litera"], "C")
        self.assertEqual(ev("RĂSPUNS: C\nDe fapt, RĂSPUNS: B")["litera"], "B")
        # ultimul marcaj fara litera valida: fara format, chiar daca un marcaj anterior avea litera
        self.assertEqual(ev("ANSWER: C\nANSWER: E")["categorie"], "fara_format")
        self.assertEqual(ev("RĂSPUNS: C\nRĂSPUNS:")["categorie"], "fara_format")

    def test_raspuns_multiplu(self):
        for t in ("ANSWER: A/B", "RĂSPUNS: A sau B", "RĂSPUNS: C, D", "RĂSPUNS: A și C", "ANSWER: B or C"):
            with self.subTest(t=t):
                self.assertEqual(ev(t)["categorie"], "fara_format")

    def test_marcajul_e_cuvant_separat(self):
        for t in ("NONANSWER: C", "PRERĂSPUNS: C", "XANSWER: C"):
            with self.subTest(t=t):
                self.assertIsNone(ev(t)["litera"])

    def test_minuscula_doar_la_final(self):
        self.assertIsNone(ev("Răspuns: a doua variantă")["litera"])
        self.assertEqual(ev("Răspuns: c")["litera"], "C")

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

    def test_marcaj_pe_acelasi_rand_cu_explicatia(self):                          # corectura dupa pilot
        t = "Laura se retrage, deci Daniela devine reprezentanta clasei. RĂSPUNS: B"
        self.assertEqual(oracol.text_fara_marcaj(t), "Laura se retrage, deci Daniela devine reprezentanta clasei. ")
        self.assertEqual(oracol.limba("Ana are card și cumpără peste prag, deci primește reducerea. RĂSPUNS: A")
                         ["clasa"], "romana")
        self.assertEqual(oracol.text_fara_marcaj("Explicație.\nRĂSPUNS: A — ș, ț"), "Explicație.\n")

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
        cazuri = [raspuns_v0(choices=[{"message": {"content": "x", "reasoning_content": "gândesc"},
                                       "finish_reason": "stop"}]),
                  raspuns_v0(choices=[{"message": {"content": "<think>x</think>RĂSPUNS: A"}, "finish_reason": "stop"}]),
                  raspuns_v0(usage={"prompt_tokens": 5, "completion_tokens": 3,
                                    "completion_tokens_details": {"reasoning_tokens": 3}})]
        for r in cazuri:
            with self.subTest(r=r):
                with self.assertRaises(lmstudio.EroareInfrastructura) as cm:
                    lmstudio.interpreteaza(r, "qwen3.5-4b", 1.0)
                self.assertEqual(cm.exception.detalii["etapa"], "rationament")

    def test_raspuns_gol_valid(self):
        r = lmstudio.interpreteaza(raspuns_v0(choices=[{"message": {"content": ""}, "finish_reason": "stop"}]),
                                   "qwen3.5-4b", 1.0)
        self.assertEqual(r["raspuns"], "")

    def test_forma_gresita(self):                                                       # Codex 5
        for r in ([], {"choices": []}, raspuns_v0(choices=[{"message": {"content": 3}, "finish_reason": "stop"}]),
                  raspuns_v0(usage="x"), raspuns_v0(choices=[{"message": {}, "finish_reason": "stop"}]),
                  raspuns_v0(choices=[{"message": {"content": "x"}}]),
                  raspuns_v0(choices=[{"message": {"content": "x"}, "finish_reason": "ciudat"}]),
                  raspuns_v0(usage={}), raspuns_v0(usage={"prompt_tokens": 5}),
                  raspuns_v0(usage={"prompt_tokens": 5, "completion_tokens": "3"}),
                  raspuns_v0(choices=[{"message": {"content": "x", "reasoning_content": 3}, "finish_reason": "stop"}])):
            with self.subTest(r=r):
                with self.assertRaises(lmstudio.EroareInfrastructura) as cm:
                    lmstudio.interpreteaza(r, "qwen3.5-4b", 1.0)
                self.assertIsNotNone(cm.exception.detalii["corp_http"])     # L15

    def test_toti_parametrii_trimisi(self):
        for mid in C.MODELE.values():
            p = lmstudio.payload([{"role": "user", "content": "x"}], mid, 7)
            for camp in ("temperature", "top_p", "top_k", "min_p", "repeat_penalty", "seed", "max_tokens", "model"):
                self.assertIn(camp, p)
            self.assertEqual(p["repeat_penalty"], 1.0)

    def test_esantionarea_recomandata_pe_familie(self):
        self.assertEqual(lmstudio.esantionare("qwen3.5-9b")["temperature"], 0.7)
        self.assertEqual(lmstudio.esantionare("qwen3.5-4b")["top_k"], 20)
        self.assertEqual(lmstudio.esantionare("gemma-4-26b-a4b-it")["top_k"], 64)
        self.assertEqual(lmstudio.esantionare("ministral-3-8b-instruct-2512")["temperature"], 0.15)
        with self.assertRaises(ValueError):
            lmstudio.esantionare("alt-model")

    def test_lms_runtime_ls_potrivire_exacta(self):                                   # Codex 13
        nume, ver = C.RUNTIME["name"], C.RUNTIME["version"]

        def ruleaza(iesire, cod=0):
            p = subprocess.CompletedProcess([], cod, iesire.encode(), b"")
            with mock.patch("shutil.which", return_value="lms"), mock.patch("subprocess.run", return_value=p):
                return lmstudio.lms_runtime_ls()["runtime_gasit"]
        antet = "LLM ENGINE      SELECTED    MODEL FORMAT\n"
        self.assertTrue(ruleaza(antet + f"{nume}@2.83.0          GGUF\n{nume}@{ver}     \u2713      GGUF\n"))
        self.assertFalse(ruleaza(antet + f"{nume}@{ver}            GGUF\n"))            # instalat, dar neselectat
        self.assertFalse(ruleaza(antet + f"{nume}@{ver}1    \u2713      GGUF\n"))
        self.assertFalse(ruleaza(antet + f"{nume}-x@{ver}   \u2713      GGUF\n"))
        self.assertFalse(ruleaza(antet + f"{nume}   {ver}   \u2713\n"))
        self.assertFalse(ruleaza(antet + f"{nume}@{ver}     \u2713      GGUF\n", cod=1))

    def test_model_incarcat(self):
        v0 = {"data": [{"id": "m", "state": "loaded", "quantization": "Q4_K_M", "loaded_context_length": C.CONTEXT}]}
        self.assertEqual(lmstudio.verifica_model_incarcat("m", v0), [])
        v0["data"][0]["loaded_context_length"] = 4096
        self.assertTrue(lmstudio.verifica_model_incarcat("m", v0))
        v0["data"][0]["loaded_context_length"] = C.CONTEXT
        v0["data"].append({"id": "n", "state": "loaded"})
        self.assertTrue(lmstudio.verifica_model_incarcat("m", v0))
        self.assertTrue(lmstudio.verifica_model_incarcat("m", {"data": None}))
        self.assertTrue(lmstudio.verifica_model_incarcat("m", None))


if __name__ == "__main__":
    unittest.main()
