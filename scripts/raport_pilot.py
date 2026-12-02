"""Raportul pilotului, al mini-pilotului si al testului de repetabilitate (PROTOCOL 7). Datele nu intra in analiza.

python scripts/raport_pilot.py --faza pilot
python scripts/raport_pilot.py --faza repetabilitate
python scripts/raport_pilot.py --faza minipilot

Scrie in rezultate/<faza>/:
- raport_<faza>.md - tipurile de esec pe model si conditie (L11), rasp. trunchiate (L22), cel mai lung raspuns,
  durata, viteza, memoria, limba raspunsului si literele ș/ț; pentru pilot: criteriul de plafon si regula de
  excludere a modelului Gemma 4 26B-A4B; pentru repetabilitate: textele identice sau nu;
- verdicte_<faza>.csv - fiecare raspuns cu verdictul oracolului, pentru verificarea de mana (L14);
- reper.json (doar pilot) - limita de tokeni recomandata si masuratorile folosite la decizii.
"""
from __future__ import annotations

import argparse
import csv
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
PRAG_PLAFON = 0.95                  # criteriul de plafon (PROTOCOL 7.3)


def _valide(rulari: list[dict]) -> list[dict]:
    # ultima incercare valida pentru fiecare id
    out = {}
    for x in rulari:
        if x["stare"] == "VALIDA":
            out[x["id_rulare"]] = x
    return list(out.values())


def _viteza(x: dict) -> float | None:
    st = (x.get("rezultat") or {}).get("stats") or {}
    v = st.get("tokens_per_second")
    return float(v) if isinstance(v, (int, float)) else None


def _ttft(x: dict) -> float | None:
    st = (x.get("rezultat") or {}).get("stats") or {}
    v = st.get("time_to_first_token")
    return float(v) if isinstance(v, (int, float)) else None


def _mem(x: dict) -> int | None:
    r = x.get("rezultat") or {}
    vals = [m.get("incarcare_pct") for m in (r.get("memorie_inainte"), r.get("memorie_dupa")) if isinstance(m, dict)]
    return max(vals) if vals else None


def _rot(x, z=1):
    return "–" if x is None else f"{x:.{z}f}"


