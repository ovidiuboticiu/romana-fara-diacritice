"""Analiza (PROTOCOL 6). Scrisa inainte de rulare, inghetata si executata O SINGURA DATA.

python scripts/analiza.py

Refuza daca: fisierele difera de SHA256SUMS (L09); jurnalul nu coincide cu ultima sesiune inchisa; integritatea
nu trece; planul principal nu este incheiat; analiza a fost deja publicata (rezultate/principal/rezultate.json).

Scrie rezultate/principal/rezultate.json, rezumat.md si esantion_validare.csv (validarea umana, PROTOCOL 9.1).
"""
from __future__ import annotations

import csv
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import statistica as ST  # noqa: E402
import verifica  # noqa: E402

FAZA = "principal"
COMPARATII = (("A", "B", "principala (Q01): cu diacritice − fără diacritice",
               {"prima conditie mai buna": "lipsa diacriticelor strică", "a doua conditie mai buna":
                "fără diacritice e mai bine", "practic echivalente": "diacriticele nu contează (practic echivalente)"}),
              ("A", "C", "secundară confirmatorie (Q02): română cu diacritice − engleză",
               {"prima conditie mai buna": "româna e mai bună", "a doua conditie mai buna": "engleza e mai bună",
                "practic echivalente": "româna și engleza sunt practic echivalente"}))
PRAG_AFECTAT = 0.05
ESANTION_PE_CELULA = 5
SEED_ESANTION = 20261204


def _ultime_valide(rulari: list[dict]) -> dict[str, dict]:
    return {x["id_rulare"]: x for x in rulari if x["stare"] == "VALIDA"}


def perechi(valide: dict[str, dict], c1: str, c2: str) -> tuple[dict, int]:
    """perechi[model][sablon] = [(corect_c1, corect_c2)] pe sarcinile valide in ambele conditii (regula de
    excludere: o sarcina fara rulare valida intr-una dintre conditii iese din comparatie, pentru acel model)."""
    pe = defaultdict(dict)
    for x in valide.values():
        pe[(x["model"], x["sarcina"])][x["conditie"]] = x
    out: dict = {m: defaultdict(list) for m in C.MODELE}
    excluse = 0
    for (m, _), d in pe.items():
        if c1 in d and c2 in d:
            out[m][d[c1]["sablon"]].append((int(d[c1]["evaluare"]["corect"]), int(d[c2]["evaluare"]["corect"])))
        else:
            excluse += 1
    return {m: dict(v) for m, v in out.items()}, excluse


def descriptive(valide: dict[str, dict]) -> dict:
    pe = defaultdict(list)
    for x in valide.values():
        pe[(x["model"], x["conditie"])].append(x)
    tab = {}
    for (m, c), xs in sorted(pe.items()):
        k = Counter(x["evaluare"]["categorie"] for x in xs)
        r = [x["rezultat"] for x in xs]
        vit = [z["stats"]["tokens_per_second"] for z in r if isinstance(z.get("stats"), dict)
               and isinstance(z["stats"].get("tokens_per_second"), (int, float))]
        lt = [x["evaluare"]["litere"] for x in xs]
        tab[f"{m}|{c}"] = {
            "n": len(xs), "categorii": dict(k), "acuratete_pct": 100 * k["corect"] / len(xs),
            "trunchiate_total": sum(1 for x in xs if x["evaluare"]["trunchiat"]),
            "tokeni_prompt_medie": statistics.mean(z["tokeni_prompt"] for z in r if z["tokeni_prompt"] is not None),
            "tokeni_completare_medie": statistics.mean(z["tokeni_completare"] or 0 for z in r),
            "durata_medie_s": statistics.mean(z["durata_s"] for z in r),
            "tokeni_s_medie": statistics.mean(vit) if vit else None,
            "limba": dict(Counter(x["evaluare"]["limba"]["clasa"] for x in xs)),
            "raspunsuri_cu_sedila": sum(1 for z in lt if z["st_sedila"] > 0),
            "raspunsuri_cu_virgula": sum(1 for z in lt if z["st_virgula"] > 0),
            "raspunsuri_cu_diacritice": sum(1 for z in lt if z["st_virgula"] + z["st_sedila"] + z["aai"] > 0)}
    return tab


