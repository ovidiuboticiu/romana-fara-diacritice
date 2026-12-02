"""Simularea volumului (PROTOCOL 5; L21, L26). Nu foloseste date reale; se ruleaza inainte de audit.

python scripts/estimare_volum.py            (200 de seturi pe combinatie, ca in rezultate/estimare_volum.txt)

Model generativ (presupuneri, declarate in protocol):
- acuratetea fiecarui model in conditia A: uniforma intre 55% si 90%;
- pe scara logit: efectul sablonului ~ N(0, 1), efectul sarcinii ~ N(0, 1), plus un zgomot propriu fiecarei
  conditii ~ N(0, sigma_c) pe (model, sarcina) - el produce perechile discordante (sarcini rezolvate intr-o
  conditie si nu in cealalta), chiar fara efect real;
- iesirea e determinista pentru un prompt si un seed date: acelasi prag aleator u ~ U(0, 1) pe (model, sarcina) in ambele
  conditii; perechile discordante vin doar din zgomotul propriu conditiei;
- efectul real: o deplasare pe logit in conditia B, aleasa astfel incat diferenta medie A - B sa fie ~delta pp;
- efectele sablonului si ale sarcinii sunt trase independent pentru fiecare model (ipoteza de independenta intre
  modele). Sensibilitatea (C06): un efect comun al conditiei pe sablon, acelasi pentru toate modelele,
  ~ N(0, sigma_s) pe logit in conditia B (sablonul e mai greu sau mai usor fara diacritice pentru toate modelele);
  sigma_s = 0 in tabelul principal, 0,5 si 1 in tabelul de sensibilitate.
Pentru fiecare combinatie se simuleaza `seturi` experimente si se numara verdictele comune (regulile din
statistica.verdict, bootstrap pe sabloane stratificat pe tip, 12/12/12, cu 1000 de esantioane).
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


STRATURI = {tip: [f"{tip}{i:02d}" for i in range(SABLOANE // 3)] for tip in ("C", "E", "I")}


def un_set(rng: random.Random, k: int, deplasare: float, sigma_c: float,
           sigma_s: float = 0.0) -> tuple[dict, float, float]:
    perechi = {m: {} for m in range(MODELE)}
    sabloane = [t for v in STRATURI.values() for t in v]
    comun = {t: rng.gauss(0, sigma_s) if sigma_s else 0.0 for t in sabloane}
    discordante = total = 0
    dif = []
    for m in range(MODELE):
        baza = _logit(rng.uniform(0.55, 0.90))
        for t in sabloane:
            ut = rng.gauss(0, 1)
            for _ in range(k):
                ei = rng.gauss(0, 1)
                la = baza + ut + ei + rng.gauss(0, sigma_c)
                lb = baza + ut + ei + rng.gauss(0, sigma_c) - deplasare + comun[t]
                u = rng.random()          # acelasi prag in ambele conditii: decodarea e determinista
                x, y = int(u < _sig(la)), int(u < _sig(lb))
                perechi[m].setdefault(t, []).append((x, y))
                discordante += x != y
                total += 1
                dif.append(x - y)
    return perechi, discordante / total, 100 * sum(dif) / len(dif)


def calibreaza(delta_pp: float, sigma_c: float, sigma_s: float = 0.0) -> float:
    """Deplasarea pe logit care da, in medie, o diferenta de delta_pp."""
    if delta_pp == 0:
        return 0.0
    lo, hi = 0.0, 3.0
    for _ in range(25):
        mij = (lo + hi) / 2
        rng = random.Random(1)
        d = sum(un_set(rng, 6, mij, sigma_c, sigma_s)[2] for _ in range(20)) / 20
        lo, hi = (mij, hi) if d < delta_pp else (lo, mij)
    return (lo + hi) / 2


def ruleaza(seturi: int, k: int, delta: float, sigma_c: float, sigma_s: float) -> str:
    dep = calibreaza(delta, sigma_c, sigma_s)
    rng = random.Random(f"{sigma_c}|{sigma_s}|{delta}|{k}")
    numar = {"practic echivalente": 0, "prima conditie mai buna": 0, "a doua conditie mai buna": 0,
             "neconcludent": 0, "neestimabil": 0}
    latimi, disc = [], []
    modele = list(range(MODELE))
    for _ in range(seturi):
        perechi, dsc, _ = un_set(rng, k, dep, sigma_c, sigma_s)
        disc.append(dsc)
        rez = ST.bootstrap(ST.diferente_pe_sablon(perechi), modele, STRATURI, b=1000, seed=rng.randrange(10 ** 9))
        numar[ST.verdict(rez["estimare"], rez["ic95"])] += 1
        latimi.append(rez["ic95"][1] - rez["ic95"][0])
    n = seturi
    return (f"{sigma_c:7.1f}  {sigma_s:7.1f}  {k:8d}  {SABLOANE * k:7d}  {delta:5.0f}  {100 * sum(disc) / n:10.1f}%  "
            f"{sum(latimi) / n:8.1f}pp  {100 * numar['practic echivalente'] / n:10.0f}%  "
            f"{100 * numar['prima conditie mai buna'] / n:3.0f}%  "
            f"{100 * numar['a doua conditie mai buna'] / n:3.0f}%  {100 * numar['neconcludent'] / n:11.0f}%")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seturi", type=int, default=200)
    a = ap.parse_args()
    antet = ("sigma_c  sigma_s  instante  sarcini  delta  discordante  latime_IC  echivalente  A>B  B>A  "
             "neconcludent")
    print(f"{MODELE} modele, {SABLOANE} de sabloane (12 pe tip), {a.seturi} de seturi simulate pe combinatie; "
          f"bootstrap stratificat pe tip. Eroarea standard Monte Carlo a unei frecvente de 50%: "
          f"~{100 * (0.25 / a.seturi) ** 0.5:.1f} pp.\n")
    print("Tabelul principal (fara efect comun al conditiei pe sablon):")
    print(antet)
    for sigma_c in (1.0, 1.5):
        for delta in (0.0, 3.0, 5.0, 8.0):
            for k in (4, 6, 8):
                print(ruleaza(a.seturi, k, delta, sigma_c, 0.0), flush=True)
    print("\nSensibilitatea (C06): efect comun al conditiei pe sablon, acelasi pentru toate modelele:")
    print(antet)
    for sigma_s in (0.5, 1.0):
        for delta in (0.0, 3.0, 5.0, 8.0):
            print(ruleaza(a.seturi, 6, delta, 1.0, sigma_s), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
