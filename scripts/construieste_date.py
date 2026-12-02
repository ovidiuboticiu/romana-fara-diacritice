"""Construieste seturile de sarcini din sabloane (PROTOCOL 3.1). Determinist: regenerarea da exact aceleasi fisiere.

python scripts/construieste_date.py

- data/sarcini.json: setul principal (SABLOANE x INSTANTE_PRINCIPAL instante);
- data/sarcini_pilot.json: setul pilotului (SABLOANE_PILOT x INSTANTE_PILOT), din sabloane separate.

Variantele se amesteca cu un generator cu seed fix; litera corecta se distribuie egal pe A, B, C, D in fiecare set
(cat permite numarul de sarcini), ca strategia „mereu aceeasi litera” sa nu poata depasi ~25% (L27).
O instanta care repeta textul altei instante a aceluiasi sablon, sau ale carei variante nu sunt distincte in
toate conditiile, se inlocuieste cu urmatoarea incercare a generatorului.
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import prompturi as P  # noqa: E402
import sabloane as S  # noqa: E402

SEED_DATE = 20261202
INSTANTE_PRINCIPAL = 6
INSTANTE_PILOT = 2
MIN_DIACRITICE = 8              # pe sarcina, in textul conditiei A (sarcina + intrebare + variante)


def _variante_ok(inst: dict) -> bool:
    ro, en = inst["ro"]["optiuni"], inst["en"]["optiuni"]
    return (len(ro) == len(en) == 4 and len(set(ro)) == 4 and len(set(en)) == 4
            and len({P.fara_diacritice(o) for o in ro}) == 4 and 0 <= inst["corect"] < 4)


def construieste_set(sabloane: dict, instante: int, eticheta: str) -> dict:
    rng_litere = random.Random(f"{SEED_DATE}|{eticheta}|litere")
    sarcini = []
    for sid, (tip, fn) in sabloane.items():
        vazute = set()
        incercare = 0
        for k in range(instante):
            while True:
                r = random.Random(f"{SEED_DATE}|{sid}|{k}|{incercare}")
                incercare += 1
                inst = fn(r)
                cheie = (inst["ro"]["text"], inst["ro"]["intrebare"])
                if cheie not in vazute and _variante_ok(inst) and \
                        P.numar_diacritice(inst["ro"]["text"] + inst["ro"]["intrebare"] +
                                           "".join(inst["ro"]["optiuni"])) >= MIN_DIACRITICE:
                    vazute.add(cheie)
                    break
                if incercare > 500:
                    raise RuntimeError(f"{sid}: nu se pot genera {instante} instante valide")
            sarcini.append({"id": f"{sid}-{k + 1}", "sablon": sid, "tip": tip, "instanta": k + 1, "_inst": inst})
    # litera corecta: distributie egala, ordine amestecata
    litere = [i % 4 for i in range(len(sarcini))]
    rng_litere.shuffle(litere)
    out = []
    for s, poz in zip(sarcini, litere):
        inst = s.pop("_inst")
        celelalte = [i for i in range(4) if i != inst["corect"]]
        rng_litere.shuffle(celelalte)
        ordine = celelalte[:poz] + [inst["corect"]] + celelalte[poz:]
        s["ro"] = {**inst["ro"], "optiuni": [inst["ro"]["optiuni"][i] for i in ordine]}
        s["en"] = {**inst["en"], "optiuni": [inst["en"]["optiuni"][i] for i in ordine]}
        s["corect"] = P.LITERE[poz]
        out.append(s)
    return {"set": eticheta, "seed_date": SEED_DATE, "instante_pe_sablon": instante,
            "sabloane": sorted(sabloane), "sarcini": out}


def main() -> int:
    with C.Rezervare("construieste_date") as rez:
        if rez is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return _main()


def _main() -> int:
    for nume, sab, k in (("principal", S.SABLOANE, INSTANTE_PRINCIPAL), ("pilot", S.SABLOANE_PILOT, INSTANTE_PILOT)):
        d = construieste_set(sab, k, nume)
        C.scrie_json(C.cale_sarcini(nume), d)
        print(f"{nume}: {len(d['sarcini'])} sarcini din {len(sab)} sabloane")
    return 0


if __name__ == "__main__":
    sys.exit(main())