def analiza() -> int:
    probleme = verifica.verifica_sums()
    if probleme:
        print("OPRIT: fisierele difera de versiunea inghetata:\n  " + "\n  ".join(probleme))
        return 2
    if (C.REZULTATE / FAZA / "rezultate.json").exists():
        print("OPRIT: analiza a fost deja executata; se executa o singura data.")
        return 2
    octeti = C.cale_rulari(FAZA).read_bytes() if C.cale_rulari(FAZA).exists() else b""
    pc = verifica.verifica_checkpoint(FAZA, exact=True, octeti=octeti)
    if pc:
        print("OPRIT: " + "; ".join(pc))
        return 2
    ok, probleme, numar = verifica.integritate(FAZA, octeti)
    if not ok:
        print("OPRIT: probleme de integritate:\n  " + "\n  ".join(probleme))
        return 1
    rulari = C.jsonl_din_octeti(octeti)
    st = verifica.stare_plan(FAZA, rulari)
    if not verifica.plan_incheiat(st):
        print(f"OPRIT: planul principal nu este incheiat: {numar}")
        return 2
    valide = _ultime_valide(rulari)
    invalide_def = sum(1 for v in st.values() if v == "invalida_definitiv")
    afectat = invalide_def / len(st) > PRAG_AFECTAT

    rez = {"sha256_manifest": verifica.sha_manifest(), "sha256_rulari": C.sha256_bytes(octeti),
           "rulari_plan": len(st), "invalide_definitiv": invalide_def, "afectat_de_infrastructura": afectat,
           "prag_pp": ST.PRAG_PP, "bootstrap": {"b": ST.B_BOOTSTRAP, "seed": ST.SEED_BOOTSTRAP, "unitate": "sablon"},
           "comparatii": {}}
    linii = ["# Rezultatele rulării principale", "",
             f"Rulări în plan: {len(st)}; invalide definitiv: {invalide_def}"
             + (" — **rezultat afectat de infrastructură (peste 5%)**" if afectat else "") + ".", "",
             f"Prag de relevanță practică: ±{ST.PRAG_PP:g} pp. Interval: percentile 95%, bootstrap pe șabloane "
             f"({ST.B_BOOTSTRAP} eșantioane).", ""]
    for c1, c2, nume, etichete in COMPARATII:
        pr, excluse = perechi(valide, c1, c2)
        r = ST.bootstrap(ST.diferente_pe_sablon(pr))
        v = ST.verdict(r["estimare"], r["ic95"])
        bloc = {"descriere": nume, "estimare_pp": r["estimare"], "ic95_pp": r["ic95"], "verdict": v,
                "verdict_text": etichete.get(v, v), "perechi_excluse": excluse,
                "pe_model_descriptiv": {}}
        linii += [f"## Comparația {nume}", "",
                  f"**Verdict comun (media pe {len(C.MODELE)} modele): {etichete.get(v, v)}** — diferența "
                  f"{r['estimare']:+.1f} pp, IC95% [{r['ic95'][0]:+.1f}; {r['ic95'][1]:+.1f}].", "",
                  "Pe model (descriptiv, fără corecție pentru comparații multiple):", "",
                  "| Model | perechi | discordante | diferența (pp) | IC95% | verdict descriptiv |", "|---|---|---|---|---|---|"]
        for m in C.MODELE:
            pm = r["pe_model"][m]
            n = sum(len(t) for t in pr[m].values())
            disc = sum(1 for t in pr[m].values() for x, y in t if x != y)
            vm = ST.verdict(pm["estimare"], pm["ic95"])
            bloc["pe_model_descriptiv"][m] = {**pm, "perechi": n, "discordante": disc, "verdict": vm}
            ic = "–" if pm["ic95"] is None else f"[{pm['ic95'][0]:+.1f}; {pm['ic95'][1]:+.1f}]"
            est = "–" if pm["estimare"] is None else f"{pm['estimare']:+.1f}"
            linii.append(f"| {m} | {n} | {disc} | {est} | {ic} | {etichete.get(vm, vm)} |")
        # exploratoriu: pe tip de sarcina
        bloc["exploratoriu_pe_tip"] = {}
        for tip in ("calcul", "extragere", "intelegere"):
            sab = {s["sablon"] for s in C.incarca_sarcini(FAZA).values() if s["tip"] == tip}
            sub = {m: {t: v for t, v in d.items() if t in sab} for m, d in pr.items()}
            e, _ = ST.estimare(ST.diferente_pe_sablon(sub), sorted(sab))
            bloc["exploratoriu_pe_tip"][tip] = e
        linii += ["", "Exploratoriu, pe tip de sarcină (fără interval): " +
                  "; ".join(f"{t} {e:+.1f} pp" for t, e in bloc["exploratoriu_pe_tip"].items() if e is not None), ""]
        rez["comparatii"][f"{c1}-{c2}"] = bloc

    rez["descriptive"] = descriptive(valide)
    linii += ["## Descriptive (Q20, Q24, Q25)", "",
              "| Model | Cond. | acuratețe | fără format | trunchiate | tokeni prompt | tokeni/s | română | engleză | "
              "amestec | cu sedilă | cu diacritice |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for cheie, d in rez["descriptive"].items():
        m, c = cheie.split("|")
        linii.append(f"| {m} | {c} | {d['acuratete_pct']:.1f}% | {d['categorii'].get('fara_format', 0)} | "
                     f"{d['trunchiate_total']} | {d['tokeni_prompt_medie']:.0f} | "
                     f"{'–' if d['tokeni_s_medie'] is None else f'{d['tokeni_s_medie']:.1f}'} | "
                     f"{d['limba'].get('romana', 0)} | {d['limba'].get('engleza', 0)} | {d['limba'].get('amestec', 0)} | "
                     f"{d['raspunsuri_cu_sedila']} | {d['raspunsuri_cu_diacritice']} |")

    # esantionul pentru validarea umana (PROTOCOL 9.1)
    rng = random.Random(SEED_ESANTION)
    sarcini = C.incarca_sarcini(FAZA)
    pe_celula = defaultdict(list)
    for x in valide.values():
        pe_celula[(x["model"], x["conditie"])].append(x)
    p = C.REZULTATE / FAZA / "esantion_validare.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id_rulare", "model", "conditie", "litera_corecta", "litera_extrasa", "categorie", "limba",
                    "acord_cu_oracolul (da/nu)", "observatie", "raspuns"])
        for cheie in sorted(pe_celula):
            xs = sorted(pe_celula[cheie], key=lambda x: x["id_rulare"])
            for x in rng.sample(xs, min(ESANTION_PE_CELULA, len(xs))):
                ev = x["evaluare"]
                w.writerow([x["id_rulare"], x["model"], x["conditie"], sarcini[x["sarcina"]]["corect"],
                            ev["litera"] or "", ev["categorie"], ev["limba"]["clasa"], "", "",
                            x["rezultat"]["raspuns"]])

    C.scrie_json(C.REZULTATE / FAZA / "rezultate.json", rez)
    C.scrie_atomic(C.REZULTATE / FAZA / "rezumat.md", "\n".join(linii) + "\n")
    print("\n".join(linii))
    return 0


def main() -> int:
    with C.Rezervare("analiza") as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return analiza()


if __name__ == "__main__":
    sys.exit(main())
