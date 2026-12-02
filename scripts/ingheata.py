"""Inghetarea (PROTOCOL 8): trece antetul protocolului la starea „inghetat” (L24), apoi scrie scripts/SHA256SUMS.
Se ruleaza o singura data, dupa corectura unica (si dupa mini-pilot, daca a fost nevoie), din clona repo-ului.

python scripts/ingheata.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import construieste_date  # noqa: E402
import plan  # noqa: E402
import verifica  # noqa: E402

TAG = "v1.0-inghetat"
STARE_INGHETAT = f"**Stare:** înghețat, tag `{TAG}` (manifestul în `scripts/SHA256SUMS`)."
_RAND_STARE = re.compile(r"^\*\*Stare:\*\*.*$", re.MULTILINE)


def actualizeaza_antet() -> bool:
    p = C.ROOT / "PROTOCOL.md"
    text = p.read_text(encoding="utf-8")
    if len(_RAND_STARE.findall(text)) != 1:
        return False
    C.scrie_atomic(p, _RAND_STARE.sub(lambda _: STARE_INGHETAT, text, count=1))
    return True


def ingheata() -> int:
    if C.SUMS.exists():
        print("OPRIT: SHA256SUMS exista deja; inghetarea se face o singura data.")
        return 2
    lipsa = [p.name for p in verifica.fisiere_inghetate() if not p.exists()]
    if lipsa:
        print("OPRIT: lipsesc fisiere: " + ", ".join(lipsa))
        return 2
    for nume, sab, k in (("principal", construieste_date.S.SABLOANE, construieste_date.INSTANTE_PRINCIPAL),
                         ("pilot", construieste_date.S.SABLOANE_PILOT, construieste_date.INSTANTE_PILOT)):
        if C.citeste_json(C.cale_sarcini(nume)) != construieste_date.construieste_set(sab, k, nume):
            print(f"OPRIT: sarcinile ({nume}) nu corespund generatorului (ruleaza scripts/construieste_date.py).")
            return 2
    planuri = {f: C.citeste_json(C.cale_plan(f)) for f in C.FAZE}
    if planuri != plan.construieste_toate():
        print("OPRIT: planurile nu corespund generatorului (ruleaza scripts/plan.py).")
        return 2
    if not actualizeaza_antet():
        print("OPRIT: PROTOCOL.md trebuie sa aiba exact un rand care incepe cu **Stare:**")
        return 2
    C.scrie_atomic(C.SUMS, verifica.text_manifest())
    print(f"Antetul protocolului: {STARE_INGHETAT}")
    print(f"Scris {C.SUMS.relative_to(C.ROOT)}; SHA-256 al manifestului: {verifica.sha_manifest()}")
    print(f"Urmeaza: commit (PROTOCOL.md si SHA256SUMS), push, apoi tagul Git {TAG} pe acel commit, "
          "inainte de prima rulare principala.")
    return 0


if __name__ == "__main__":
    sys.exit(ingheata())
