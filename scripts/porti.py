"""Portile dintre etape (PROTOCOL 7, 8): verificarile comune ale rularii principale, inghetarii si analizei.

Fiecare functie intoarce lista problemelor (goala = trece). Deciziile din pilot se citesc doar din fisierele
decizionale scrise pe jurnale complete si verificate, legate de jurnale prin digesturi (Codex 2):
- rezultate/pilot/reper.json          - limita de tokeni si masuratorile pilotului;
- rezultate/repetabilitate/repetabilitate.json - concluzia regulii din PROTOCOL 7.2;
- rezultate/minipilot/reper.json      - doar daca a rulat mini-pilotul.
"""
from __future__ import annotations

import subprocess

import comun as C
import lmstudio
import verifica

TAG = "v1.0-inghetat"


def _sha_jurnal(faza: str) -> str:
    p = C.cale_rulari(faza)
    return C.sha256_bytes(p.read_bytes() if p.exists() else b"")


def faza_incheiata(faza: str) -> list[str]:
    """Planul fazei incheiat, jurnalul identic cu ultima inchidere si integritatea trece."""
    st = verifica.stare_plan(faza)
    if not verifica.plan_incheiat(st):
        return [f"faza {faza} nu este incheiata"]
    pb = verifica.verifica_checkpoint(faza, exact=True)
    ok, probleme, _ = verifica.integritate(faza)
    return pb + ([] if ok else [f"{faza}: " + p for p in probleme])


def decizie_valida(cale, faza: str) -> tuple[dict | None, list[str]]:
    """Fisierul decizional exista, a fost scris pe jurnalul complet si inca corespunde jurnalului actual."""
    if not cale.exists():
        return None, [f"lipseste {cale.relative_to(C.ROOT).as_posix()} (ruleaza raport_pilot.py --faza {faza})"]
    d = C.citeste_json(cale)
    pb = []
    if not d.get("complet"):
        pb.append(f"{cale.name}: scris pe un jurnal incomplet")
    for f, sha in (d.get("sha256_rulari") or {}).items():
        if sha != _sha_jurnal(f):
            pb.append(f"{cale.name}: jurnalul fazei {f} s-a schimbat dupa scrierea raportului")
    return d, pb


def decizii_pilot() -> list[str]:
    """Inainte de inghetare si de rularea principala: pilotul si repetabilitatea incheiate, deciziile lor valide si
    aplicate in cod; mini-pilotul, daca a rulat, incheiat si raportat."""
    pb = faza_incheiata("pilot") + faza_incheiata("repetabilitate")
    reper, p1 = decizie_valida(C.REZULTATE / "pilot" / "reper.json", "pilot")
    rep, p2 = decizie_valida(C.REZULTATE / "repetabilitate" / "repetabilitate.json", "repetabilitate")
    pb += p1 + p2
    if reper and lmstudio.MAX_TOKENS < reper.get("max_tokens_recomandat", 0):
        pb.append(f"limita de tokeni ({lmstudio.MAX_TOKENS}) este sub cea recomandata de pilot "
                  f"({reper['max_tokens_recomandat']})")
    if rep:
        if rep.get("concluzie") == "incomplet":
            pb.append("testul de repetabilitate este incomplet")
        elif rep.get("concluzie") == "doua rulari":
            pb.append("repetabilitatea cere doua rulari pe sarcina (PROTOCOL 7.2), iar codul actual face una: "
                      "implementeaza dublarea in corectura unica")
    if C.cale_rulari("minipilot").exists():
        pb += faza_incheiata("minipilot")
        _, p3 = decizie_valida(C.REZULTATE / "minipilot" / "reper.json", "minipilot")
        pb += p3
    return pb


def sesiuni_principale(manifest: str | None) -> list[str]:
    """Toate pornirile si inchiderile principale au acelasi manifest cu cel curent; ultima inchidere a trecut
    integritatea si verificarea fisierelor inghetate (Codex 3)."""
    ses = [s for s in verifica.sesiuni("principal") if s.get("tip") in ("pornire", "inchidere")]
    if not ses:
        return ["nu exista nicio sesiune principala"]
    pb = []
    alte = {s.get("sha256_manifest") for s in ses} - {manifest}
    if alte:
        pb.append(f"manifestul curent difera de cel al sesiunilor principale ({sorted(map(str, alte))})")
    inch = [s for s in ses if s.get("tip") == "inchidere"]
    if not inch or not inch[-1].get("integritate_ok") or inch[-1].get("fisiere_inghetate_ok") is not True:
        pb.append("ultima sesiune principala nu s-a inchis cu integritatea si fisierele inghetate verificate")
    return pb


def tag_inghetare() -> list[str]:
    """Manifestul curent este identic cu cel din tagul Git de inghetare (verificare in clona de pe laptop)."""
    try:
        r = subprocess.run(["git", "-C", str(C.ROOT), "show", f"{TAG}:scripts/SHA256SUMS"], capture_output=True,
                           timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return [f"nu pot citi tagul {TAG} ({exc!r}); analiza se ruleaza din clona Git a repo-ului"]
    if r.returncode != 0:
        return [f"tagul {TAG} nu exista sau nu contine scripts/SHA256SUMS: "
                f"{r.stderr.decode('utf-8', 'replace').strip()}"]
    actual = C.SUMS.read_bytes() if C.SUMS.exists() else b""
    if r.stdout.replace(b"\r\n", b"\n") != actual.replace(b"\r\n", b"\n"):
        return [f"scripts/SHA256SUMS difera de cel din tagul {TAG}"]
    return []
