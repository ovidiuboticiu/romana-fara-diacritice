"""Statistica comuna analizei, simularii si raportului pilotului (PROTOCOL 5, 6).

Unitatea de bootstrap este SABLONUL (36 in setul principal): sarcinile aceluiasi sablon seamana intre ele, deci nu
sunt observatii independente. Un esantion bootstrap trage sabloane cu inlocuire si pastreaza toate sarcinile lor,
pentru toate modelele deodata (corelatia dintre modele pe aceeasi sarcina se pastreaza).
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


def estimare(agregat: dict, sabloane: list) -> tuple[float | None, dict]:
    """Diferenta medie (pp) pe fiecare model si media lor neponderata pe modele (verdictul comun)."""
    pe_model = {}
    for m, pe_t in agregat.items():
        d = sum(pe_t[t][0] for t in sabloane if t in pe_t)
        n = sum(pe_t[t][1] for t in sabloane if t in pe_t)
        pe_model[m] = 100.0 * d / n if n else None
    vals = [v for v in pe_model.values() if v is not None]
    return (sum(vals) / len(vals) if vals else None), pe_model


def bootstrap(agregat: dict, b: int = B_BOOTSTRAP, seed: int = SEED_BOOTSTRAP) -> dict:
    """Intervale percentile 95% pentru media pe modele si pentru fiecare model."""
    sabloane = sorted({t for pe_t in agregat.values() for t in pe_t})
    rng = random.Random(seed)
    comun, pe_model = [], {m: [] for m in agregat}
    for _ in range(b):
        es = [rng.choice(sabloane) for _ in sabloane]
        c, pm = estimare(agregat, es)
        if c is not None:
            comun.append(c)
        for m, v in pm.items():
            if v is not None:
                pe_model[m].append(v)
    est, est_m = estimare(agregat, sabloane)
    return {"estimare": est, "ic95": percentile(comun),
            "pe_model": {m: {"estimare": est_m[m], "ic95": percentile(pe_model[m])} for m in agregat}}


def percentile(xs: list[float]) -> list[float] | None:
    if not xs:
        return None
    s = sorted(xs)
    lo = s[int(0.025 * (len(s) - 1))]
    hi = s[int(round(0.975 * (len(s) - 1)))]
    return [lo, hi]


def verdict(est: float | None, ic: list[float] | None, prag: float = PRAG_PP) -> str:
    """Regulile de verdict, in ordinea aplicarii (PROTOCOL 6.2). Simetrice."""
    if est is None or ic is None:
        return "fara date"
    lo, hi = ic
    if lo > -prag and hi < prag:
        return "practic echivalente"
    if lo > 0 and est >= prag:
        return "prima conditie mai buna"
    if hi < 0 and est <= -prag:
        return "a doua conditie mai buna"
    return "neconcludent"
