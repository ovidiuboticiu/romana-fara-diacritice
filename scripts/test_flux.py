"""Teste: fluxul complet cu un model simulat, intr-o copie temporara a repo-ului (L09, L11, L15-L18, L24, L32 si
corecturile auditului pre-execuție).

Acopera: refuzul rularii principale inainte de pilot si de inghetare; pilotul cu sesiuni limitate, intrerupte si
reluate; ultima linie incompleta in ambele jurnale; rezervarea unica (lansare dubla, inclusiv pentru generatoare);
erorile de infrastructura si reluarea lor; oprirea la doua erori la rand si la runtime schimbat; raportul
intermediar (fara fisier decizional); foaia de verificare manuala care nu se suprascrie; testul de repetabilitate
(perechi atomice) si concluzia lui; refuzul inghetarii fara deciziile din pilot; o corectura dupa pilot (pilotul
ramane verificabil); mini-pilotul si comparatia lui cu pilotul; inghetarea (antetul protocolului trecut la
„inghetat”) si refuzul unei a doua inghetari; refuzul rularii principale cu alt mediu declarat, fara runtime-ul din
protocol sau cu un fisier schimbat; rularea principala pe mai multe sesiuni; refuzul analizei cu manifestul
regenerat; analiza unica, cu tagul Git verificat; detectarea unui jurnal modificat (evaluare, sablon, cuantizare);
refuzul unui fisier decizional care nu mai corespunde jurnalului.

Pentru viteza, copia de test foloseste 2 modele si o singura instanta pe sablon in setul principal.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
AICI = Path(__file__).resolve().parent
sys.path.insert(0, str(AICI))
import analiza  # noqa: E402
import comun as C  # noqa: E402
import construieste_date as CD  # noqa: E402
import ingheata  # noqa: E402
import lmstudio  # noqa: E402
import plan  # noqa: E402
import porti  # noqa: E402
import prompturi as P  # noqa: E402
import raport_pilot  # noqa: E402
import ruleaza  # noqa: E402
import verifica  # noqa: E402

RADACINA_REALA = C.ROOT
MODELE_REALE = dict(C.MODELE)
INSTANTE_REALE = CD.INSTANTE_PRINCIPAL


class ModelSimulat:
    """Imita LM Studio (/api/v0/chat/completions): raspunde determinist, corect la ~80% din cereri, in limba
    cererii. Poate injecta erori HTTP, un runtime schimbat sau o intrerupere (Ctrl+C) la un anumit apel."""

    def __init__(self, erori_la=(), intrerupe_la=None, runtime_schimbat_la=None):
        self.n = 0
        self.erori_la = set(erori_la)
        self.intrerupe_la = intrerupe_la
        self.runtime_schimbat_la = runtime_schimbat_la
        self.incarcat = None
        sarcini = {**C.incarca_sarcini("pilot"), **C.incarca_sarcini("principal")}
        self.dupa_text = {P.text_mesaj(s, c): s for s in sarcini.values() for c in C.CONDITII}

    def __call__(self, messages, model_id, seed, max_tokens):
        self.n += 1
        self.incarcat = model_id
        if self.intrerupe_la is not None and self.n == self.intrerupe_la:
            raise KeyboardInterrupt
        if self.n in self.erori_la:
            raise lmstudio.EroareInfrastructura("HTTP 400 Bad Request", "http", '{"error":"simulat"}')
        text = messages[0]["content"]
        s = self.dupa_text.get(text)
        if s is None:                                             # incalzirea
            continut = "OK"
        else:
            h = int(hashlib.sha256(f"{model_id}|{text}".encode()).hexdigest(), 16)
            litera = s["corect"] if h % 10 < 8 else "ABCD"[(P.LITERE.index(s["corect"]) + 1) % 4]
            marcaj = "ANSWER" if text.endswith(P.INSTRUCTIUNE_EN) else "RĂSPUNS"
            expl = "This is the option that matches the text." if marcaj == "ANSWER" else \
                "Aceasta este varianta care se potrivește cu textul."
            continut = f"{expl}\n{marcaj}: {litera}" if h % 50 else expl          # ~2% fara format
        rt = dict(C.RUNTIME)
        if self.runtime_schimbat_la is not None and self.n >= self.runtime_schimbat_la:
            rt["version"] = "2.85.0"
        raspuns = {"model": model_id, "choices": [{"message": {"role": "assistant", "content": continut},
                                                   "finish_reason": "stop"}],
                   "usage": {"prompt_tokens": len(text) // 3, "completion_tokens": len(continut) // 3},
                   "stats": {"tokens_per_second": 9.5, "time_to_first_token": 0.8},
                   "model_info": {"quant": C.CUANTIZARE}, "runtime": rt}
        r = lmstudio.interpreteaza(raspuns, model_id, 0.01)
        r["memorie_inainte"] = r["memorie_dupa"] = {"incarcare_pct": 70}
        r["esantionare"] = lmstudio.esantionare(model_id)
        return r


def fabrica_get_json(model: ModelSimulat):
    def get_json(cale):
        incarcat = model.incarcat or next(iter(C.MODELE.values()))
        if cale == "/api/v0/models":
            return {"data": [{"id": incarcat, "state": "loaded", "quantization": C.CUANTIZARE,
                              "loaded_context_length": C.CONTEXT}]}, None
        return {"data": [{"id": i} for i in C.MODELE.values()]}, None
    return get_json


def runtime_ok():
    return {"comanda_gasita": True, "iesire": f"{C.RUNTIME['name']} {C.RUNTIME['version']} (selected)",
            "runtime_gasit": True}


def runtime_lipsa():
    return {"comanda_gasita": False, "iesire": None, "eroare": "comanda lms nu a fost gasita", "runtime_gasit": False}


def sesiune(faza, model=None, max_rulari=None, intrare=lambda _: "", runtime_ls=runtime_ok, un_model=False):
    model = model or ModelSimulat()
    with contextlib.redirect_stdout(io.StringIO()):
        return ruleaza.ruleaza_sesiune(faza, max_rulari, un_model=un_model, apel=model,
                                       get_json=fabrica_get_json(model), intrare=intrare, runtime_ls=runtime_ls)


def tacut(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


def raport(faza):
    sys.argv = ["raport_pilot.py", "--faza", faza]
    return tacut(raport_pilot.main)


def git(radacina, *args):
    return subprocess.run(["git", "-C", str(radacina), "-c", "user.name=Test", "-c", "user.email=t@t",
                           "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
                          capture_output=True, check=True)


class TestFlux(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rfd_test_"))
        shutil.copytree(RADACINA_REALA / "scripts", self.tmp / "scripts",
                        ignore=shutil.ignore_patterns("SHA256SUMS", "__pycache__"))
        (self.tmp / "data").mkdir()
        shutil.copy(RADACINA_REALA / "data" / "seeduri_anterioare.json", self.tmp / "data")
        (self.tmp / "PROTOCOL.md").write_text("# Protocol (copie de test)\n\n**Stare:** proiect, înainte de audit.\n",
                                              encoding="utf-8")
        C.seteaza_radacina(self.tmp)
        C.MODELE.clear()
        C.MODELE.update(dict(list(MODELE_REALE.items())[:2]))
        CD.INSTANTE_PRINCIPAL = 1
        tacut(CD.main)
        tacut(plan.main)

    def tearDown(self):
        C.seteaza_radacina(RADACINA_REALA)
        C.MODELE.clear()
        C.MODELE.update(MODELE_REALE)
        CD.INSTANTE_PRINCIPAL = INSTANTE_REALE
        shutil.rmtree(self.tmp, ignore_errors=True)

    def pilot_si_repetabilitate(self):
        self.assertEqual(sesiune("pilot"), 0)
        self.assertEqual(raport("pilot"), 0)
        self.assertEqual(sesiune("repetabilitate"), 0)
        self.assertEqual(raport("repetabilitate"), 0)

    def test_flux_complet(self):
        # 1. Rularea principala inainte de pilot si de inghetare: refuzata, fara niciun apel.
        m = ModelSimulat()
        self.assertEqual(sesiune("principal", model=m), 2)
        self.assertEqual(m.n, 0)

        # 2. Pilot: sesiune limitata; raportul pe jurnal incomplet e intermediar, fara fisier decizional.
        self.assertEqual(sesiune("pilot", max_rulari=20), 0)
        self.assertEqual(raport("pilot"), 0)
        self.assertFalse((C.REZULTATE / "pilot" / "reper.json").exists())
        self.assertIn("INTERMEDIAR", (C.REZULTATE / "pilot" / "raport_pilot.md").read_text(encoding="utf-8"))
        # Sesiune intrerupta cu Ctrl+C; oprire brusca: ultimele linii incomplete se muta in .fragment.
        self.assertEqual(sesiune("pilot", model=ModelSimulat(intrerupe_la=10)), 0)
        with C.cale_rulari("pilot").open("ab") as f:
            f.write(b'{"id_rulare": "trunchiat')
        with C.cale_sesiuni().open("ab") as f:
            f.write(b'{"tip": "pornire", "sesi')
        # Lansare dubla: alt proces are rezervarea -> refuz, fara niciun apel.
        lacat = C.DATA / ".rezervare.lock"
        lacat.write_text("alt proces", encoding="utf-8")
        m = ModelSimulat()
        self.assertEqual(sesiune("pilot", model=m), 2)
        self.assertEqual(m.n, 0)
        self.assertEqual(tacut(analiza.main, verifica_tag=False), 2)
        self.assertEqual(tacut(plan.main), 2)                                   # Codex 12
        lacat.unlink()
        # Doua erori de infrastructura la rand: sesiunea se opreste cu codul 3.
        self.assertEqual(sesiune("pilot", model=ModelSimulat(erori_la={3, 4})), 3)
        self.assertTrue(C.cale_rulari("pilot").with_name("rulari_pilot.jsonl.fragment").exists())
        self.assertTrue(C.cale_sesiuni().with_name("sesiuni.jsonl.fragment").exists())
        # O eroare izolata, apoi pilotul se incheie; rularile invalide se reiau o data, la finalul blocului.
        self.assertEqual(sesiune("pilot", model=ModelSimulat(erori_la={5})), 0)
        st = verifica.stare_plan("pilot")
        self.assertTrue(verifica.plan_incheiat(st))
        self.assertEqual(sum(1 for v in st.values() if v == "invalida_definitiv"), 0)
        ok, probleme, _ = verifica.integritate("pilot")
        self.assertTrue(ok, probleme)
        self.assertEqual(len([x for x in C.citeste_jsonl(C.cale_rulari("pilot")) if x["incercare"] == 2]), 3)

        # 3. Raportul pilotului (complet) si foaia de verificare manuala, care nu se suprascrie.
        self.assertEqual(raport("pilot"), 0)
        reper = C.citeste_json(C.REZULTATE / "pilot" / "reper.json")
        self.assertTrue(reper["complet"])
        self.assertGreaterEqual(reper["max_tokens_recomandat"], lmstudio.MAX_TOKENS)
        foaie = C.REZULTATE / "pilot" / "verificare_manuala_pilot.csv"
        foaie.write_text(foaie.read_text(encoding="utf-8-sig") + "adnotare,,da,\n", encoding="utf-8")
        self.assertEqual(raport("pilot"), 0)
        self.assertIn("adnotare", foaie.read_text(encoding="utf-8"))
        # Inghetarea e refuzata fara testul de repetabilitate.
        self.assertEqual(tacut(ingheata.main), 2)

        # 4. Repetabilitatea: o intrerupere nu lasa perechi incomplete; concluzia pe toate cererile planificate.
        self.assertEqual(sesiune("repetabilitate", model=ModelSimulat(intrerupe_la=4)), 0)
        self.assertEqual(raport("repetabilitate"), 0)
        self.assertFalse((C.REZULTATE / "repetabilitate" / "repetabilitate.json").exists())
        self.assertEqual(sesiune("repetabilitate"), 0)
        self.assertEqual(raport("repetabilitate"), 0)
        rep = C.citeste_json(C.REZULTATE / "repetabilitate" / "repetabilitate.json")
        self.assertEqual(rep["concluzie"], "o rulare")
        self.assertEqual(rep["cereri_planificate"], 2 * plan.SARCINI_REPETABILITATE * len(C.CONDITII))
        for x in C.citeste_jsonl(C.cale_rulari("repetabilitate")):
            if x["stare"] == "VALIDA":
                self.assertIn("r1", x["rezultat"])
                self.assertIn("r2", x["rezultat"])

        # 5. Corectura unica dupa pilot (un fisier de cod se schimba): pilotul ramane verificabil.
        p = C.SCRIPTS / "prompturi.py"
        p.write_text(p.read_text(encoding="utf-8") + "\n# corectura dupa pilot\n", encoding="utf-8")
        ok, probleme, _ = verifica.integritate("pilot")
        self.assertTrue(ok, probleme)
        # Mini-pilotul ruleaza; raportul lui compara cu pilotul.
        self.assertEqual(sesiune("minipilot"), 0)
        self.assertEqual(raport("minipilot"), 0)
        self.assertIn("Diferențele față de pilot",
                      (C.REZULTATE / "minipilot" / "raport_minipilot.md").read_text(encoding="utf-8"))

        # 6. Fara inghetare, rularea principala e refuzata. Inghetarea: antetul trece la „inghetat”.
        self.assertEqual(sesiune("principal"), 2)
        self.assertEqual(tacut(ingheata.main), 0)
        self.assertIn("**Stare:** înghețat", (self.tmp / "PROTOCOL.md").read_text(encoding="utf-8"))
        self.assertEqual(verifica.verifica_sums(), [])
        self.assertEqual(tacut(ingheata.main), 2)                       # a doua inghetare: refuzata
        git(self.tmp, "init", "-q")
        git(self.tmp, "add", "-A")
        git(self.tmp, "commit", "-q", "-m", "inghetare")
        git(self.tmp, "tag", porti.TAG)

        # 7. Refuzuri la pornirea rularii principale.
        m = ModelSimulat()
        self.assertEqual(sesiune("principal", model=m, intrare=lambda q: "4" if "Thread" in q else ""), 2)
        self.assertEqual(sesiune("principal", model=m, runtime_ls=runtime_lipsa), 2)
        self.assertEqual(m.n, 0)
        original = p.read_bytes()
        p.write_bytes(original + b"# schimbare dupa inghetare\n")
        self.assertEqual(sesiune("principal", model=m), 2)
        self.assertEqual(m.n, 0)
        p.write_bytes(original)

        # 8. Rularea principala: runtime schimbat in timpul sesiunii -> oprire imediata (L32), apoi reluare.
        self.assertEqual(sesiune("principal", model=ModelSimulat(runtime_schimbat_la=15)), 3)
        rulari = C.citeste_jsonl(C.cale_rulari("principal"))
        self.assertEqual(rulari[-1]["stare"], "INVALIDA")
        self.assertEqual(rulari[-1]["detalii_eroare"]["etapa"], "runtime")
        self.assertEqual(sesiune("principal", max_rulari=50), 0)
        # Rularea pe etape (--un-model): fiecare sesiune termina un singur model, in ordinea din plan.
        plan_p = C.citeste_json(C.cale_plan("principal"))
        for k, bloc in enumerate(plan_p["blocuri"]):
            self.assertEqual(sesiune("principal", un_model=True), 0)
            st = verifica.stare_plan("principal")
            for j, b in enumerate(plan_p["blocuri"]):
                facute = [st[x["id"]] == "valida" for x in b["rulari"]]
                self.assertTrue(all(facute) if j <= k else not any(facute), (k, j))
        self.assertEqual(sesiune("principal", un_model=True), 0)          # nimic de facut: sesiune goala
        self.assertTrue(verifica.plan_incheiat(verifica.stare_plan("principal")))

        # 9. Manifest regenerat dupa rulare (alt cod statistic): analiza refuza (Codex 3).
        st_py = C.SCRIPTS / "statistica.py"
        st_orig, sums_orig = st_py.read_bytes(), C.SUMS.read_bytes()
        st_py.write_bytes(st_orig + b"\n")
        C.scrie_atomic(C.SUMS, verifica.text_manifest())
        self.assertEqual(tacut(analiza.main, verifica_tag=False), 2)
        self.assertEqual(tacut(analiza.main), 2)
        st_py.write_bytes(st_orig)
        C.SUMS.write_bytes(sums_orig)

        # 10. Analiza: o singura data, cu tagul verificat.
        self.assertEqual(tacut(analiza.main), 0)
        rez = C.citeste_json(C.REZULTATE / "principal" / "rezultate.json")
        self.assertIn("A-B", rez["comparatii"])
        self.assertIn("A-C", rez["comparatii"])
        self.assertTrue(rez["bootstrap"]["stratificat"])
        self.assertTrue((C.REZULTATE / "principal" / "esantion_validare.csv").exists())
        self.assertTrue((C.REZULTATE / "principal" / "analiza_incheiata.json").exists())
        self.assertEqual(tacut(analiza.main), 2)
        # Dupa analiza, rularea principala nu mai continua.
        self.assertEqual(sesiune("principal"), 2)

    def test_jurnal_modificat_detectat(self):
        self.assertEqual(sesiune("pilot"), 0)
        p = C.cale_rulari("pilot")
        original = p.read_text(encoding="utf-8").splitlines()
        k = next(i for i, l in enumerate(original) if json.loads(l)["stare"] == "VALIDA")
        for schimbare in ("evaluare", "sablon", "cuantizare"):
            with self.subTest(schimbare=schimbare):
                x = json.loads(original[k])
                if schimbare == "evaluare":
                    x["evaluare"]["corect"] = not x["evaluare"]["corect"]
                elif schimbare == "sablon":                                    # Codex 4
                    x["sablon"] = "XX"
                else:
                    x["rezultat"]["model_info"]["quant"] = "Q8_0"
                linii = list(original)
                linii[k] = json.dumps(x, ensure_ascii=False)
                p.write_text("\n".join(linii) + "\n", encoding="utf-8")
                ok, probleme, _ = verifica.integritate("pilot")
                self.assertFalse(ok)
                self.assertTrue(verifica.verifica_checkpoint("pilot", exact=True))
        p.write_text("\n".join(original) + "\n", encoding="utf-8")

    def test_decizie_veche_refuzata(self):
        """Un fisier decizional care nu mai corespunde jurnalului nu e acceptat (Codex 2)."""
        self.pilot_si_repetabilitate()
        self.assertEqual(porti.decizii_pilot(), [])
        reper = C.citeste_json(C.REZULTATE / "pilot" / "reper.json")
        reper["sha256_rulari"]["pilot"] = "0" * 64
        C.scrie_json(C.REZULTATE / "pilot" / "reper.json", reper)
        self.assertTrue(porti.decizii_pilot())


if __name__ == "__main__":
    unittest.main()
