"""Raportul pilotului, al mini-pilotului si al testului de repetabilitate (PROTOCOL 7). Datele nu intra in analiza.

python scripts/raport_pilot.py --faza pilot
python scripts/raport_pilot.py --faza repetabilitate
python scripts/raport_pilot.py --faza minipilot

Scrie in rezultate/<faza>/:
- raport_<faza>.md - tipurile de rezultat pe model si conditie (L11), trunchierile (L22), cel mai lung raspuns,
  durata, viteza, memoria, perechile discordante, limba si literele ș/ț; semnalele de plafon si podea, regula
  pentru Gemma 4 26B-A4B (pilot); diferentele fata de pilot (mini-pilot); concluzia regulii 7.2 (repetabilitate);
- verdicte_<faza>.csv - fiecare raspuns cu verdictul oracolului (se regenereaza la fiecare rulare);
- verificare_manuala_<faza>.csv - foaia pentru verificarea de mana (L14): se creeaza o singura data si nu se
  suprascrie, ca adnotarile autorului sa nu se piarda; randurile sunt legate de raspuns prin SHA-256 al textului;
- reper.json (pilot, mini-pilot) / repetabilitate.json - fisierele decizionale. Se scriu NUMAI daca planul este
  incheiat, jurnalul coincide cu ultima sesiune inchisa si integritatea trece; contin digesturile jurnalelor
  folosite (porti.py le verifica). Pe un jurnal incomplet raportul se scrie marcat INTERMEDIAR, fara fisier
  decizional.
"""
from __future__ import annotations

import argparse
import csv
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import lmstudio  # noqa: E402
import verifica  # noqa: E402

MODEL_MARE = "G4-26B-A4B"
PRAG_MEMORIE_PCT = 92               # regula de excludere fixata pe 2 dec. 2026 (triere, E1)
PRAG_VITEZA_TOK_S = 5.0
PRAG_PLAFON = 0.95                  # semnale descriptive (PROTOCOL 7.3)
PRAG_PODEA = 0.35
PRAG_MINIPILOT_PP = 15.0            # PROTOCOL 7.5
MAX_LITERE_DIFERITE = 2             # PROTOCOL 7.2
COMPARATII = (("A", "B"), ("A", "C"))


def _valide(rulari: list[dict]) -> dict[str, dict]:
    return {x["id_rulare"]: x for x in rulari if x["stare"] == "VALIDA"}


def _stats(x: dict, camp: str) -> float | None:
    st = (x.get("rezultat") or {}).get("stats") or {}
    v = st.get(camp)
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _mem(x: dict) -> int | None:
    r = x.get("rezultat") or {}
    vals = [m.get("incarcare_pct") for m in (r.get("memorie_inainte"), r.get("memorie_dupa")) if isinstance(m, dict)]
    vals = [v for v in vals if isinstance(v, int)]
    return max(vals) if vals else None


def _rot(x, z=1):
    return "–" if x is None else f"{x:.{z}f}"


def _pct(k, n):
    return None if not n else 100.0 * k / n


def stare_jurnal(faza: str) -> tuple[bool, list[str]]:
    """(complet, probleme): planul incheiat, jurnalul identic cu ultima inchidere, integritatea trece."""
    probleme = []
    if not verifica.plan_incheiat(verifica.stare_plan(faza)):
        probleme.append("planul nu este incheiat")
    probleme += verifica.verifica_checkpoint(faza, exact=True)
    ok, pi, _ = verifica.integritate(faza)
    probleme += pi
    return not probleme, probleme


def _sha_jurnal(faza: str) -> str:
    p = C.cale_rulari(faza)
    return C.sha256_bytes(p.read_bytes() if p.exists() else b"")


def celule(val: dict[str, dict]) -> dict:
    """Pe (model, conditie): numaratorile categoriilor si numitorul."""
    pe = defaultdict(list)
    for x in val.values():
        pe[(x["model"], x["conditie"])].append(x)
    out = {}
    for k, xs in pe.items():
        cat = Counter(x["evaluare"]["categorie"] for x in xs)
        out[k] = {"n": len(xs), "corect": cat["corect"], "gresit": cat["gresit"], "fara_format": cat["fara_format"],
                  "trunchiat": cat["trunchiat"], "trunchiat_total": sum(1 for x in xs if x["evaluare"]["trunchiat"])}
    return out


