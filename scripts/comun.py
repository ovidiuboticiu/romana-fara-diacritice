"""Cai, constante si utilitare comune (PROTOCOL 4, 8). Toate fisierele se scriu explicit in UTF-8 (L16)."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
for _flux in (sys.stdout, sys.stderr):            # consola Windows (cp1252): diacriticele nu opresc programul (L16)
    if hasattr(_flux, "reconfigure"):
        try:
            _flux.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

ROOT = Path(__file__).resolve().parent.parent          # radacina repo-ului = singurul folder activ (L17)
SCRIPTS = ROOT / "scripts"
DATA = ROOT / "data"
REZULTATE = ROOT / "rezultate"
SUMS = SCRIPTS / "SHA256SUMS"

FAZE = ("pilot", "repetabilitate", "minipilot", "principal")
CONDITII = ("A", "B", "C")
# eticheta -> ID LM Studio. ID-urile se confirma in /v1/models la pilot (PROTOCOL 4.1); ordinea = ordinea blocurilor.
MODELE = {
    "M3-3B": "ministral-3-3b-instruct-2512",
    "Q3.5-4B": "qwen3.5-4b",
    "G4-E4B": "gemma-4-e4b-it",
    "M3-8B": "ministral-3-8b-instruct-2512",
    "Q3.5-9B": "qwen3.5-9b",
    "G4-12B": "gemma-4-12b-it",
    "G4-26B-A4B": "gemma-4-26b-a4b-it",
}
# Modelele scoase din rularea principala dupa pilot (PROTOCOL 7.4), de exemplu ("G4-26B-A4B",). Planurile deja
# executate (pilot, repetabilitate, mini-pilot) raman neschimbate: decizia atinge doar planul principal.
EXCLUSE_PRINCIPAL: tuple[str, ...] = ("G4-26B-A4B",)   # PROTOCOL 7.4: memorie 99% > 92% in pilot
CUANTIZARE = "Q4_K_M"
CONTEXT = 8192
RUNTIME = {"name": "llama.cpp-win-x86_64-avx2", "version": "2.84.0"}      # L32: citit, nu declarat


def modele_principal() -> dict[str, str]:
    return {m: i for m, i in MODELE.items() if m not in EXCLUSE_PRINCIPAL}


def seteaza_radacina(p: Path) -> None:
    """Doar pentru testele automate: muta toate caile intr-o copie temporara a repo-ului."""
    global ROOT, SCRIPTS, DATA, REZULTATE, SUMS
    ROOT = Path(p)
    SCRIPTS = ROOT / "scripts"
    DATA = ROOT / "data"
    REZULTATE = ROOT / "rezultate"
    SUMS = SCRIPTS / "SHA256SUMS"


class Rezervare:
    """Rezervare exclusiva unica pentru orice rulare, raport de pilot sau analiza (L17): un singur proces
    citeste sau scrie jurnalele la un moment dat. Fisierul se creeaza atomic; daca exista, al doilea proces
    refuza. Dupa o oprire brusca fisierul ramane si trebuie sters manual, dupa verificare."""

    def __init__(self, scop: str):
        self.cale = DATA / ".rezervare.lock"
        self.scop = scop
        self.fd = None

    def __enter__(self):
        self.cale.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.fd = os.open(self.cale, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            return None
        os.write(self.fd, f"{self.scop} | pid {os.getpid()} | {acum()}\n".encode("utf-8"))
        return self

    def __exit__(self, *exc):
        if self.fd is not None:
            os.close(self.fd)
            self.cale.unlink(missing_ok=True)
        return False


MESAJ_REZERVAT = ("OPRIT: experimentul este rezervat de alt proces (data/.rezervare.lock). Daca nu ruleaza nimic "
                  "altceva, verifica si sterge manual fisierul, apoi porneste din nou.")


def acum() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_fisier(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def citeste_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def scrie_json(p: Path, obiect) -> None:
    scrie_atomic(p, json.dumps(obiect, ensure_ascii=False, indent=1) + "\n")


def scrie_atomic(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def adauga_linie(p: Path, obiect: dict) -> None:
    """Jurnal append-only: o linie JSON completa, urmata de flush si fsync (L18)."""
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obiect, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def citeste_jsonl(p: Path) -> list[dict]:
    """Citeste un jurnal complet. O linie corupta ridica ValueError (verificarea de integritate o raporteaza)."""
    if not p.exists():
        return []
    return jsonl_din_octeti(p.read_bytes(), p.name)


def jsonl_din_octeti(b: bytes, nume: str = "jurnal") -> list[dict]:
    out = []
    for i, linie in enumerate(b.decode("utf-8").split("\n"), 1):
        if not linie.strip():
            continue
        try:
            out.append(json.loads(linie))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{nume}: linia {i} nu este JSON valid ({exc})") from exc
    return out


def cale_plan(faza: str) -> Path:
    return DATA / f"plan_{faza}.json"


def cale_rulari(faza: str) -> Path:
    return DATA / f"rulari_{faza}.jsonl"


def cale_sesiuni() -> Path:
    return DATA / "sesiuni.jsonl"


def cale_sarcini(faza: str) -> Path:
    return DATA / ("sarcini.json" if faza == "principal" else "sarcini_pilot.json")


def incarca_sarcini(set_sarcini: str) -> dict[str, dict]:
    return {s["id"]: s for s in citeste_json(cale_sarcini(set_sarcini))["sarcini"]}
