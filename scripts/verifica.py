"""Integritatea: manifestul SHA256SUMS (L09), jurnalele (L18), punctele de control si concordanta cu planul.

Fisierele inghetate (fisiere_inghetate): protocolul, toate scripturile .py, sarcinile, planurile si lista
seed-urilor anterioare. Manifestul se scrie cu `python scripts/ingheata.py`.

Versiunea fiecarei sesiuni: la pornire se consemneaza SHA-256 al fiecarui fisier din pachet (`versiuni`).
Verificarile care depind de cod (promptul asteptat, evaluarea oracolului) se fac fata de codul curent doar pentru
rularile facute cu acelasi cod; altfel se verifica doar coerenta interna. Astfel, dupa corectura unica, pilotul
ramane verificabil, iar rularea principala (inghetata) se verifica integral.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

import comun as C
import lmstudio
import oracol
import prompturi as P

CAMPURI = {"id_rulare": str, "faza": str, "bloc": int, "model": str, "model_id": str, "sarcina": str, "tip": str,
           "conditie": str, "seed": int, "incercare": int, "stare": str, "sesiune": str, "ora_utc": str,
           "sha256_prompt": str, "sablon": str, "max_tokens": int}


def fisiere_inghetate() -> list[Path]:
    fis = [C.ROOT / "PROTOCOL.md"]
    fis += sorted(p for p in C.SCRIPTS.glob("*.py"))
    fis += [C.DATA / n for n in ("sarcini.json", "sarcini_pilot.json", "seeduri_anterioare.json",
                                 "plan_pilot.json", "plan_repetabilitate.json", "plan_minipilot.json",
                                 "plan_principal.json")]
    return fis


def versiuni() -> dict[str, str]:
    return {p.relative_to(C.ROOT).as_posix(): (C.sha256_fisier(p) if p.exists() else "LIPSA")
            for p in fisiere_inghetate()}


def text_manifest() -> str:
    return "".join(f"{h}  {rel}\n" for rel, h in versiuni().items())


def verifica_sums() -> list[str]:
    """Diferentele fata de SHA256SUMS: fisiere schimbate, lipsa, in plus sau nelistate."""
    if not C.SUMS.exists():
        return ["SHA256SUMS lipseste (experimentul nu este inghetat)"]
    asteptat = {}
    for linie in C.SUMS.read_text(encoding="utf-8").splitlines():
        if linie.strip():
            h, rel = linie.split("  ", 1)
            asteptat[rel] = h
    probleme = []
    actual = versiuni()
    for rel, h in actual.items():
        if rel not in asteptat:
            probleme.append(f"{rel}: nu este in SHA256SUMS")
        elif h == "LIPSA":
            probleme.append(f"{rel}: lipseste")
        elif h != asteptat[rel]:
            probleme.append(f"{rel}: difera de versiunea inghetata")
    for rel in asteptat:
        if rel not in actual:
            probleme.append(f"{rel}: listat in SHA256SUMS, dar nu mai face parte din pachet")
    return probleme


def sha_manifest() -> str | None:
    return C.sha256_fisier(C.SUMS) if C.SUMS.exists() else None


def repara_ultima_linie(p: Path) -> str | None:
    """O ultima linie incompleta (oprire brusca) se muta intr-un fisier .fragment (L18). Fragmentul se scrie si
    se sincronizeaza inainte de a scurta jurnalul; jurnalul se scurteaza pe loc, fara a-l rescrie."""
    if not p.exists():
        return None
    b = p.read_bytes()
    if not b or b.endswith(b"\n"):
        return None
    taie = b.rfind(b"\n") + 1
    frag = p.with_name(p.name + ".fragment")
    with frag.open("ab") as f:
        f.write(b[taie:] + b"\n")
        f.flush()
        os.fsync(f.fileno())
    with p.open("r+b") as f:
        f.truncate(taie)
        f.flush()
        os.fsync(f.fileno())
    return f"ultima linie incompleta din {p.name} a fost mutata in {frag.name}"


def sesiuni(faza: str | None = None) -> list[dict]:
    toate = C.citeste_jsonl(C.cale_sesiuni())
    return [s for s in toate if faza is None or s.get("faza") == faza]


def verifica_checkpoint(faza: str, exact: bool, octeti: bytes | None = None) -> list[str]:
    """Jurnalul incepe (exact=False) sau coincide (exact=True) cu continutul consemnat la ultima inchidere."""
    inchideri = [s for s in sesiuni(faza) if s.get("tip") == "inchidere"]
    p = C.cale_rulari(faza)
    if octeti is None:
        octeti = p.read_bytes() if p.exists() else b""
    if not inchideri:
        return [] if (not exact or not octeti) else ["jurnal fara nicio sesiune inchisa"]
    ult = inchideri[-1]
    n = ult["octeti_rulari"]
    if len(octeti) < n or hashlib.sha256(octeti[:n]).hexdigest() != ult["sha256_rulari"]:
        return [f"jurnalul {p.name} nu mai contine exact datele consemnate la sesiunea {ult['sesiune']}"]
    if exact and len(octeti) != n:
        return [f"jurnalul {p.name} are date dupa ultima sesiune inchisa ({len(octeti) - n} octeti)"]
    return []


def stare_plan(faza: str, rulari: list[dict] | None = None) -> dict[str, str]:
    """neinceputa / valida / de_reluat / invalida_definitiv, pentru fiecare rulare din plan."""
    plan = C.citeste_json(C.cale_plan(faza))
    rulari = C.citeste_jsonl(C.cale_rulari(faza)) if rulari is None else rulari
    st = {r["id"]: "neinceputa" for b in plan["blocuri"] for r in b["rulari"]}
    for x in rulari:
        i = x.get("id_rulare")
        if i not in st:
            continue
        if x.get("stare") == "VALIDA":
            st[i] = "valida"
        elif x.get("incercare") == 1:
            st[i] = "de_reluat"
        else:
            st[i] = "invalida_definitiv"
    return st


def plan_incheiat(st: dict[str, str]) -> bool:
    return all(v in ("valida", "invalida_definitiv") for v in st.values())


def sha_prompt(text: str) -> str:
    return C.sha256_bytes(text.encode("utf-8"))


def prompt_asteptat(sarcina: dict, conditie: str) -> str:
    return sha_prompt(P.text_mesaj(sarcina, conditie))


def _acelasi_cod(vers_sesiune: dict | None, fisiere: tuple[str, ...], actual: dict) -> bool:
    return bool(vers_sesiune) and all(vers_sesiune.get(f) == actual.get(f) for f in fisiere)


def apeluri(faza: str, rez: dict, ev: dict) -> list[tuple[str, dict | None, dict | None]]:
    """Apelurile unei rulari valide, cu evaluarea lor: unul singur; doua (r1, r2) in faza de repetabilitate."""
    if faza == "repetabilitate":
        return [(f" ({t})", rez.get(t), ev.get(t)) for t in ("r1", "r2")]
    return [("", rez, ev)]


def integritate(faza: str, octeti: bytes | None = None) -> tuple[bool, list[str], dict]:
    """Verifica jurnalul fazei. `octeti`: continutul deja citit (analiza foloseste o singura citire)."""
    probleme: list[str] = []
    try:
        if octeti is None:
            p = C.cale_rulari(faza)
            octeti = p.read_bytes() if p.exists() else b""
        rulari = C.jsonl_din_octeti(octeti, C.cale_rulari(faza).name)
        ses = sesiuni(faza)
    except ValueError as exc:
        return False, [str(exc)], {}
    plan = C.citeste_json(C.cale_plan(faza))
    in_plan = {r["id"]: (b, r) for b in plan["blocuri"] for r in b["rulari"]}
    sarcini = C.incarca_sarcini(plan["set_sarcini"])
    actual = versiuni()
    porniri = {s["sesiune"]: s for s in ses if s.get("tip") == "pornire"}
    blocuri_acceptate = {(s["sesiune"], s.get("bloc")) for s in ses if s.get("tip") == "bloc" and s.get("acceptat")}
    incercari: dict[str, list[dict]] = {}
    for k, x in enumerate(rulari, 1):
        lipsa = [c for c, t in CAMPURI.items() if not isinstance(x.get(c), t) or isinstance(x.get(c), bool)]
        if lipsa:
            probleme.append(f"linia {k}: campuri lipsa sau de tip gresit: {lipsa}")
            continue
        if x["faza"] != faza:
            probleme.append(f"linia {k}: faza {x['faza']} in jurnalul fazei {faza}")
        if x["id_rulare"] not in in_plan:
            probleme.append(f"linia {k}: {x['id_rulare']} nu este in plan")
            continue
        b, r = in_plan[x["id_rulare"]]
        s = sarcini[r["sarcina"]]
        for camp, val in (("bloc", b["bloc"]), ("model", b["model"]), ("model_id", b["model_id"]),
                          ("sarcina", r["sarcina"]), ("conditie", r["conditie"]), ("seed", r["seed"]),
                          ("tip", s["tip"]), ("sablon", s["sablon"])):
            if x.get(camp) != val:
                probleme.append(f"linia {k}: {camp}={x[camp]!r}, in plan {val!r}")
        if x["sesiune"] not in porniri:
            probleme.append(f"linia {k}: sesiunea {x['sesiune']} nu are linie de pornire")
            continue
        if (x["sesiune"], x["bloc"]) not in blocuri_acceptate:
            probleme.append(f"linia {k}: blocul {x['bloc']} nu a fost acceptat in sesiunea {x['sesiune']}")
        mt_sesiune = ((porniri[x["sesiune"]].get("mediu") or {}).get("max_tokens"))
        if x["max_tokens"] != mt_sesiune:
            probleme.append(f"linia {k}: max_tokens {x['max_tokens']} difera de cel al sesiunii ({mt_sesiune})")
        if faza == "principal" and x["max_tokens"] != lmstudio.MAX_TOKENS:
            probleme.append(f"linia {k}: max_tokens {x['max_tokens']} difera de cel inghetat ({lmstudio.MAX_TOKENS})")
        vs = porniri[x["sesiune"]].get("versiuni")
        cod_prompt = _acelasi_cod(vs, ("scripts/prompturi.py", C.cale_sarcini(faza).relative_to(C.ROOT).as_posix()),
                                  actual)
        if (faza == "principal" or cod_prompt) and x["sha256_prompt"] != prompt_asteptat(s, r["conditie"]):
            probleme.append(f"linia {k}: promptul trimis difera de cel definit pentru {r['sarcina']}/{r['conditie']}")
        if x["stare"] == "VALIDA":
            rez, ev = x.get("rezultat"), x.get("evaluare")
            if not isinstance(rez, dict) or not isinstance(ev, dict):
                probleme.append(f"linia {k}: rulare valida fara rezultat sau evaluare")
                continue
            if not isinstance(rez.get("mesaj_utilizator"), str) or sha_prompt(rez["mesaj_utilizator"]) != x["sha256_prompt"]:
                probleme.append(f"linia {k}: digestul promptului nu corespunde transcrierii")
            cod_oracol = _acelasi_cod(vs, ("scripts/oracol.py",), actual)
            for eticheta, ra, ea in apeluri(faza, rez, ev):
                if not isinstance(ra, dict) or not isinstance(ea, dict):
                    probleme.append(f"linia {k}: apelul {eticheta} lipseste")
                    continue
                if ra.get("model") != x["model_id"]:
                    probleme.append(f"linia {k}{eticheta}: raspuns de la alt model decat cel din plan")
                if ra.get("runtime") != C.RUNTIME:
                    probleme.append(f"linia {k}{eticheta}: runtime {ra.get('runtime')!r}, nu cel din protocol")
                if ra.get("esantionare") != lmstudio.esantionare(x["model_id"]):
                    probleme.append(f"linia {k}{eticheta}: esantionarea difera de cea din protocol")
                if (ra.get("model_info") or {}).get("quant") != C.CUANTIZARE:
                    probleme.append(f"linia {k}{eticheta}: cuantizarea nu este {C.CUANTIZARE}")
                if (faza == "principal" or cod_oracol) and oracol.evalueaza(s, ra) != ea:
                    probleme.append(f"linia {k}{eticheta}: evaluarea salvata difera de oracol")
                for camp in ("categorie", "corect", "litera"):
                    if camp not in ea:
                        probleme.append(f"linia {k}{eticheta}: evaluarea nu are campul {camp}")
        elif x["stare"] == "INVALIDA":
            if not isinstance(x.get("detalii_eroare"), dict):
                probleme.append(f"linia {k}: rulare invalida fara diagnostic")
        else:
            probleme.append(f"linia {k}: stare necunoscuta {x['stare']!r}")
        incercari.setdefault(x["id_rulare"], []).append(x)
    for i, xs in incercari.items():
        seq = [(y["incercare"], y["stare"]) for y in xs]
        if seq not in ([(1, "VALIDA")], [(1, "INVALIDA")], [(1, "INVALIDA"), (2, "VALIDA")],
                       [(1, "INVALIDA"), (2, "INVALIDA")]):
            probleme.append(f"{i}: secventa de incercari nepermisa: {seq}")
    st = stare_plan(faza, rulari)
    numar = {k: sum(1 for v in st.values() if v == k)
             for k in ("valida", "de_reluat", "invalida_definitiv", "neinceputa")}
    return not probleme, probleme, numar