def raport_pilot(faza: str) -> list[str]:
    rulari = C.citeste_jsonl(C.cale_rulari(faza))
    val = _valide(rulari)
    st = verifica.stare_plan(faza, rulari)
    out = [f"# Raportul fazei `{faza}`", "",
           f"Rulari valide: {len(val)}; stare plan: {dict(Counter(st.values()))}.",
           f"Erori de infrastructura (toate incercarile): {sum(1 for x in rulari if x['stare'] == 'INVALIDA')}.", ""]
    eroare = Counter((x["detalii_eroare"] or {}).get("etapa") for x in rulari if x["stare"] == "INVALIDA")
    if eroare:
        out += ["Etapele erorilor: " + ", ".join(f"{k}: {v}" for k, v in eroare.items()), ""]

    out += ["## Tipurile de rezultat pe model și condiție (L11, L22)", "",
            "| Model | Cond. | n | corect | greșit | fără format | trunchiat (fără literă) | trunchiat (total) | "
            "acuratețe |", "|---|---|---|---|---|---|---|---|---|"]
    pe = defaultdict(list)
    for x in val:
        pe[(x["model"], x["conditie"])].append(x)
    acur = {}
    for m in C.MODELE:
        for c in C.CONDITII:
            xs = pe.get((m, c), [])
            k = Counter(x["evaluare"]["categorie"] for x in xs)
            tr = sum(1 for x in xs if x["evaluare"]["trunchiat"])
            a = k["corect"] / len(xs) if xs else None
            acur[(m, c)] = a
            out.append(f"| {m} | {c} | {len(xs)} | {k['corect']} | {k['gresit']} | {k['fara_format']} | "
                       f"{k['trunchiat']} | {tr} | {_rot(None if a is None else 100 * a, 0)}% |")

    out += ["", "## Lungime, durată, viteză, memorie", "",
            "| Model | tokeni completare max | caractere max | durată medie (s) | durată max (s) | "
            "tokeni/s (medie) | până la primul token (s, medie) | memorie max (%) |", "|---|---|---|---|---|---|---|---|"]
    reper = {"faza": faza, "pe_model": {}}
    for m in C.MODELE:
        xs = [x for x in val if x["model"] == m]
        if not xs:
            out.append(f"| {m} | – | – | – | – | – | – | – |")
            continue
        tc = [x["rezultat"]["tokeni_completare"] or 0 for x in xs]
        lung = max(xs, key=lambda x: len(x["rezultat"]["raspuns"]))
        dur = [x["rezultat"]["durata_s"] for x in xs]
        vit = [v for v in map(_viteza, xs) if v is not None]
        tt = [v for v in map(_ttft, xs) if v is not None]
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
    reper.update({"tokeni_completare_max": tmax, "max_tokens_folosit": lmstudio.MAX_TOKENS,
                  "max_tokens_recomandat": recomandat})
    out += ["", f"Cel mai lung răspuns: {tmax} tokeni. Limita folosită: {lmstudio.MAX_TOKENS}. Limita recomandată "
                f"pentru rularea principală (cel puțin dublul, rotunjit în sus la 50, minimum limita actuală; L22): "
                f"**{recomandat}**.", ""]

    # tokeni prompt pe conditie (Q20) si estimarea rularii principale
    out += ["## Tokenii promptului pe condiție (Q20, descriptiv)", "", "| Model | A | B | C | A/C | B/C |",
            "|---|---|---|---|---|---|"]
    for m in C.MODELE:
        med = {}
        for c in C.CONDITII:
            v = [x["rezultat"]["tokeni_prompt"] for x in pe.get((m, c), []) if x["rezultat"]["tokeni_prompt"]]
            med[c] = statistics.mean(v) if v else None
        rap = lambda a, b: None if not a or not b else a / b  # noqa: E731
        out.append(f"| {m} | {_rot(med['A'], 0)} | {_rot(med['B'], 0)} | {_rot(med['C'], 0)} | "
                   f"{_rot(rap(med['A'], med['C']), 2)} | {_rot(rap(med['B'], med['C']), 2)} |")

    if faza == "pilot":
        n_principal = len(C.incarca_sarcini("principal")) * len(C.CONDITII)
        ore = sum(r["durata_medie_s"] * n_principal for r in reper["pe_model"].values()) / 3600
        reper["ore_estimate_principal"] = ore
        out += ["", f"Estimarea rulării principale ({n_principal} de rulări pe model, din durata medie a pilotului): "
                    f"**{ore:.1f} ore** pentru modelele de mai sus.", ""]

        # regula de excludere Gemma 4 26B-A4B (fixata inainte de pornire)
        r = reper["pe_model"].get(MODEL_MARE)
        out += ["## Regula de excludere pentru Gemma 4 26B-A4B (fixată pe 2 decembrie 2026)", ""]
        if r:
            mem_ok = r["memorie_max_pct"] is None or r["memorie_max_pct"] <= PRAG_MEMORIE_PCT
            vit_ok = r["tokeni_s_medie"] is None or r["tokeni_s_medie"] >= PRAG_VITEZA_TOK_S
            reper["excludere_26b"] = {"memorie_ok": mem_ok, "viteza_ok": vit_ok,
                                      "memorie_masurata": r["memorie_max_pct"] is not None}
            out += [f"- memoria maximă: {_rot(r['memorie_max_pct'], 0)}% (prag {PRAG_MEMORIE_PCT}%) → "
                    f"{'în regulă' if mem_ok else 'DEPĂȘIT'}"
                    + ("" if r["memorie_max_pct"] is not None else " (nemăsurată: nu rulează pe Windows)"),
                    f"- viteza medie: {_rot(r['tokeni_s_medie'])} tokeni/s (prag {PRAG_VITEZA_TOK_S}) → "
                    f"{'în regulă' if vit_ok else 'SUB PRAG'}",
                    "- activitatea discului: se verifică de autor în Task Manager și se consemnează în raport.",
                    f"- concluzie automată: {'rămâne în E1' if mem_ok and vit_ok else 'IESE din E1 (E1 continuă cu 6 modele)'}"
                    , ""]
        else:
            out += ["Modelul nu are rulări valide în pilot.", ""]

        # criteriul de plafon
        out += ["## Criteriul de plafon (PROTOCOL 7.3)", ""]
        plafon = [m for m in C.MODELE if all(acur.get((m, c)) is not None and acur[(m, c)] >= PRAG_PLAFON
                                             for c in ("A", "B"))]
        out += [f"Modele cu acuratețe ≥ {int(100 * PRAG_PLAFON)}% atât în A, cât și în B: "
                f"{', '.join(plafon) if plafon else 'niciunul'} (din {len(C.MODELE)}).", ""]
        reper["modele_la_plafon"] = plafon

    # limba si literele (descriptiv)
    out += ["## Limba răspunsului și literele ș/ț (Q24, Q25, descriptiv)", "",
            "| Model | Cond. | română | engleză | amestec | nedeterminat | ș/ț cu virgulă | ş/ţ cu sedilă | ă/â/î |",
            "|---|---|---|---|---|---|---|---|---|"]
    for m in C.MODELE:
        for c in C.CONDITII:
            xs = pe.get((m, c), [])
            k = Counter(x["evaluare"]["limba"]["clasa"] for x in xs)
            lt = [x["evaluare"]["litere"] for x in xs]
            out.append(f"| {m} | {c} | {k['romana']} | {k['engleza']} | {k['amestec']} | {k['nedeterminat']} | "
                       f"{sum(z['st_virgula'] for z in lt)} | {sum(z['st_sedila'] for z in lt)} | "
                       f"{sum(z['aai'] for z in lt)} |")
    out += ["", "Fiecare verdict al oracolului se verifică de mână în `verdicte_" + faza + ".csv` (L14)."]
    if faza == "pilot":
        C.scrie_json(C.REZULTATE / faza / "reper.json", reper)
    return out


