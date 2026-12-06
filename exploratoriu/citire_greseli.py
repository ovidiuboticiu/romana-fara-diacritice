"""Perechile discordante A-B pentru citirea greselilor (analiza exploratorie, raport/plan_citire_greseli.md).

python exploratoriu/citire_greseli.py

Scris dupa analiza, in afara manifestului inghetat (scripts/SHA256SUMS); nu intra in verdict. Citeste doar rularile valide din rularea principala si scrie
rezultate/principal/citire_greseli.csv: cate un rand pe pereche discordanta (aceeasi sarcina, corecta intr-o
conditie, gresita sau fara format in cealalta), cu ambele raspunsuri si mesajul din conditia gresita.
Coloanele categorie_claude, motiv_claude si categorie_autor se completeaza la citire.
"""
from __future__ import annotations

import csv
import json
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import comun as C  # noqa: E402

LIMITA = 300
SEED = 20261205


def main() -> int:
    sarcini = C.incarca_sarcini("principal")
    valide: dict[tuple[str, str, str], dict] = {}
    with open(C.DATA / "rulari_principal.jsonl", encoding="utf-8") as f:
        for linie in f:
            if not linie.strip():
                continue
            x = json.loads(linie)
            if x["stare"] == "VALIDA":
                valide[(x["model"], x["sarcina"], x["conditie"])] = x
    randuri = []
    for (model, sarcina, cond), a in sorted(valide.items()):
        if cond != "A" or (model, sarcina, "B") not in valide:
            continue
        b = valide[(model, sarcina, "B")]
        ca, cb = a["evaluare"]["corect"], b["evaluare"]["corect"]
        if ca == cb:
            continue
        gresit, corect = (b, a) if ca else (a, b)
        randuri.append({
            "model": model, "sarcina": sarcina, "sablon": a["sablon"], "tip": a["tip"],
            "directie": "A corect / B gresit" if ca else "B corect / A gresit",
            "conditie_gresita": gresit["conditie"], "litera_corecta": sarcini[sarcina]["corect"],
            "litera_gresita": gresit["evaluare"]["litera"], "categorie_oracol": gresit["evaluare"]["categorie"],
            "raspuns_gresit": gresit["rezultat"]["raspuns"], "raspuns_corect": corect["rezultat"]["raspuns"],
            "mesaj_conditie_gresita": gresit["rezultat"]["mesaj_utilizator"],
            "categorie_claude": "", "motiv_claude": "", "categorie_autor": "",
        })
    total = len(randuri)
    if total > LIMITA:                                       # esantion stratificat pe model si directie
        rng = random.Random(SEED)
        straturi: dict[tuple[str, str], list] = {}
        for r in randuri:
            straturi.setdefault((r["model"], r["directie"]), []).append(r)
        alese = []
        for cheie in sorted(straturi):
            grup = straturi[cheie]
            k = round(LIMITA * len(grup) / total)
            alese += rng.sample(grup, min(k, len(grup)))
        randuri = alese
    iesire = C.REZULTATE / "principal" / "citire_greseli.csv"
    with open(iesire, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(randuri[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(randuri)
    print(f"Perechi discordante A-B: {total}; scrise: {len(randuri)} -> {iesire}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