def discordante(val: dict[str, dict], c1: str, c2: str) -> dict[str, tuple[int, int, int]]:
    """Pe model: (perechi, c1 corect si c2 gresit, c1 gresit si c2 corect) - calculat direct (C08)."""
    pe = defaultdict(dict)
    for x in val.values():
        pe[(x["model"], x["sarcina"])][x["conditie"]] = x["evaluare"]["corect"]
    out = defaultdict(lambda: [0, 0, 0])
    for (m, _), d in pe.items():
        if c1 in d and c2 in d:
            out[m][0] += 1
            out[m][1] += d[c1] and not d[c2]
            out[m][2] += d[c2] and not d[c1]
    return {m: tuple(v) for m, v in out.items()}


def raport_faza(faza: str) -> tuple[list[str], dict]:
    rulari = C.citeste_jsonl(C.cale_rulari(faza))
    val = _valide(rulari)
    plan = C.citeste_json(C.cale_plan(faza))
    modele = [b["model"] for b in plan["blocuri"]]
    st = verifica.stare_plan(faza, rulari)
    complet, probleme = stare_jurnal(faza)
    out = [f"# Raportul fazei `{faza}`" + ("" if complet else " — INTERMEDIAR (jurnal incomplet)"), ""]
    if not complet:
        out += ["Raport intermediar: nu se scrie fișierul decizional. Motive: " + "; ".join(probleme), ""]
    out += [f"Rulări valide: {len(val)}; stare plan: {dict(Counter(st.values()))}.",
            f"Erori de infrastructură (toate încercările): {sum(1 for x in rulari if x['stare'] == 'INVALIDA')}.", ""]
    etape = Counter((x["detalii_eroare"] or {}).get("etapa") for x in rulari if x["stare"] == "INVALIDA")
    if etape:
        out += ["Etapele erorilor: " + ", ".join(f"{k}: {v}" for k, v in etape.items()), ""]

    cel = celule(val)
    out += ["## Tipurile de rezultat pe model și condiție (L11, L22)", "",
            "| Model | Cond. | n | corect | greșit | fără format | trunchiat (fără literă) | oprite la limită (total) | "
            "acuratețe |", "|---|---|---|---|---|---|---|---|---|"]
    for m in modele:
        for c in C.CONDITII:
            k = cel.get((m, c), {"n": 0, "corect": 0, "gresit": 0, "fara_format": 0, "trunchiat": 0,
                                 "trunchiat_total": 0})
            out.append(f"| {m} | {c} | {k['n']} | {k['corect']} | {k['gresit']} | {k['fara_format']} | "
                       f"{k['trunchiat']} | {k['trunchiat_total']} | {_rot(_pct(k['corect'], k['n']), 0)}% |")

    out += ["", "## Perechile discordante (calculate direct, C08)", "",
            "| Model | A–B: perechi | A corect, B greșit | A greșit, B corect | A–C: perechi | A corect, C greșit | "
            "A greșit, C corect |", "|---|---|---|---|---|---|---|"]
    dab, dac = discordante(val, "A", "B"), discordante(val, "A", "C")
    for m in modele:
        a, b = dab.get(m, (0, 0, 0)), dac.get(m, (0, 0, 0))
        out.append(f"| {m} | {a[0]} | {a[1]} | {a[2]} | {b[0]} | {b[1]} | {b[2]} |")

    out += ["", "## Lungime, durată, viteză, memorie", "",
            "| Model | tokeni completare max | caractere max | durată medie (s) | durată max (s) | "
            "tokeni/s (medie) | până la primul token (s, medie) | memorie max (%) |", "|---|---|---|---|---|---|---|---|"]
    reper = {"faza": faza, "complet": complet, "pe_model": {}, "max_tokens_folosit": lmstudio.MAX_TOKENS}
    for m in modele:
        xs = [x for x in val.values() if x["model"] == m]
        if not xs:
            out.append(f"| {m} | – | – | – | – | – | – | – |")
            continue
        tc = [x["rezultat"]["tokeni_completare"] for x in xs]
        lung = max(xs, key=lambda x: len(x["rezultat"]["raspuns"]))
        dur = [x["rezultat"]["durata_s"] for x in xs]
        vit = [v for v in (_stats(x, "tokens_per_second") for x in xs) if v is not None]
        tt = [v for v in (_stats(x, "time_to_first_token") for x in xs) if v is not None]
        mem = [v for v in map(_mem, xs) if v is not None]
        r = {"tokeni_completare_max": max(tc), "caractere_max": len(lung["rezultat"]["raspuns"]),
             "id_cel_mai_lung": lung["id_rulare"], "durata_medie_s": statistics.mean(dur), "durata_max_s": max(dur),
             "tokeni_s_medie": statistics.mean(vit) if vit else None,
             "ttft_mediu_s": statistics.mean(tt) if tt else None, "memorie_max_pct": max(mem) if mem else None,
             "secunde_total": sum(dur), "rulari": len(xs)}
        reper["pe_model"][m] = r
        out.append(f"| {m} | {r['tokeni_completare_max']} | {r['caractere_max']} | {_rot(r['durata_medie_s'])} | "
                   f"{_rot(r['durata_max_s'])} | {_rot(r['tokeni_s_medie'])} | {_rot(r['ttft_mediu_s'], 2)} | "
                   f"{_rot(r['memorie_max_pct'], 0)} |")
    tmax = max((r["tokeni_completare_max"] for r in reper["pe_model"].values()), default=0)
    recomandat = max(lmstudio.MAX_TOKENS, -(-2 * tmax // 50) * 50)
    reper.update({"tokeni_completare_max": tmax, "max_tokens_recomandat": recomandat})
    out += ["", f"Cel mai lung răspuns: {tmax} tokeni. Limita folosită: {lmstudio.MAX_TOKENS}. Limita recomandată "
                f"(cel puțin dublul, rotunjit în sus la 50, minimum limita actuală; L22): **{recomandat}**.", ""]

    out += ["## Tokenii promptului pe condiție (Q20, descriptiv)", "", "| Model | A | B | C | A/C | B/C |",
            "|---|---|---|---|---|---|"]
    for m in modele:
        med = {}
        for c in C.CONDITII:
            v = [x["rezultat"]["tokeni_prompt"] for x in val.values() if x["model"] == m and x["conditie"] == c]
            med[c] = statistics.mean(v) if v else None
        rap = lambda a, b: None if not a or not b else a / b  # noqa: E731
        out.append(f"| {m} | {_rot(med['A'], 0)} | {_rot(med['B'], 0)} | {_rot(med['C'], 0)} | "
                   f"{_rot(rap(med['A'], med['C']), 2)} | {_rot(rap(med['B'], med['C']), 2)} |")

    out += semnale_plafon_podea(cel, modele)

    if faza == "pilot":
        n_principal = len(C.incarca_sarcini("principal")) * len(C.CONDITII)
        ore = sum(reper["pe_model"][m]["durata_medie_s"] * n_principal for m in C.modele_principal()
                  if m in reper["pe_model"]) / 3600
        reper["ore_estimate_principal"] = ore
        out += ["", f"Estimarea rulării principale ({n_principal} de rulări pe model, din durata medie a pilotului, "
                    f"pentru modelele din planul principal): **{ore:.1f} ore**.", ""]
        out += regula_model_mare(reper)
    if faza == "minipilot":
        out += comparatie_minipilot(cel, modele)

    out += ["## Limba răspunsului și literele ș/ț (Q24, Q25, descriptiv)", "",
            "| Model | Cond. | română | engleză | amestec | nedeterminat | ș/ț cu virgulă | ş/ţ cu sedilă | ă/â/î |",
            "|---|---|---|---|---|---|---|---|---|"]
    for m in modele:
        for c in C.CONDITII:
            xs = [x for x in val.values() if x["model"] == m and x["conditie"] == c]
            k = Counter(x["evaluare"]["limba"]["clasa"] for x in xs)
            lt = [x["evaluare"]["litere"] for x in xs]
            out.append(f"| {m} | {c} | {k['romana']} | {k['engleza']} | {k['amestec']} | {k['nedeterminat']} | "
                       f"{sum(z['st_virgula'] for z in lt)} | {sum(z['st_sedila'] for z in lt)} | "
                       f"{sum(z['aai'] for z in lt)} |")
    out += ["", f"Verificarea de mână a fiecărui verdict: `verificare_manuala_{faza}.csv` (L14)."]
    reper["sha256_rulari"] = {faza: _sha_jurnal(faza)}
    if faza == "minipilot":
        reper["sha256_rulari"]["pilot"] = _sha_jurnal("pilot")
    reper["celule"] = {f"{m}|{c}": v for (m, c), v in cel.items()}
    return out, reper


def semnale_plafon_podea(cel: dict, modele: list[str]) -> list[str]:
    """C11: semnale descriptive, pe fiecare comparatie si conditie; pragul pe modele se scaleaza cu N."""
    n = len(modele)
    k_min = math.ceil(5 * n / 7)
    out = ["", f"## Semnalele de plafon și de podea (descriptive, PROTOCOL 7.3; prag pe modele: {k_min} din {n})", ""]
    for c1, c2 in COMPARATII:
        plafon = [m for m in modele if all(cel.get((m, c), {}).get("n") and
                                           cel[(m, c)]["corect"] / cel[(m, c)]["n"] >= PRAG_PLAFON for c in (c1, c2))]
        out.append(f"- {c1}–{c2}: modele cu acuratețe ≥ {int(100 * PRAG_PLAFON)}% în ambele condiții: "
                   f"{', '.join(plafon) or 'niciunul'} ({len(plafon)} din {n})"
                   + (" — **semnal de plafon**" if len(plafon) >= k_min else ""))
    for c in C.CONDITII:
        podea = [m for m in modele if cel.get((m, c), {}).get("n") and
                 cel[(m, c)]["corect"] / cel[(m, c)]["n"] < PRAG_PODEA]
        out.append(f"- condiția {c}: modele sub {int(100 * PRAG_PODEA)}% (aproape de strategiile banale): "
                   f"{', '.join(podea) or 'niciunul'}")
    return out + [""]


def regula_model_mare(reper: dict) -> list[str]:
    r = reper["pe_model"].get(MODEL_MARE)
    out = ["## Regula de excludere pentru Gemma 4 26B-A4B (fixată pe 2 decembrie 2026)", ""]
    if not r:
        reper["excludere_26b"] = {"concluzie": "nedeterminat (fără rulări valide)"}
        return out + ["Modelul nu are rulări valide: concluzia este **nedeterminat**.", ""]

    def judeca(v, ok):
        return "nedeterminat" if v is None else ("în regulă" if ok(v) else "DEPĂȘIT")
    mem = judeca(r["memorie_max_pct"], lambda v: v <= PRAG_MEMORIE_PCT)
    vit = judeca(r["tokeni_s_medie"], lambda v: v >= PRAG_VITEZA_TOK_S)
    if "DEPĂȘIT" in (mem, vit):
        concl = "iese din E1"
    elif "nedeterminat" in (mem, vit):
        concl = "nedeterminat (lipsește o măsurare)"
    else:
        concl = "memoria și viteza în regulă; decizia finală după observația autorului despre disc"
    reper["excludere_26b"] = {"memorie": mem, "viteza": vit, "concluzie": concl}
    return out + [f"- memoria maximă: {_rot(r['memorie_max_pct'], 0)}% (prag {PRAG_MEMORIE_PCT}%) → {mem}",
                  f"- viteza medie: {_rot(r['tokeni_s_medie'])} tokeni/s (prag {PRAG_VITEZA_TOK_S}) → {vit}",
                  "- activitatea discului: observată de autor în Task Manager și consemnată în PROTOCOL, secțiunea 12.",
                  f"- concluzia automată (memorie și viteză): **{concl}**", ""]


def comparatie_minipilot(cel: dict, modele: list[str]) -> list[str]:
    """Codex 9: diferentele fata de pilot, cu numitorii ambelor faze; pragul de 15 pp marcat."""
    reper_pilot = C.REZULTATE / "pilot" / "reper.json"
    if not reper_pilot.exists():
        return ["## Diferențele față de pilot", "", "Lipsește reperul pilotului.", ""]
    pc = C.citeste_json(reper_pilot)["celule"]
    out = ["## Diferențele față de pilot (PROTOCOL 7.5; prag de „schimbare mare”: 15 pp)", "",
           "| Model | Cond. | acuratețe pilot | acuratețe mini-pilot | dif. (pp) | fără format pilot | "
           "fără format mini-pilot | dif. (pp) | schimbare mare |", "|---|---|---|---|---|---|---|---|---|"]
    mari = 0
    for m in modele:
        for c in C.CONDITII:
            p, q = pc.get(f"{m}|{c}"), cel.get((m, c))
            if not p or not q:
                out.append(f"| {m} | {c} | – | – | – | – | – | – | – |")
                continue
            da = _pct(q["corect"], q["n"]) - _pct(p["corect"], p["n"])
            df = _pct(q["fara_format"], q["n"]) - _pct(p["fara_format"], p["n"])
            mare = abs(da) >= PRAG_MINIPILOT_PP or abs(df) >= PRAG_MINIPILOT_PP
            mari += mare
            out.append(f"| {m} | {c} | {p['corect']}/{p['n']} | {q['corect']}/{q['n']} | {da:+.1f} | "
                       f"{p['fara_format']}/{p['n']} | {q['fara_format']}/{q['n']} | {df:+.1f} | "
                       f"{'**da**' if mare else 'nu'} |")
    return out + ["", f"Celule cu schimbare mare: {mari}.", ""]


def raport_repetabilitate() -> tuple[list[str], dict]:
    """Codex 1: concluzia pornind de la toate cererile planificate; P, r1, r2 cu acelasi prompt, seed si limita."""
    plan = C.citeste_json(C.cale_plan("repetabilitate"))
    rep = _valide(C.citeste_jsonl(C.cale_rulari("repetabilitate")))
    pilot = {(x["model"], x["sarcina"], x["conditie"]): x for x in _valide(C.citeste_jsonl(C.cale_rulari("pilot"))).values()}
    complet_rep, pb_rep = stare_jurnal("repetabilitate")
    complet_pil, pb_pil = stare_jurnal("pilot")
    lipsa, nepotrivite, diferente = [], [], []
    pe_model = defaultdict(lambda: {"cereri": 0, "texte_identice": 0, "litere_identice": 0})
    for b in plan["blocuri"]:
        for r in b["rulari"]:
            cheie = (b["model"], r["sarcina"], r["conditie"])
            x, p = rep.get(r["id"]), pilot.get(cheie)
            if x is None or p is None:
                lipsa.append(r["id"])
                continue
            if (p["seed"], p["sha256_prompt"], p["max_tokens"]) != (x["seed"], x["sha256_prompt"], x["max_tokens"]) \
                    or not p["sesiune"] < x["sesiune"]:        # sesiune ulterioara (ID-uri cu marca de timp)
                nepotrivite.append(r["id"])
                continue
            tp, t1, t2 = p["rezultat"]["raspuns"], x["rezultat"]["r1"]["raspuns"], x["rezultat"]["r2"]["raspuns"]
            litere = {p["evaluare"]["litera"], x["evaluare"]["r1"]["litera"], x["evaluare"]["r2"]["litera"]}
            v = pe_model[b["model"]]
            v["cereri"] += 1
            v["texte_identice"] += tp == t1 == t2
            v["litere_identice"] += len(litere) == 1
            if not tp == t1 == t2:
                diferente.append({"id": r["id"], "litere": sorted(map(str, litere)), "pilot": tp, "r1": t1, "r2": t2})
    total = sum(len(b["rulari"]) for b in plan["blocuri"])
    litere_dif = sum(v["cereri"] - v["litere_identice"] for v in pe_model.values())
    if not (complet_rep and complet_pil) or lipsa or nepotrivite:
        concluzie = "incomplet"
    elif not diferente:
        concluzie = "o rulare"
    elif litere_dif <= MAX_LITERE_DIFERITE:
        concluzie = "o rulare"           # variabilitatea masurata se declara ca limita
    else:
        concluzie = "doua rulari"
    rez = {"complet": complet_rep and complet_pil, "cereri_planificate": total, "lipsa": lipsa,
           "nepotrivite": nepotrivite, "texte_diferite": len(diferente), "litere_diferite": litere_dif,
           "concluzie": concluzie, "pe_model": dict(pe_model), "diferente": diferente,
           "sha256_rulari": {"pilot": _sha_jurnal("pilot"), "repetabilitate": _sha_jurnal("repetabilitate")}}
    out = ["# Repetabilitatea (PROTOCOL 7.2)", "",
           "Aceeași cerere, cu aceleași setări, același prompt și același seed: (P) în pilot; (r1) într-o sesiune "
           "ulterioară, după o cerere diferită; (r2) imediat după r1, în aceeași rulare.", "",
           "| Model | cereri | P = r1 = r2 (text) | aceeași literă în toate |", "|---|---|---|---|"]
    for b in plan["blocuri"]:
        v = pe_model.get(b["model"], {"cereri": 0, "texte_identice": 0, "litere_identice": 0})
        out.append(f"| {b['model']} | {v['cereri']} | {v['texte_identice']} | {v['litere_identice']} |")
    out += ["", f"Cereri planificate: {total}; lipsă sau invalide: {len(lipsa)}; nepotrivite (prompt, seed, limită "
                f"sau ordine): {len(nepotrivite)}; cu texte diferite: {len(diferente)}; cu litere diferite: "
                f"{litere_dif} (prag: {MAX_LITERE_DIFERITE}).", "",
            f"**Concluzia (regula din PROTOCOL 7.2): {concluzie}.**"]
    if concluzie == "incomplet":
        out += ["", "Motive: " + "; ".join(pb_rep + pb_pil + (["cereri lipsă"] if lipsa else []) +
                                            (["cereri nepotrivite"] if nepotrivite else []))]
    return out, rez


def scrie_csv(faza: str) -> None:
    d = C.REZULTATE / faza
    d.mkdir(parents=True, exist_ok=True)
    sarcini = C.incarca_sarcini(C.citeste_json(C.cale_plan(faza))["set_sarcini"])
    randuri = []
    for x in _valide(C.citeste_jsonl(C.cale_rulari(faza))).values():
        for et, ra, ea in verifica.apeluri(faza, x["rezultat"], x["evaluare"]):
            randuri.append([x["id_rulare"] + et.strip().replace("(", "-").replace(")", ""), x["model"],
                            x["conditie"], x["sarcina"], sarcini[x["sarcina"]]["corect"], ea["litera"] or "",
                            ea["categorie"], ea["limba"]["clasa"],
                            C.sha256_bytes(ra["raspuns"].encode("utf-8")), ra["raspuns"]])
    with (d / f"verdicte_{faza}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "model", "conditie", "sarcina", "litera_corecta", "litera_extrasa", "categorie", "limba",
                    "sha256_raspuns", "raspuns"])
        w.writerows(randuri)
    manual = d / f"verificare_manuala_{faza}.csv"
    if not manual.exists():                                                                       # Codex 10
        with manual.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "sha256_raspuns", "verdict_oracol_corect (da/nu)", "observatie"])
            for rnd in randuri:
                w.writerow([rnd[0], rnd[8], "", ""])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--faza", choices=("pilot", "repetabilitate", "minipilot"), required=True)
    a = ap.parse_args()
    with C.Rezervare(f"raport {a.faza}") as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        if a.faza == "repetabilitate":
            linii, decizie = raport_repetabilitate()
            cale = C.REZULTATE / "repetabilitate" / "repetabilitate.json"
        else:
            linii, decizie = raport_faza(a.faza)
            cale = C.REZULTATE / a.faza / "reper.json"
        scrie_csv(a.faza)
        if decizie["complet"]:
            C.scrie_json(cale, decizie)
        p = C.REZULTATE / a.faza / f"raport_{a.faza}.md"
        C.scrie_atomic(p, "\n".join(linii) + "\n")
        print("\n".join(linii))
        print(f"\nScris: {p.relative_to(C.ROOT)}" + (f" și {cale.name}" if decizie["complet"] else
                                                     " (intermediar, fără fișier decizional)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