def raport_repetabilitate() -> list[str]:
    pilot = {(x["model"], x["sarcina"], x["conditie"]): x for x in _valide(C.citeste_jsonl(C.cale_rulari("pilot")))}
    rep = _valide(C.citeste_jsonl(C.cale_rulari("repetabilitate")))
    pe = defaultdict(dict)
    for x in rep:
        pe[(x["model"], x["sarcina"], x["conditie"])][x["trecere"]] = x
    out = ["# Repetabilitatea (PROTOCOL 7.2)", "",
           "Aceeași cerere, cu aceleași setări și același seed: (P) în pilot, după încărcarea modelului; (r1) într-o "
           "sesiune ulterioară, după o cerere diferită; (r2) imediat după r1, cu promptul întreg în memoria de prompt.",
           "", "| Model | perechi complete | P = r1 | r1 = r2 | P = r1 = r2 | r2 imediat după r1 | aceeași literă în toate |",
           "|---|---|---|---|---|---|---|"]
    rez = {"pe_model": {}, "diferente": []}
    for m in C.MODELE:
        chei = [k for k in pe if k[0] == m and 1 in pe[k] and 2 in pe[k] and k in pilot]
        p_r1 = r1_r2 = toate = imediat = litera = 0
        for k in chei:
            tp, t1, t2 = (pilot[k]["rezultat"]["raspuns"], pe[k][1]["rezultat"]["raspuns"],
                          pe[k][2]["rezultat"]["raspuns"])
            p_r1 += tp == t1
            r1_r2 += t1 == t2
            toate += tp == t1 == t2
            imediat += pe[k][2]["precedent"] == pe[k][1]["id_rulare"] and pe[k][2]["sesiune"] == pe[k][1]["sesiune"]
            litera += len({pilot[k]["evaluare"]["litera"], pe[k][1]["evaluare"]["litera"],
                           pe[k][2]["evaluare"]["litera"]}) == 1
            if not tp == t1 == t2:
                rez["diferente"].append({"cheie": list(k), "pilot": tp, "r1": t1, "r2": t2})
        rez["pe_model"][m] = {"perechi": len(chei), "p_r1": p_r1, "r1_r2": r1_r2, "toate": toate,
                              "r2_imediat": imediat, "aceeasi_litera": litera}
        out.append(f"| {m} | {len(chei)} | {p_r1} | {r1_r2} | {toate} | {imediat} | {litera} |")
    total = sum(v["perechi"] for v in rez["pe_model"].values())
    identice = sum(v["toate"] for v in rez["pe_model"].values())
    rez["concluzie"] = "identice" if total and identice == total else "diferite"
    out += ["", f"Texte identice în toate trei: {identice} din {total}. "
                f"{'Regula din protocol: o rulare pe sarcină.' if rez['concluzie'] == 'identice' else 'Regula din protocol: textele diferă, se aplică prevederea pentru repetări (PROTOCOL 7.2).'}",
            "", "Diferențele (dacă există) sunt în `repetabilitate.json`."]
    C.scrie_json(C.REZULTATE / "repetabilitate" / "repetabilitate.json", rez)
    return out


def scrie_csv(faza: str) -> None:
    p = C.REZULTATE / faza / f"verdicte_{faza}.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    sarcini = C.incarca_sarcini(C.citeste_json(C.cale_plan(faza))["set_sarcini"])
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id_rulare", "model", "conditie", "sarcina", "litera_corecta", "litera_extrasa", "categorie",
                    "limba", "verificat_de_mana (da/nu)", "observatie", "raspuns"])
        for x in _valide(C.citeste_jsonl(C.cale_rulari(faza))):
            ev = x["evaluare"]
            w.writerow([x["id_rulare"], x["model"], x["conditie"], x["sarcina"], sarcini[x["sarcina"]]["corect"],
                        ev["litera"] or "", ev["categorie"], ev["limba"]["clasa"], "", "", x["rezultat"]["raspuns"]])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--faza", choices=("pilot", "repetabilitate", "minipilot"), required=True)
    a = ap.parse_args()
    with C.Rezervare(f"raport {a.faza}") as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        ok, probleme, numar = verifica.integritate(a.faza)
        if not ok:
            print("OPRIT: probleme de integritate:\n  " + "\n  ".join(probleme))
            return 1
        linii = raport_repetabilitate() if a.faza == "repetabilitate" else raport_pilot(a.faza)
        scrie_csv(a.faza)
        p = C.REZULTATE / a.faza / f"raport_{a.faza}.md"
        C.scrie_atomic(p, "\n".join(linii) + "\n")
        print("\n".join(linii))
        print(f"\nScris: {p.relative_to(C.ROOT)} si verdicte_{a.faza}.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
