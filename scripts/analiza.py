"""Analiza (PROTOCOL 6). Scrisa inainte de rulare, inghetata si executata O SINGURA DATA.

python scripts/analiza.py

Refuza daca: fisierele difera de SHA256SUMS (L09); manifestul curent difera de cel al sesiunilor principale sau de
cel din tagul Git de inghetare; ultima sesiune principala nu s-a inchis verificata; jurnalul nu coincide cu ultima
sesiune inchisa; integritatea nu trece; planul principal nu este incheiat; analiza a fost deja publicata
(rezultate/principal/analiza_incheiata.json).

Publicare atomica (Codex 10): toate iesirile se scriu intai ca fisiere temporare, apoi se redenumesc; indicatorul
`analiza_incheiata.json`, cu digesturile iesirilor, se scrie ultimul. O analiza intrerupta inainte de indicator
se poate executa din nou (calculul este determinist).

Iesiri: rezultate.json, rezumat.md, esantion_validare.csv (validarea umana, PROTOCOL 9.1), analiza_incheiata.json.
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import porti  # noqa: E402
import statistica as ST  # noqa: E402
import verifica  # noqa: E402

FAZA = "principal"
COMPARATII = (("A", "B", "principală (Q01): cu diacritice − fără diacritice",
               {"prima conditie mai buna": "diferență detectabilă, estimată la ≥ 5 pp în favoarea textului cu "
                                           "diacritice (A)",
                "a doua conditie mai buna": "diferență detectabilă, estimată la ≥ 5 pp în favoarea textului fără "
                                            "diacritice (B)",
                "practic echivalente": "practic echivalente: intervalul cuprinde doar diferențe sub ±5 pp"}),
              ("A", "C", "secundară confirmatorie (Q02): versiunea română cu diacritice − versiunea engleză",
               {"prima conditie mai buna": "diferență detectabilă, estimată la ≥ 5 pp în favoarea versiunii "
                                           "românești (A)",
                "a doua conditie mai buna": "diferență detectabilă, estimată la ≥ 5 pp în favoarea versiunii "
                                            "englezești (C)",
                "practic echivalente": "practic echivalente: intervalul cuprinde doar diferențe sub ±5 pp"}))
PRAG_AFECTAT_GLOBAL = 0.05        # PROTOCOL 4.4
PRAG_AFECTAT_CELULA = 0.05        # PROTOCOL 6.3 (C09): perechi pierdute pe model x comparatie
PRAG_PLAFON, PRAG_PODEA = 0.95, 0.35
ESANTION_PE_CELULA = 5
SEED_ESANTION = 20261204
INDICATOR = "analiza_incheiata.json"


def cadru() -> tuple[list[str], dict[str, list[str]], dict[str, dict]]:
    """Modelele (din planul principal) si sabloanele pe tip (din sarcinile inghetate) - nu din datele valide."""
    plan = C.citeste_json(C.cale_plan(FAZA))
    sarcini = C.incarca_sarcini(FAZA)
    straturi = defaultdict(set)
    for s in sarcini.values():
        straturi[s["tip"]].add(s["sablon"])
    return [b["model"] for b in plan["blocuri"]], {t: sorted(v) for t, v in straturi.items()}, sarcini


def perechi(valide: dict[str, dict], sarcini: dict, modele: list[str], c1: str, c2: str) -> tuple[dict, dict]:
    """perechi[model][sablon] = [(corect_c1, corect_c2)] pe sarcinile valide in ambele conditii. Sablonul se ia din
    sarcinile inghetate (Codex 4). Intoarce si numaratorile pe model: planificate, valide, pierdute."""
    pe = defaultdict(dict)
    for x in valide.values():
        pe[(x["model"], x["sarcina"])][x["conditie"]] = int(x["evaluare"]["corect"])
    out = {m: defaultdict(list) for m in modele}
    numar = {}
    for m in modele:
        pierdute = 0
        for sid, s in sarcini.items():
            d = pe.get((m, sid), {})
            if c1 in d and c2 in d:
                out[m][s["sablon"]].append((d[c1], d[c2]))
            else:
                pierdute += 1
        numar[m] = {"planificate": len(sarcini), "perechi": len(sarcini) - pierdute, "pierdute": pierdute}
    return {m: dict(v) for m, v in out.items()}, numar


def limite_extreme(valide: dict[str, dict], sarcini: dict, modele: list[str], c1: str, c2: str) -> dict:
    """C09: sensibilitatea la perechile pierdute. Rezultatele lipsa se completeaza o data in favoarea lui c1
    (c1 corect, c2 gresit) si o data in favoarea lui c2; se raporteaza media pe modele in ambele cazuri
    (descriptiv, fara interval)."""
    pe = defaultdict(dict)
    for x in valide.values():
        pe[(x["model"], x["sarcina"])][x["conditie"]] = int(x["evaluare"]["corect"])
    out = {}
    for eticheta, (v1, v2) in (("in_favoarea_" + c1, (1, 0)), ("in_favoarea_" + c2, (0, 1))):
        dif = []
        for m in modele:
            d = [pe.get((m, sid), {}).get(c1, v1) - pe.get((m, sid), {}).get(c2, v2) for sid in sarcini]
            dif.append(100.0 * sum(d) / len(d))
        out[eticheta] = sum(dif) / len(dif)
    return out


def _fmt(v, z=1, semn=True):
    return "–" if v is None else (f"{v:+.{z}f}" if semn else f"{v:.{z}f}")


def _ic(ic):
    return "–" if ic is None else f"[{ic[0]:+.1f}; {ic[1]:+.1f}]"


def descriptive(valide: dict[str, dict], modele: list[str]) -> dict:
    pe = defaultdict(list)
    for x in valide.values():
        pe[(x["model"], x["conditie"])].append(x)
    tab = {}
    for m in modele:
        for c in C.CONDITII:
            xs = pe.get((m, c), [])
            if not xs:
                tab[f"{m}|{c}"] = {"n": 0}
                continue
            k = Counter(x["evaluare"]["categorie"] for x in xs)
            r = [x["rezultat"] for x in xs]
            vit = [z["stats"]["tokens_per_second"] for z in r if isinstance(z.get("stats"), dict)
                   and isinstance(z["stats"].get("tokens_per_second"), (int, float))]
            lt = [x["evaluare"]["litere"] for x in xs]
            recunoscute = k["corect"] + k["gresit"]
            tab[f"{m}|{c}"] = {
                "n": len(xs), "categorii": dict(k), "acuratete_pct": 100 * k["corect"] / len(xs),
                # C01: diagnostic, nu verdict (selectia raspunsurilor cu litera poate depinde de conditie)
                "litera_recunoscuta_pct": 100 * recunoscute / len(xs),
                "acuratete_printre_recunoscute_pct": 100 * k["corect"] / recunoscute if recunoscute else None,
                "oprite_la_limita": sum(1 for x in xs if x["evaluare"]["trunchiat"]),
                "tokeni_prompt_medie": statistics.mean(z["tokeni_prompt"] for z in r),
                "tokeni_completare_medie": statistics.mean(z["tokeni_completare"] for z in r),
                "durata_medie_s": statistics.mean(z["durata_s"] for z in r),
                "tokeni_s_medie": statistics.mean(vit) if vit else None,
                "limba": dict(Counter(x["evaluare"]["limba"]["clasa"] for x in xs)),
                "raspunsuri_cu_sedila": sum(1 for z in lt if z["st_sedila"] > 0),
                "raspunsuri_cu_virgula": sum(1 for z in lt if z["st_virgula"] > 0),
                "raspunsuri_cu_diacritice": sum(1 for z in lt if z["st_virgula"] + z["st_sedila"] + z["aai"] > 0)}
    return tab


def semnale(desc: dict, modele: list[str]) -> dict:
    """C11: plafon pe fiecare comparatie, podea pe fiecare conditie; prag pe modele scalat cu N."""
    k_min = math.ceil(5 * len(modele) / 7)

    def acur(m, c):
        d = desc[f"{m}|{c}"]
        return d["acuratete_pct"] / 100 if d["n"] else None
    out = {"prag_modele": k_min}
    for c1, c2 in (("A", "B"), ("A", "C")):
        pl = [m for m in modele if all(acur(m, c) is not None and acur(m, c) >= PRAG_PLAFON for c in (c1, c2))]
        out[f"plafon_{c1}-{c2}"] = {"modele": pl, "semnal": len(pl) >= k_min}
    for c in C.CONDITII:
        out[f"podea_{c}"] = [m for m in modele if acur(m, c) is not None and acur(m, c) < PRAG_PODEA]
    return out


def calculeaza(octeti: bytes, invalide_def: int, numar_plan: int) -> tuple[dict, list[str], str]:
    modele, straturi, sarcini = cadru()
    rulari = C.jsonl_din_octeti(octeti)
    valide = {x["id_rulare"]: x for x in rulari if x["stare"] == "VALIDA"}
    afectat_global = invalide_def / numar_plan > PRAG_AFECTAT_GLOBAL
    rez = {"sha256_manifest": verifica.sha_manifest(), "sha256_rulari": C.sha256_bytes(octeti),
           "modele": modele, "rulari_plan": numar_plan, "invalide_definitiv": invalide_def,
           "afectat_de_infrastructura": afectat_global, "prag_pp": ST.PRAG_PP,
           "bootstrap": {"b": ST.B_BOOTSTRAP, "seed": ST.SEED_BOOTSTRAP, "unitate": "sablon",
                         "stratificat": {t: len(v) for t, v in straturi.items()}},
           "comparatii": {}}
    linii = ["# Rezultatele rulării principale", "",
             f"Modele: {', '.join(modele)} ({len(modele)}). Rulări în plan: {numar_plan}; invalide definitiv: "
             f"{invalide_def}" + (" — **rezultat afectat de infrastructură (peste 5%)**" if afectat_global else "")
             + ".", "",
             f"Prag de relevanță practică: ±{ST.PRAG_PP:g} pp. Interval: percentile 95%, bootstrap pe șabloane, "
             f"stratificat pe tip ({ST.B_BOOTSTRAP} eșantioane). Inferența privește acest set fix de modele și "
             "aceste familii de sarcini.", ""]
    for c1, c2, nume, etichete in COMPARATII:
        pr, numar = perechi(valide, sarcini, modele, c1, c2)
        r = ST.bootstrap(ST.diferente_pe_sablon(pr), modele, straturi)
        afectate = [m for m in modele if numar[m]["pierdute"] / numar[m]["planificate"] > PRAG_AFECTAT_CELULA]
        v = ST.verdict(r["estimare"], r["ic95"])
        if afectate and v != "neestimabil":                                                        # C09
            v_final = "afectat"
            text = (f"afectat de date lipsă (peste 5% perechi pierdute la {', '.join(afectate)}): fără verdict "
                    "confirmator; estimarea e descriptivă")
        elif v == "neestimabil":
            v_final, text = v, "neestimabil: cel puțin un model nu are nicio pereche; fără verdict confirmator"
        else:
            v_final, text = v, etichete.get(v, v)
        extreme = limite_extreme(valide, sarcini, modele, c1, c2)
        bloc = {"descriere": nume, "estimare_pp": r["estimare"], "ic95_pp": r["ic95"], "verdict": v_final,
                "verdict_text": text, "replici_neestimabile": r["replici_neestimabile"],
                "modele_afectate": afectate, "limite_extreme_pp": extreme, "pe_model_descriptiv": {}}
        linii += [f"## Comparația {nume}", "",
                  f"**Verdict comun (media pe {len(modele)} modele): {text}** — diferența "
                  f"{_fmt(r['estimare'])} pp, IC95% {_ic(r['ic95'])}."
                  + (f" Replici bootstrap neestimabile: {r['replici_neestimabile']}." if r["replici_neestimabile"]
                     else ""), "",
                  "Sensibilitatea la perechile pierdute (rezultatele lipsă completate în favoarea fiecărei condiții, "
                  "descriptiv): " + "; ".join(f"{k} {_fmt(v)} pp" for k, v in extreme.items()) + ".", "",
                  "Pe model (descriptiv, fără corecție pentru comparații multiple; media comună nu spune că fiecare "
                  "model se comportă la fel):", "",
                  "| Model | planificate | perechi | pierdute | discordante (+/−) | diferența (pp) | IC95% | "
                  "verdict descriptiv |", "|---|---|---|---|---|---|---|---|"]
        for m in modele:
            pm = r["pe_model"][m]
            plus = sum(1 for t in pr[m].values() for x, y in t if x > y)
            minus = sum(1 for t in pr[m].values() for x, y in t if x < y)
            vm = ST.verdict(pm["estimare"], pm["ic95"])
            bloc["pe_model_descriptiv"][m] = {**pm, **numar[m], "discordante_plus": plus, "discordante_minus": minus,
                                              "verdict": vm}
            linii.append(f"| {m} | {numar[m]['planificate']} | {numar[m]['perechi']} | {numar[m]['pierdute']} | "
                         f"{plus}/{minus} | {_fmt(pm['estimare'])} | {_ic(pm['ic95'])} | {etichete.get(vm, vm)} |")
        bloc["exploratoriu_pe_tip"] = {}
        for tip, sab in straturi.items():
            e, _ = ST.estimare(ST.diferente_pe_sablon(pr), modele, sab)
            bloc["exploratoriu_pe_tip"][tip] = e
        linii += ["", "Exploratoriu, pe tip de sarcină (fără interval): " +
                  "; ".join(f"{t} {_fmt(e)} pp" for t, e in bloc["exploratoriu_pe_tip"].items()), ""]
        rez["comparatii"][f"{c1}-{c2}"] = bloc

    desc = descriptive(valide, modele)
    rez["descriptive"] = desc
    rez["semnale_plafon_podea"] = sem = semnale(desc, modele)
    linii += ["## Semnalele de plafon și de podea (descriptive, PROTOCOL 7.3)", ""]
    for k, v in sem.items():
        if k != "prag_modele":
            linii.append(f"- {k}: {v}")
    linii += ["", "## Descriptive (C01, Q20, Q24, Q25)", "",
              "| Model | Cond. | n | acuratețe | literă recunoscută | acuratețe printre recunoscute | fără format | "
              "oprite la limită | tokeni prompt | tokeni răspuns | tokeni/s | română | engleză | amestec | "
              "cu sedilă | cu diacritice |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for cheie, d in desc.items():
        m, c = cheie.split("|")
        if not d["n"]:
            linii.append(f"| {m} | {c} | 0 |" + " – |" * 13)
            continue
        linii.append(
            f"| {m} | {c} | {d['n']} | {_fmt(d['acuratete_pct'], semn=False)}% | "
            f"{_fmt(d['litera_recunoscuta_pct'], semn=False)}% | "
            f"{_fmt(d['acuratete_printre_recunoscute_pct'], semn=False)}% | {d['categorii'].get('fara_format', 0)} | "
            f"{d['oprite_la_limita']} | {d['tokeni_prompt_medie']:.0f} | {d['tokeni_completare_medie']:.0f} | "
            f"{_fmt(d['tokeni_s_medie'], semn=False)} | {d['limba'].get('romana', 0)} | {d['limba'].get('engleza', 0)} | "
            f"{d['limba'].get('amestec', 0)} | {d['raspunsuri_cu_sedila']} | {d['raspunsuri_cu_diacritice']} |")
    return rez, linii, esantion_csv(valide, sarcini)


def esantion_csv(valide: dict[str, dict], sarcini: dict) -> str:
    """PROTOCOL 9.1: 5 raspunsuri pe model si conditie, seed fix; coloane pentru acordul cu oracolul, concordanta
    explicatie-litera si raspunsurile corecte fara marcaj (C01, C04)."""
    rng = random.Random(SEED_ESANTION)
    pe_celula = defaultdict(list)
    for x in valide.values():
        pe_celula[(x["model"], x["conditie"])].append(x)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id_rulare", "model", "conditie", "litera_corecta", "litera_extrasa", "categorie", "limba",
                "acord_cu_oracolul (da/nu)", "explicatia_concorda_cu_litera (da/nu)",
                "raspuns_corect_fara_marcaj (da/nu)", "limba_corecta (da/nu)", "observatie", "raspuns"])
    for cheie in sorted(pe_celula):
        xs = sorted(pe_celula[cheie], key=lambda x: x["id_rulare"])
        for x in rng.sample(xs, min(ESANTION_PE_CELULA, len(xs))):
            ev = x["evaluare"]
            w.writerow([x["id_rulare"], x["model"], x["conditie"], sarcini[x["sarcina"]]["corect"], ev["litera"] or "",
                        ev["categorie"], ev["limba"]["clasa"], "", "", "", "", "", x["rezultat"]["raspuns"]])
    return buf.getvalue()


def publica(iesiri: dict[str, bytes]) -> None:
    """Scrie toate iesirile ca .tmp, le redenumeste, apoi scrie indicatorul cu digesturile lor (ultimul)."""
    d = C.REZULTATE / FAZA
    d.mkdir(parents=True, exist_ok=True)
    for nume, b in iesiri.items():
        tmp = d / (nume + ".tmp")
        with tmp.open("wb") as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
    for nume in iesiri:
        os.replace(d / (nume + ".tmp"), d / nume)
    C.scrie_json(d / INDICATOR, {"ora_utc": C.acum(), "sha256_manifest": verifica.sha_manifest(),
                                 "iesiri": {n: C.sha256_bytes(b) for n, b in iesiri.items()}})


def analiza(verifica_tag: bool = True) -> int:
    if (C.REZULTATE / FAZA / INDICATOR).exists():
        print("OPRIT: analiza a fost deja publicata; se executa o singura data.")
        return 2
    probleme = verifica.verifica_sums()
    if probleme:
        print("OPRIT: fisierele difera de versiunea inghetata:\n  " + "\n  ".join(probleme))
        return 2
    manifest = verifica.sha_manifest()
    probleme = porti.sesiuni_principale(manifest) + (porti.tag_inghetare() if verifica_tag else [])
    if probleme:
        print("OPRIT: " + "\n  ".join(probleme))
        return 2
    octeti = C.cale_rulari(FAZA).read_bytes() if C.cale_rulari(FAZA).exists() else b""
    pc = verifica.verifica_checkpoint(FAZA, exact=True, octeti=octeti)
    if pc:
        print("OPRIT: " + "; ".join(pc))
        return 2
    ok, probleme, numar = verifica.integritate(FAZA, octeti)
    if not ok:
        print("OPRIT: probleme de integritate:\n  " + "\n  ".join(probleme))
        return 1
    st = verifica.stare_plan(FAZA, C.jsonl_din_octeti(octeti))
    if not verifica.plan_incheiat(st):
        print(f"OPRIT: planul principal nu este incheiat: {numar}")
        return 2
    invalide_def = sum(1 for v in st.values() if v == "invalida_definitiv")
    rez, linii, csv_text = calculeaza(octeti, invalide_def, len(st))
    publica({"rezultate.json": (json.dumps(rez, ensure_ascii=False, indent=1) + "\n").encode("utf-8"),
             "rezumat.md": ("\n".join(linii) + "\n").encode("utf-8"),
             "esantion_validare.csv": ("﻿" + csv_text).encode("utf-8")})
    print("\n".join(linii))
    return 0


def main(verifica_tag: bool = True) -> int:
    with C.Rezervare("analiza") as r:
        if r is None:
            print(C.MESAJ_REZERVAT)
            return 2
        return analiza(verifica_tag)


if __name__ == "__main__":
    sys.exit(main())
