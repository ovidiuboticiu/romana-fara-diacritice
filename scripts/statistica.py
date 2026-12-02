"""Statistica comuna analizei, simularii si raportului pilotului (PROTOCOL 5, 6).

Unitatea de bootstrap este SABLONUL: sarcinile aceluiasi sablon seamana intre ele, deci nu sunt observatii
independente. Bootstrapul este STRATIFICAT pe tipul de sarcina: fiecare replica trage, cu inlocuire, cate atatea
sabloane din fiecare tip cate are tipul in plan (12/12/12), deci ponderea tipurilor ramane cea din design. Un sablon
tras isi pastreaza toate sarcinile, pentru toate modelele deodata (corelatia dintre modele se pastreaza).

Cadrul (modelele si sabloanele) vine din plan, nu din datele valide: un model fara nicio pereche nu dispare din
medie, ci face estimarea comuna NEESTIMABILA (None). O replica bootstrap in care un model nu are nicio pereche
este si ea neestimabila; numarul lor se raporteaza.
"""
from __future__ import annotations

import random

PRAG_PP = 5.0                   # pragul de relevanta practica, in puncte procentuale (simetric)
B_BOOTSTRAP = 10_000
SEED_BOOTSTRAP = 20261203


def diferente_pe_sablon(perechi: dict) -> dict:
    """perechi[model][sablon] = lista de (x, y), x si y in {0, 1}, pe sarcinile valide in ambele conditii.
    Intoarce agregat[model][sablon] = (suma x - y, numar de perechi)."""
    return {m: {t: (sum(x - y for x, y in v), len(v)) for t, v in pe_t.items()} for m, pe_t in perechi.items()}


def estimare(agregat: dict, modele: list, sabloane: list) -> tuple[float | None, dict]:
    """Diferenta (pp) pe fiecare model din cadru si media lor neponderata. Media este None daca vreun model din
    cadru nu are nicio pereche in sabloanele date."""
    pe_model = {}
    for m in modele:
        pe_t = agregat.get(m, {})
        d = sum(pe_t[t][0] for t in sabloane if t in pe_t)
        n = sum(pe_t[t][1] for t in sabloane if t in pe_t)
        pe_model[m] = 100.0 * d / n if n else None
    if not modele or any(v is None for v in pe_model.values()):
        return None, pe_model
    return sum(pe_model.values()) / len(pe_model), pe_model


def bootstrap(agregat: dict, modele: list, straturi: dict[str, list], b: int = B_BOOTSTRAP,
              seed: int = SEED_BOOTSTRAP) -> dict:
    """straturi[tip] = sabloanele planificate ale tipului. Intervale percentile 95% pentru media pe modele si
    pentru fiecare model; numarul de replici neestimabile."""
    toate = [t for tip in sorted(straturi) for t in sorted(straturi[tip])]
    rng = random.Random(seed)
    comun, pe_model = [], {m: [] for m in modele}
    neestimabile, neestimabile_model = 0, {m: 0 for m in modele}
    for _ in range(b):
        es = [rng.choice(sorted(straturi[tip])) for tip in sorted(straturi) for _ in straturi[tip]]
        c, pm = estimare(agregat, modele, es)
        if c is None:
            neestimabile += 1
        else:
            comun.append(c)
        for m, v in pm.items():
            if v is None:
                neestimabile_model[m] += 1
            else:
                pe_model[m].append(v)
    est, est_m = estimare(agregat, modele, toate)
    # Daca estimarea pe datele reale exista, dar unele replici nu, intervalul se raporteaza ca atare (rar).
    return {"estimare": est, "ic95": percentile(comun) if est is not None else None,
            "replici_neestimabile": neestimabile,
            "pe_model": {m: {"estimare": est_m[m], "ic95": percentile(pe_model[m]) if est_m[m] is not None else None,
                             "replici_neestimabile": neestimabile_model[m]} for m in modele}}


def percentile(xs: list[float]) -> list[float] | None:
    if not xs:
        return None
    s = sorted(xs)
    lo = s[int(0.025 * (len(s) - 1))]
    hi = s[int(round(0.975 * (len(s) - 1)))]
    return [lo, hi]


def verdict(est: float | None, ic: list[float] | None, prag: float = PRAG_PP) -> str:
    """Regulile de verdict, in ordinea aplicarii (PROTOCOL 6.2). Simetrice; limite stricte; valori nerotunjite."""
    if est is None or ic is None:
        return "neestimabil"
    lo, hi = ic
    if lo > -prag and hi < prag:
        return "practic echivalente"
    if lo > 0 and est >= prag:
        return "prima conditie mai buna"
    if hi < 0 and est <= -prag:
        return "a doua conditie mai buna"
    return "neconcludent"
