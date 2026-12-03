"""Rularea pe sesiuni, cu reluare automata (PROTOCOL 4.3-4.6). Singurul punct de pornire al rularilor (L17).

python scripts/ruleaza.py --faza pilot
python scripts/ruleaza.py --faza repetabilitate
python scripts/ruleaza.py --faza principal [--max-rulari 500] [--un-model]

Cu --un-model, sesiunea termina modelul (blocul) inceput si se opreste; la pornirea urmatoare continua cu
urmatorul model din plan. Ordinea blocurilor si seed-urile raman cele din plan.

Sesiunea poate fi oprita oricand cu Ctrl+C; rularea in curs se pierde si se reface la sesiunea urmatoare, cu
acelasi seed. Coduri de iesire: 0 = sesiune normala, 1 = probleme de integritate, 2 = oprit inainte de pornire,
3 = oprit din cauza infrastructurii.
"""
from __future__ import annotations

import argparse
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import lmstudio  # noqa: E402
import oracol  # noqa: E402
import porti  # noqa: E402
import prompturi as P  # noqa: E402
import verifica  # noqa: E402

MAX_INVALIDE_CONSECUTIVE = 2
MESAJ_INCALZIRE = [{"role": "user", "content": "Răspunde doar cu: OK"}]

# Mediul declarat de autor la fiecare sesiune (PROTOCOL 4.1): (cheie, intrebare, valoarea din protocol).
# Runtime-ul NU se declara: se citeste din `lms runtime ls` si din fiecare raspuns (L32).
MEDIU_PROTOCOL = [
    ("lm_studio", "Versiunea LM Studio", "0.4.29"),
    ("cpu_threads", "CPU Thread Pool Size", "8"),
    ("gpu_offload", "GPU Offload", "0"),
    ("loturi", "Evaluation Batch Size / Physical Batch Size", "512/512"),
    ("concurente", "Max Concurrent Predictions", "1"),
    ("context_setat", "Context Length setat pentru modele", str(C.CONTEXT)),
    ("thinking_oprit", "„Enable Thinking” este oprit la Qwen3.5 și Gemma 4 (da/nu)", "da"),
    ("depasire", "Context Overflow", "Stop at Limit"),
    ("kv_unificat", "Unified KV Cache activat (da/nu)", "da"),
    ("checkpointuri", "Context Checkpoints", "32"),
    ("engine_override", "Engine Override (Enter = gol)", ""),
    ("un_singur_model", "„Only Keep Last JIT Loaded Model” este activ (da/nu)", "da"),
    ("alte_programe", "Celelalte programe mari sunt închise (da/nu)", "da"),
]


def ruleaza_sesiune(faza: str, max_rulari: int | None, un_model: bool = False,
                    apel: Callable = lmstudio.apel,
                    get_json: Callable[[str], tuple] = lmstudio.get_json,
                    intrare: Callable[[str], str] = input,
                    runtime_ls: Callable[[], dict] = lmstudio.lms_runtime_ls) -> int:
    rez = C.Rezervare(f"rulare {faza}")
    with rez as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return _sesiune(faza, max_rulari, apel, get_json, intrare, runtime_ls, un_model)


