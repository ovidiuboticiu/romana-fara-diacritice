"""Cifrele raportului care nu sunt in rezultatele analizei (calculate din jurnalele finale): fluxul rularilor, sesiunile, duratele,
rezultatele pe sablon si conditie (Anexa B), tokenii si vitezele pe conditie.

python exploratoriu/cifre_raport.py

Descriptiv; citeste doar materialul inghetat si jurnalele finale. Scrie rezultate/principal/cifre_raport.json
si rezultate/principal/anexa_b_sabloane.md.
"""
from __future__ import annotations

import collections
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import comun as C  # noqa: E402


def _t(s: str) -> datetime:
    return datetime.fromisoformat(s)


def plan_modele(plan) -> list[str]:
    return [b["model"] for b in plan["blocuri"]]


def main() -> int:
    linii = [json.loads(l) for l in open(C.DATA / "rulari_principal.jsonl", encoding="utf-8") if l.strip()]
    sesiuni = [json.loads(l) for l in open(C.DATA / "sesiuni.jsonl", encoding="utf-8") if l.strip()]
    sarcini = C.incarca_sarcini("principal")
    plan = C.citeste_json(C.cale_plan("principal"))
    planificate = sum(len(b["rulari"]) for b in plan["blocuri"])

    stari = collections.Counter(x["stare"] for x in linii)
    invalide = [x for x in linii if x["stare"] != "VALIDA"]
    valide = {x["id_rulare"]: x for x in linii if x["stare"] == "VALIDA"}
    cauze = collections.Counter((x["detalii_eroare"] or {}).get("corp_http") or (x["detalii_eroare"] or {}).get("mesaj")
                                for x in invalide)

    # sesiunile principale si duratele pe model
    sp = [s for s in sesiuni if s.get("faza") == "principal"]
    por = {s["sesiune"]: s for s in sp if s["tip"] == "pornire"}
    inc = {s["sesiune"]: s for s in sp if s["tip"] == "inchidere"}
    pe_model = collections.defaultdict(list)
    for x in valide.values():
        pe_model[x["model"]].append(x)
    durate = {}
    for m, xs in pe_model.items():
        t = sorted(_t(x["ora_utc"]) for x in xs)
        durate[m] = {
            "prima_utc": t[0].isoformat(), "ultima_utc": t[-1].isoformat(),
            "ore_ceas": round((t[-1] - t[0]).total_seconds() / 3600, 2),
            "ore_suma_apeluri": round(sum(x["rezultat"]["durata_s"] for x in xs) / 3600, 2),
            "durata_medie_s": round(statistics.mean(x["rezultat"]["durata_s"] for x in xs), 1),
            "memorie_max_pct": max(x["rezultat"]["memorie_dupa"]["incarcare_pct"] for x in xs),
            "runtime": sorted({x["rezultat"]["runtime"]["version"] for x in xs}),
            "oprite_la_limita": sum(x["rezultat"]["finish_reason"] == "length" for x in xs),
            "tokeni_max": max(x["rezultat"]["tokeni_completare"] for x in xs),
        }

    # pe conditie, toate modelele
    pe_cond = {}
    for c in C.CONDITII:
        xs = [x for x in valide.values() if x["conditie"] == c]
        pe_cond[c] = {
            "n": len(xs),
            "acuratete_pct": round(100 * sum(x["evaluare"]["corect"] for x in xs) / len(xs), 2),
            "tokeni_prompt_medie": round(statistics.mean(x["rezultat"]["tokeni_prompt"] for x in xs), 1),
            "tokeni_raspuns_medie": round(statistics.mean(x["rezultat"]["tokeni_completare"] for x in xs), 1),
            "durata_medie_s": round(statistics.mean(x["rezultat"]["durata_s"] for x in xs), 2),
        }

    # pe sablon si conditie (Anexa B)
    tab = collections.defaultdict(lambda: [0, 0])
    for x in valide.values():
        s = sarcini[x["sarcina"]]
        k = (s["sablon"], s["tip"], x["conditie"])
        tab[k][0] += x["evaluare"]["corect"]
        tab[k][1] += 1
    sabl = sorted({(k[0], k[1]) for k in tab}, key=lambda z: (z[1], z[0]))
    randuri = ["| Șablon | Tip | A | B | C | A − B (pp) | A − C (pp) |", "|---|---|---|---|---|---|---|"]
    tipuri = {"calcul": "calcul", "extragere": "extragere", "intelegere": "înțelegere"}
    for sab, tip in sabl:
        p = {c: 100 * tab[(sab, tip, c)][0] / tab[(sab, tip, c)][1] for c in C.CONDITII}
        n = tab[(sab, tip, "A")][1]
        randuri.append(f"| {sab} | {tipuri[tip]} | {p['A']:.0f}% | {p['B']:.0f}% | {p['C']:.0f}% | "
                       f"{p['A'] - p['B']:+.1f} | {p['A'] - p['C']:+.1f} |".replace(".", ","))
    (C.REZULTATE / "principal" / "anexa_b_sabloane.md").write_text(
        f"Acuratețea pe șablon și condiție, cumulată pe cele 6 modele ({n} răspunsuri pe celulă).\n\n"
        + "\n".join(randuri) + "\n", encoding="utf-8")

    # rezultatul fiecarei sarcini, pe model si conditie (1 = litera corecta)
    import csv
    with open(C.REZULTATE / "principal" / "rezultate_pe_sarcina.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sarcina", "sablon", "tip", "model", "A", "B", "C"])
        for sid in sorted(sarcini):
            s_ = sarcini[sid]
            for m in plan_modele(plan):
                w.writerow([sid, s_["sablon"], s_["tip"], m] +
                           [int(valide[f"principal-{m}-{sid}-{c}"]["evaluare"]["corect"]) for c in C.CONDITII])
    ttft = {c: round(statistics.mean(x["rezultat"]["stats"]["time_to_first_token"] for x in valide.values()
                                     if x["conditie"] == c), 3) for c in C.CONDITII}

    iesire = {
        "rulari_planificate": planificate, "linii_jurnal": len(linii), "stari": dict(stari),
        "invalide": [{"id": x["id_rulare"], "ora_utc": x["ora_utc"], "cauza": (x["detalii_eroare"] or {}).get("corp_http")}
                     for x in invalide],
        "cauze_invalide": {str(k): v for k, v in cauze.items()},
        "valide_unice": len(valide),
        "sesiuni_principale": [{"sesiune": k, "pornire_utc": por[k].get("ora_utc"),
                                "inchidere_utc": inc.get(k, {}).get("ora_utc"),
                                "oprire": inc.get(k, {}).get("oprire"),
                                "integritate_ok": inc.get(k, {}).get("integritate_ok")} for k in por],
        "pe_model": durate, "pe_conditie": pe_cond, "timp_primul_token_s": ttft,
        "ore_suma_apeluri_total": round(sum(d["ore_suma_apeluri"] for d in durate.values()), 2),
        "ore_ceas_total": round(sum(d["ore_ceas"] for d in durate.values()), 2),
    }
    C.scrie_json(C.REZULTATE / "principal" / "cifre_raport.json", iesire)
    print(json.dumps(iesire, ensure_ascii=False, indent=1)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
