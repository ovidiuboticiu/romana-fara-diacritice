"""Simularea volumului (PROTOCOL 5; L21, L26). Nu foloseste date reale; se ruleaza inainte de audit.

python scripts/estimare_volum.py [--seturi 400]

Model generativ (presupuneri, declarate in protocol):
- acuratetea fiecarui model in conditia A: uniforma intre 55% si 90%;
- pe scara logit: efectul sablonului ~ N(0, 1), efectul sarcinii ~ N(0, 1), plus un zgomot propriu fiecarei
  conditii ~ N(0, sigma_c) pe (model, sarcina) - el produce perechile discordante (sarcini rezolvate intr-o
  conditie si nu in cealalta), chiar fara efect real;
- iesirea e determinista (temperatura 0): acelasi prag aleator u ~ U(0, 1) pe (model, sarcina) in ambele
  conditii; perechile discordante vin doar din zgomotul propriu conditiei;
- efectul real: o deplasare pe logit in conditia B, aleasa astfel incat diferenta medie A - B sa fie ~delta pp.
Pentru fiecare combinatie se simuleaza `seturi` experimente si se numara verdictele comune (regulile din
statistica.verdict, bootstrap pe sabloane cu 1000 de esantioane).
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import statistica as ST  # noqa: E402

MODELE = 7
SABLOANE = 36


def _sig(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def _logit(p: float) -> float:
    return math.log(p / (1 - p))


def un_set(rng: random.Random, k: int, deplasare: float, sigma_c: float) -> tuple[dict, float, float]:
    perechi = {m: {} for m in range(MODELE)}
    discordante = total = 0
    dif = []
    for m in range(MODELE):
        baza = _logit(rng.uniform(0.55, 0.90))
        for t in range(SABLOANE):
            ut = rng.gauss(0, 1)
            for _ in range(k):
                ei = rng.gauss(0, 1)
                la = baza + ut + ei + rng.gauss(0, sigma_c)
                lb = baza + ut + ei + rng.gauss(0, sigma_c) - deplasare
                u = rng.random()          # acelasi prag in ambele conditii: decodarea e determinista
                x, y = int(u < _sig(la)), int(u < _sig(lb))
                perechi[m].setdefault(t, []).append((x, y))
                discordante += x != y
                total += 1
                dif.append(x - y)
    return perechi, discordante / total, 100 * sum(dif) / len(dif)


def calibreaza(delta_pp: float, sigma_c: float) -> float:
    """Deplasarea pe logit care da, in medie, o diferenta de delta_pp."""
    if delta_pp == 0:
        return 0.0
    lo, hi = 0.0, 3.0
    for _ in range(25):
        mij = (lo + hi) / 2
        rng = random.Random(1)
        d = sum(un_set(rng, 6, mij, sigma_c)[2] for _ in range(20)) / 20
        lo, hi = (mij, hi) if d < delta_pp else (lo, mij)
    return (lo + hi) / 2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seturi", type=int, default=400)
    a = ap.parse_args()
    print(f"{MODELE} modele, {SABLOANE} de sabloane, {a.seturi} de seturi simulate pe combinatie\n")
    print("sigma_c  instante  sarcini  delta  discordante  latime_IC  echivalente  A>B  B>A  neconcludent")
    for sigma_c in (1.0, 1.5):
        for delta in (0.0, 3.0, 5.0, 8.0):
            dep = calibreaza(delta, sigma_c)
            for k in (4, 6, 8):
                rng = random.Random(f"{sigma_c}|{delta}|{k}")
                numar = {"practic echivalente": 0, "prima conditie mai buna": 0, "a doua conditie mai buna": 0,
                         "neconcludent": 0}
                latimi, disc = [], []
                for _ in range(a.seturi):
                    perechi, dsc, _ = un_set(rng, k, dep, sigma_c)
                    disc.append(dsc)
                    rez = ST.bootstrap(ST.diferente_pe_sablon(perechi), b=1000, seed=rng.randrange(10 ** 9))
                    numar[ST.verdict(rez["estimare"], rez["ic95"])] += 1
                    latimi.append(rez["ic95"][1] - rez["ic95"][0])
                n = a.seturi
                print(f"{sigma_c:7.1f}  {k:8d}  {SABLOANE * k:7d}  {delta:5.0f}  {100 * sum(disc) / n:10.1f}%  "
                      f"{sum(latimi) / n:8.1f}pp  {100 * numar['practic echivalente'] / n:10.0f}%  "
                      f"{100 * numar['prima conditie mai buna'] / n:3.0f}%  "
                      f"{100 * numar['a doua conditie mai buna'] / n:3.0f}%  {100 * numar['neconcludent'] / n:11.0f}%",
                      flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