def _sesiune(faza, max_rulari, apel, get_json, intrare, runtime_ls, un_model=False) -> int:
    sesiune = datetime.now(timezone.utc).strftime("S%Y%m%d_%H%M%S_%f")
    plan = C.citeste_json(C.cale_plan(faza))
    fisier = C.cale_rulari(faza)
    print(f"=== Sesiunea {sesiune} | faza {faza} | modele: "
          f"{', '.join(b['model_id'] for b in plan['blocuri'])} ===")
    print(f"Folder: {C.ROOT}\nJurnal: {fisier}")                                                    # L17

    # 1. Jurnalele (L18): ultima linie incompleta se muta in .fragment, sub rezervare.
    for p in (C.cale_sesiuni(), fisier):
        reparat = verifica.repara_ultima_linie(p)
        if reparat:
            print(f"Atentie: {reparat}")

    # 2. Versiunea fisierelor (L09) si conditiile fazei.
    probleme_sums = verifica.verifica_sums()
    if probleme_sums:
        if faza == "principal":
            print("OPRIT: fisierele difera de versiunea inghetata:\n  " + "\n  ".join(probleme_sums))
            return 2
        print("Atentie: experimentul nu este (inca) inghetat:\n  " + "\n  ".join(probleme_sums))
    manifest = verifica.sha_manifest()
    if faza == "principal":
        alte = {s.get("sha256_manifest") for s in verifica.sesiuni("principal") if s.get("tip") in ("pornire", "inchidere")}
        if alte - {manifest}:
            print("OPRIT: manifestul difera de cel consemnat la sesiunile principale anterioare.")
            return 2
        if (C.REZULTATE / "principal" / "analiza_incheiata.json").exists():
            print("OPRIT: analiza a fost publicata; rularea principala nu mai continua.")
            return 2
        pb_pilot = porti.decizii_pilot()                                                   # Codex 2
        if pb_pilot:
            print("OPRIT: deciziile din pilot nu sunt complete sau nu mai corespund jurnalelor:\n  "
                  + "\n  ".join(pb_pilot))
            return 2
    probleme_cp = verifica.verifica_checkpoint(faza, exact=False)
    if probleme_cp:
        print("OPRIT: " + "; ".join(probleme_cp))
        return 2
    ok0, probleme0, _ = verifica.integritate(faza)
    if not ok0:
        print("OPRIT: probleme de integritate inainte de sesiune:\n  " + "\n  ".join(probleme0))
        return 2

    # 3. Mediul (L08): valorile declarate de autor, separat de raspunsurile API.
    declarat, abateri = {}, []
    for cheie, intrebare, implicit in MEDIU_PROTOCOL:
        v = intrare(f"{intrebare} (Enter = {implicit or 'gol'}): ").strip() or implicit
        declarat[cheie] = v
        if v != implicit:
            abateri.append(f"{cheie}: declarat {v!r}, protocolul cere {implicit!r}")
    if abateri:
        print("Atentie: abateri de la mediul din protocol:\n  " + "\n  ".join(abateri))
        if faza == "principal":
            print("OPRIT: rularea principala cere mediul din protocol.")
            return 2
    rt = runtime_ls()
    if not rt.get("runtime_gasit"):
        mesaj = (f"`lms runtime ls` nu arata runtime-ul din protocol ({C.RUNTIME['name']} {C.RUNTIME['version']}): "
                 f"{rt.get('eroare') or 'vezi iesirea in data/sesiuni.jsonl'}")
        if faza == "principal":
            print("OPRIT: " + mesaj + ". Revino cu `lms runtime select` la versiunea din protocol (L32).")
            C.adauga_linie(C.cale_sesiuni(), {"tip": "refuz", "sesiune": sesiune, "faza": faza,
                                              "ora_utc": C.acum(), "motiv": mesaj, "lms_runtime_ls": rt})
            return 2
        print("Atentie: " + mesaj)
    v1, e1 = get_json("/v1/models")
    v0, e0 = get_json("/api/v0/models")
    mediu = {"declarat": declarat, "abateri": abateri, "lms_runtime_ls": rt,
             "api": {"v1_models": v1, "v1_eroare": e1, "api_v0_models": v0, "api_v0_eroare": e0},
             "python": platform.python_version(), "sistem": platform.platform(),
             "esantionare": lmstudio.ESANTIONARE_PE_FAMILIE, "max_tokens": lmstudio.MAX_TOKENS}
    versiuni_porniri = verifica.versiuni()
    C.adauga_linie(C.cale_sesiuni(), {"tip": "pornire", "sesiune": sesiune, "faza": faza, "ora_utc": C.acum(),
                                      "sha256_manifest": manifest, "versiuni": versiuni_porniri,
                                      "mediu": mediu})

    sarcini = C.incarca_sarcini(plan["set_sarcini"])
    max_tokens = lmstudio.MAX_TOKENS
    efectuate, invalide_consecutive, oprire, cod_oprire = 0, 0, None, 0
    precedent = None          # ultima cerere trimisa in aceasta sesiune (memoria de prompt, PROTOCOL 7.2)
    try:
        for bloc in plan["blocuri"]:
            def de_facut(bloc=bloc):
                st = verifica.stare_plan(faza)
                for x in bloc["rulari"]:
                    if st[x["id"]] == "neinceputa":
                        yield x, 1
                st = verifica.stare_plan(faza)
                for x in bloc["rulari"]:
                    if st[x["id"]] == "de_reluat":
                        yield x, 2

            pregatit = False
            for x, incercare in de_facut():
                if max_rulari is not None and efectuate >= max_rulari:
                    oprire = "limita de rulari pe sesiune"
                    raise StopIteration
                if not pregatit:                                                            # L05, L06
                    print(f"\nBlocul {bloc['bloc']}: {bloc['model_id']} (incarcare si incalzire)...")
                    v1b, e1b = get_json("/v1/models")
                    lista = (v1b or {}).get("data") if isinstance(v1b, dict) else None
                    disp = [m.get("id") for m in lista if isinstance(m, dict)] if isinstance(lista, list) else []
                    pb, incalzire, v0b, e0b = [], None, None, None
                    if e1b:
                        pb.append(e1b)
                    elif not isinstance(lista, list):
                        pb.append("/v1/models nu a intors lista de modele")
                    elif bloc["model_id"] not in disp:
                        pb.append(f"modelul {bloc['model_id']} nu apare in /v1/models")
                    else:
                        try:
                            apel(MESAJ_INCALZIRE, bloc["model_id"], 1, 16)
                        except lmstudio.EroareInfrastructura as exc:
                            incalzire = exc.detalii
                            pb.append(f"incalzirea a esuat: {exc.detalii['mesaj']}")
                        if incalzire is None:
                            v0b, e0b = get_json("/api/v0/models")          # dovada folosita pentru decizie
                            pb += lmstudio.verifica_model_incarcat(bloc["model_id"], v0b, e0b)
                    C.adauga_linie(C.cale_sesiuni(), {
                        "tip": "bloc", "sesiune": sesiune, "faza": faza, "bloc": bloc["bloc"],
                        "model_id": bloc["model_id"], "ora_utc": C.acum(), "acceptat": not pb, "probleme": pb,
                        "v1_models": v1b, "v1_eroare": e1b, "api_v0_models_dupa_incalzire": v0b,
                        "api_v0_eroare": e0b, "incalzire_eroare": incalzire})
                    if pb:
                        oprire, cod_oprire = "verificarea modelului a esuat: " + "; ".join(pb), 3
                        raise StopIteration
                    pregatit = True
                    precedent = "incalzire"
                s = sarcini[x["sarcina"]]
                text = P.text_mesaj(s, x["conditie"])
                ora = C.acum()
                try:
                    if faza == "repetabilitate":                                          # PROTOCOL 7.2
                        r1 = apel(P.mesaje(s, x["conditie"]), bloc["model_id"], x["seed"], max_tokens)
                        r2 = apel(P.mesaje(s, x["conditie"]), bloc["model_id"], x["seed"], max_tokens)
                        rezultat = {"mesaj_utilizator": text, "r1": r1, "r2": r2}
                        ev = {"r1": oracol.evalueaza(s, r1), "r2": oracol.evalueaza(s, r2)}
                    else:
                        rezultat = apel(P.mesaje(s, x["conditie"]), bloc["model_id"], x["seed"], max_tokens)
                        rezultat = {"mesaj_utilizator": text, **rezultat}
                        ev = oracol.evalueaza(s, rezultat)
                    stare, detalii = "VALIDA", None
                    invalide_consecutive = 0
                except lmstudio.EroareInfrastructura as exc:                                   # L15
                    rezultat, stare, ev = None, "INVALIDA", None
                    detalii = {**exc.detalii, "fisier_iesire": str(C.cale_rulari(faza))}
                    invalide_consecutive += 1
                    if exc.opreste:
                        invalide_consecutive = MAX_INVALIDE_CONSECUTIVE
                linie = {
                    "id_rulare": x["id"], "faza": faza, "bloc": bloc["bloc"], "model": bloc["model"],
                    "model_id": bloc["model_id"], "sarcina": x["sarcina"], "sablon": s["sablon"], "tip": s["tip"],
                    "conditie": x["conditie"], "seed": x["seed"], "incercare": incercare, "stare": stare,
                    "detalii_eroare": detalii, "sesiune": sesiune, "ora_utc": ora,
                    "sha256_prompt": verifica.sha_prompt(text), "max_tokens": max_tokens,
                    "precedent": precedent, "rezultat": rezultat, "evaluare": ev}
                C.adauga_linie(C.cale_rulari(faza), linie)
                precedent = x["id"]
                efectuate += 1
                if stare == "VALIDA" and faza == "repetabilitate":
                    print(f"  {x['id']}: r1 {ev['r1']['litera']} | r2 {ev['r2']['litera']} | "
                          f"texte {'identice' if r1['raspuns'] == r2['raspuns'] else 'DIFERITE'}")
                elif stare == "VALIDA":
                    print(f"  {x['id']}: {ev['categorie']} | litera {ev['litera']} | {rezultat['durata_s']:.0f} s")
                else:
                    print(f"  {x['id']}: INVALIDA ({detalii['etapa']}: {detalii['mesaj']})")
                if invalide_consecutive >= MAX_INVALIDE_CONSECUTIVE:
                    oprire, cod_oprire = ("runtime/cuantizare diferite sau doua rulari invalide la rand: "
                                          "verifica LM Studio"), 3
                    raise StopIteration
            if un_model and pregatit:                       # blocul inceput in aceasta sesiune e terminat
                ramase = [b["model"] for b in plan["blocuri"][plan["blocuri"].index(bloc) + 1:]]
                oprire = (f"un model incheiat (--un-model): {bloc['model']}; urmeaza: "
                          f"{', '.join(ramase) if ramase else 'niciunul'}")
                raise StopIteration
    except StopIteration:
        pass
    except KeyboardInterrupt:
        oprire = "oprita de utilizator (Ctrl+C)"

    reparat2 = verifica.repara_ultima_linie(C.cale_rulari(faza))
    date = C.cale_rulari(faza).read_bytes() if C.cale_rulari(faza).exists() else b""
    ok, probleme, numar = verifica.integritate(faza, date)
    manifest_final = verifica.sha_manifest()
    if manifest_final != manifest:
        ok = False
        probleme.append("manifestul SHA256SUMS s-a schimbat in timpul sesiunii")
    # Codex 3: hashurile fisierelor din pachet se recalculeaza la inchidere.
    versiuni_finale = verifica.versiuni()
    schimbate = [f for f, h in versiuni_finale.items() if versiuni_porniri.get(f) != h]
    sums_final = verifica.verifica_sums() if faza == "principal" else []
    fisiere_ok = not schimbate and not sums_final
    if not fisiere_ok:
        ok = False
        probleme += [f"{f}: s-a schimbat in timpul sesiunii" for f in schimbate] + sums_final
    C.adauga_linie(C.cale_sesiuni(), {"tip": "inchidere", "sesiune": sesiune, "faza": faza, "ora_utc": C.acum(),
                                      "rulari_efectuate": efectuate, "oprire": oprire, "integritate_ok": ok,
                                      "probleme": probleme, "stare": numar, "reparat": reparat2,
                                      "sha256_rulari": C.sha256_bytes(date), "octeti_rulari": len(date),
                                      "sha256_manifest": manifest_final, "fisiere_inghetate_ok": fisiere_ok})
    print(f"\nSesiune incheiata: {efectuate} rulari. Motiv: {oprire or 'planul este complet'}")
    print(f"Stare: {numar}")
    print("INTEGRITATE OK" if ok else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme))
    if not ok:
        return 1
    return cod_oprire


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--faza", choices=C.FAZE, required=True)
    ap.add_argument("--max-rulari", type=int, default=None)
    ap.add_argument("--un-model", action="store_true",
                    help="termina modelul inceput si opreste sesiunea; urmatoarea pornire continua cu modelul urmator")
    a = ap.parse_args()
    return ruleaza_sesiune(a.faza, a.max_rulari, un_model=a.un_model)


if __name__ == "__main__":
    sys.exit(main())
