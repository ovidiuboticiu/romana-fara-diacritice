"""Planurile rularilor (PROTOCOL 4.3). Deterministe: regenerarea produce exact aceleasi fisiere.

python scripts/plan.py

- Un bloc = un model, in ordinea din comun.MODELE. Pilotul, repetabilitatea si mini-pilotul folosesc toate cele 7
  modele, iar planurile lor nu se schimba dupa executie; rularea principala foloseste comun.modele_principal()
  (fara modelele excluse dupa pilot, PROTOCOL 7.4). In bloc, toate perechile (sarcina, conditie) in ordine
  amestecata, ca cele trei conditii sa ruleze in acelasi interval de timp si cu aceeasi stare a memoriei de prompt.
- Seed-ul depinde doar de (faza, sarcina): acelasi pentru toate conditiile si toate modelele. Cu esantionarea
  recomandata de producatori, seed-ul face iesirea repetabila (verificat in faza de repetabilitate, L18).
  seed = (SHA-256("rfd|faza|sarcina|k") mod 200000) * 10000 + 7000, cu k = 0, 1, ... pana la primul seed liber
  (fata de celelalte faze si de experimentele anterioare, data/seeduri_anterioare.json).
- Faza `repetabilitate` (PROTOCOL 7.2): pentru fiecare model, 4 sarcini ale pilotului x 3 conditii, cu ACELASI seed
  ca in pilot. O pozitie din plan = doua apeluri identice trimise la rand in aceeasi rulare (r1 dupa o cerere
  diferita, r2 imediat dupa r1), salvate impreuna: o intrerupere intre ele nu lasa o pereche incompleta.
"""
from __future__ import annotations

import hashlib
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402

SEED_PLAN = 20261202
SET_FAZA = {"pilot": "pilot", "repetabilitate": "pilot", "minipilot": "pilot", "principal": "principal"}
SARCINI_REPETABILITATE = 4


def _seed(faza: str, sarcina: str, k: int) -> int:
    h = int(hashlib.sha256(f"rfd|{faza}|{sarcina}|{k}".encode("utf-8")).hexdigest(), 16)
    return (h % 200_000) * 10_000 + 7_000


def seeduri_anterioare() -> list[list[int]]:
    return C.citeste_json(C.DATA / "seeduri_anterioare.json")["seeduri"]


def interval_ocupat_anterior() -> set[int]:
    return {s + d for s, dmax in seeduri_anterioare() for d in range(dmax + 1)}


def _seeduri(faza: str, sarcini: dict, ocupate: set[int]) -> dict[str, int]:
    out = {}
    for sid in sorted(sarcini):
        k = 0
        while _seed(faza, sid, k) in ocupate:
            k += 1
        out[sid] = _seed(faza, sid, k)
        ocupate.add(out[sid])
    return out


def construieste(faza: str, ocupate: set[int], seeduri_pilot: dict[str, int] | None = None) -> dict:
    sarcini = C.incarca_sarcini(SET_FAZA[faza])
    rng = random.Random(f"{SEED_PLAN}|{faza}")
    blocuri = []
    if faza == "repetabilitate":
        alese = sorted(rng.sample(sorted(sarcini), SARCINI_REPETABILITATE))
        for model, mid in C.MODELE.items():
            perechi = [(sid, c) for sid in alese for c in C.CONDITII]
            rng.shuffle(perechi)
            blocuri.append({"bloc": len(blocuri) + 1, "model": model, "model_id": mid,
                            "rulari": [{"id": f"{faza}-{model}-{sid}-{c}", "sarcina": sid, "conditie": c,
                                        "seed": seeduri_pilot[sid]} for sid, c in perechi]})
    else:
        seeds = _seeduri(faza, sarcini, ocupate)
        modele = C.modele_principal() if faza == "principal" else C.MODELE
        for model, mid in modele.items():
            perechi = [(sid, c) for sid in sorted(sarcini) for c in C.CONDITII]
            rng.shuffle(perechi)
            blocuri.append({"bloc": len(blocuri) + 1, "model": model, "model_id": mid,
                            "rulari": [{"id": f"{faza}-{model}-{sid}-{c}", "sarcina": sid, "conditie": c,
                                        "seed": seeds[sid]} for sid, c in perechi]})
    return {"faza": faza, "set_sarcini": SET_FAZA[faza], "seed_plan": SEED_PLAN, "blocuri": blocuri}


def construieste_toate() -> dict:
    ocupate = set(interval_ocupat_anterior())
    pilot = construieste("pilot", ocupate)
    seeduri_pilot = {r["sarcina"]: r["seed"] for r in pilot["blocuri"][0]["rulari"]}
    return {"pilot": pilot,
            "repetabilitate": construieste("repetabilitate", ocupate, seeduri_pilot),
            "minipilot": construieste("minipilot", ocupate),
            "principal": construieste("principal", ocupate)}


def verifica_seeduri(planuri: dict) -> list[str]:
    """Un seed pe (faza, sarcina), acelasi in toate conditiile si modelele; seed-uri distincte intre faze (cu
    exceptia fazei de repetabilitate, care refoloseste intentionat seed-urile pilotului) si fata de experimentele
    anterioare."""
    probleme = []
    pe_cheie: dict[tuple, set] = {}
    for f, p in planuri.items():
        for b in p["blocuri"]:
            for r in b["rulari"]:
                pe_cheie.setdefault((f, r["sarcina"]), set()).add(r["seed"])
    for cheie, s in pe_cheie.items():
        if len(s) != 1:
            probleme.append(f"{cheie}: seed-uri diferite intre conditii/modele: {sorted(s)}")
    pilot = {k[1]: next(iter(v)) for k, v in pe_cheie.items() if k[0] == "pilot"}
    anterior = interval_ocupat_anterior()
    vazute: dict[int, tuple] = {}
    for cheie, s in pe_cheie.items():
        seed = next(iter(s))
        if cheie[0] == "repetabilitate":
            if seed != pilot.get(cheie[1]):
                probleme.append(f"{cheie}: repetabilitatea trebuie sa refoloseasca seed-ul pilotului")
            continue
        if seed in anterior:
            probleme.append(f"{cheie}: seed {seed} folosit intr-un experiment anterior")
        if seed in vazute and vazute[seed] != cheie:
            probleme.append(f"{cheie}: seed {seed} coincide cu {vazute[seed]}")
        vazute[seed] = cheie
        if not 0 < seed < 2 ** 31:
            probleme.append(f"{cheie}: seed {seed} in afara intervalului")
    return probleme


def main() -> int:
    with C.Rezervare("plan") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return _main()


def _main() -> int:
    planuri = construieste_toate()
    probleme = verifica_seeduri(planuri)
    if probleme:
        print("OPRIT: seed-uri invalide:\n  " + "\n  ".join(probleme))
        return 2
    for f, p in planuri.items():
        C.scrie_json(C.cale_plan(f), p)
        print(f"{f}: {sum(len(b['rulari']) for b in p['blocuri'])} rulari in {len(p['blocuri'])} blocuri")
    return 0


if __name__ == "__main__":
    sys.exit(main())
