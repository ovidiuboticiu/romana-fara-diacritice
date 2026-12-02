"""Reperele strategiilor naive (PROTOCOL 3.6; L27) si verificarile descriptive ale materialului.

python scripts/repere_naive.py

Calculeaza, pe setul principal si pe cel al pilotului, acuratetea unor strategii care nu inteleg sarcina:
alegere la intamplare (asteptare), mereu aceeasi litera, varianta cea mai lunga, varianta cu cea mai mare / cea mai
mica valoare numerica, prima / ultima varianta care apare literal in text, varianta care NU apare in text.
Mai scrie: numarul de diacritice pe sarcina (A), cuvintele care devin ambigue doar prin eliminarea diacriticelor
(in tot materialul). Tokenii se masoara in pilot, nu aici.
Rezultatul: rezultate/repere_naive.json si rezultate/repere_naive.md.
"""
from __future__ import annotations

import random
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import prompturi as P  # noqa: E402
import sabloane as S  # noqa: E402
from sabloane import de  # noqa: E402

_NUM = re.compile(r"\d+")


def _val(o: str) -> int | None:
    n = _NUM.findall(o.replace(":", ""))
    return int(n[0]) if n else None


def _pozitie(text: str, o: str) -> int | None:
    i = text.lower().find(o.lower())
    return None if i < 0 else i


def strategii(s: dict, limba: str) -> dict[str, int | None]:
    parte = s[limba]
    o = parte["optiuni"]
    text = parte["text"]
    out = {f"mereu {L}": i for i, L in enumerate(P.LITERE)}
    out["cea mai lungă"] = max(range(4), key=lambda i: (len(o[i]), -i))
    vals = [_val(x) for x in o]
    if all(v is not None for v in vals):
        out["cea mai mare valoare"] = max(range(4), key=lambda i: vals[i])
        out["cea mai mică valoare"] = min(range(4), key=lambda i: vals[i])
    else:
        out["cea mai mare valoare"] = out["cea mai mică valoare"] = None
    poz = [_pozitie(text, x) for x in o]
    prezente = [i for i in range(4) if poz[i] is not None]
    out["prima din text"] = min(prezente, key=lambda i: poz[i]) if prezente else None
    out["ultima din text"] = max(prezente, key=lambda i: poz[i]) if prezente else None
    absente = [i for i in range(4) if poz[i] is None]
    out["singura absentă din text"] = absente[0] if len(absente) == 1 else None
    return out


def _varianta_b(s: dict) -> dict:
    """Sarcina vazuta in conditia B: textul si variantele romanesti fara diacritice."""
    ro = s["ro"]
    return {**s, "ro": {"text": P.fara_diacritice(ro["text"]), "intrebare": P.fara_diacritice(ro["intrebare"]),
                        "optiuni": [P.fara_diacritice(o) for o in ro["optiuni"]]}}


def _scor(sarcini: list[dict], conditie: str) -> dict[str, float]:
    """Acuratetea fiecarei strategii; fara alegere posibila, strategia ghiceste (asteptare 25%)."""
    scor = defaultdict(float)
    for s in sarcini:
        corect = P.LITERE.index(s["corect"])
        x, limba = (s, "ro") if conditie == "A" else ((_varianta_b(s), "ro") if conditie == "B" else (s, "en"))
        for nume, alegere in strategii(x, limba).items():
            scor[nume] += 0.25 if alegere is None else float(alegere == corect)
    return {k: round(100 * v / len(sarcini), 1) for k, v in scor.items()}


def repere(set_sarcini: str) -> dict:
    sarcini = list(C.incarca_sarcini(set_sarcini).values())
    rez = {c: {**_scor(sarcini, c), "la întâmplare (așteptare)": 25.0} for c in C.CONDITII}
    pe_tip = {t: {c: _scor([s for s in sarcini if s["tip"] == t], c) for c in C.CONDITII}
              for t in sorted({s["tip"] for s in sarcini})}
    pe_sablon = {}
    for t in sorted({s["sablon"] for s in sarcini}):
        xs = [s for s in sarcini if s["sablon"] == t]
        sc = {c: _scor(xs, c) for c in C.CONDITII}
        pe_sablon[t] = {c: max(v.values()) for c, v in sc.items()}
        pe_sablon[t]["strategia_maxima_A"] = max(sc["A"], key=sc["A"].get)
    diac = [P.numar_diacritice(P.text_mesaj(s, "A")) for s in sarcini]
    return {"sarcini": len(sarcini), "repere_pct": rez, "pe_tip_pct": pe_tip, "maxim_pe_sablon_pct": pe_sablon,
            "diacritice_pe_sarcina": {"min": min(diac), "mediana": statistics.median(diac), "max": max(diac)}}


STRATEGII_DE_CONTINUT = ("cea mai lungă", "cea mai mare valoare", "cea mai mică valoare", "prima din text",
                         "ultima din text", "singura absentă din text")
INSTANTE_SISTEMATIC = 300


def verificare_sistematica() -> dict[str, dict[str, float]]:
    """Pe 300 de instante noi ale fiecarui sablon (seed-uri separate de cele ale experimentului, variante
    amestecate), acuratetea strategiilor de continut. Arata scurtaturile construite in sablon, nu zgomotul celor 6
    instante. Se raporteaza strategiile care depasesc 40%."""
    out = {}
    for sid, (_, fn) in {**S.SABLOANE, **S.SABLOANE_PILOT}.items():
        scor = defaultdict(float)
        for k in range(INSTANTE_SISTEMATIC):
            rng = random.Random(f"repere|{sid}|{k}")
            inst = fn(rng)
            perm = list(range(4))
            rng.shuffle(perm)
            x = {lb: {**inst[lb], "optiuni": [inst[lb]["optiuni"][i] for i in perm]} for lb in ("ro", "en")}
            corect = perm.index(inst["corect"])
            for limba in ("ro", "en"):
                st = strategii(x, limba)
                for nume in STRATEGII_DE_CONTINUT:
                    scor[(limba, nume)] += 0.25 if st[nume] is None else float(st[nume] == corect)
        peste = {f"{nume} ({limba})": round(100 * v / INSTANTE_SISTEMATIC, 1) for (limba, nume), v in scor.items()
                 if v / INSTANTE_SISTEMATIC > 0.40}
        if peste:
            out[sid] = peste
    return out


def ambiguitati() -> dict[str, list[str]]:
    harta = defaultdict(set)
    for set_s in ("principal", "pilot"):
        for s in C.incarca_sarcini(set_s).values():
            for w in re.findall(r"[\wăâîșțĂÂÎȘȚ-]+", P.text_mesaj(s, "A").lower()):
                harta[P.fara_diacritice(w)].add(w)
    return {k: sorted(v) for k, v in sorted(harta.items()) if len(v) > 1}


def main() -> int:
    out = {"principal": repere("principal"), "pilot": repere("pilot"), "cuvinte_ambigue_in_B": ambiguitati(),
           "verificare_sistematica": verificare_sistematica(),
           "nota": "Strategiile folosesc cautarea literala a variantei in text; cand nu se aplica, ghicesc (25%). "
                   "Nu sunt limite superioare ale tuturor strategiilor superficiale."}
    C.scrie_json(C.REZULTATE / "repere_naive.json", out)
    linii = ["# Reperele strategiilor naive (L27, C10)", "", out["nota"], ""]
    for set_s in ("principal", "pilot"):
        r = out[set_s]
        linii += [f"## Setul {set_s} ({r['sarcini']} {de(r['sarcini'])}sarcini)", "",
                  "| Strategie | A | B | C |", "|---|---|---|---|"]
        for k in r["repere_pct"]["A"]:
            linii.append(f"| {k} | " + " | ".join(f"{r['repere_pct'][c][k]}%" for c in C.CONDITII) + " |")
        linii += ["", "Cea mai bună strategie banală, pe tip:", "", "| Tip | A | B | C |", "|---|---|---|---|"]
        for t, v in r["pe_tip_pct"].items():
            linii.append(f"| {t} | " + " | ".join(f"{max(v[c].values())}% ({max(v[c], key=v[c].get)})"
                                                  for c in C.CONDITII) + " |")
        linii += ["", "Cea mai bună dintre cele 11 strategii, pe șablon (doar unde depășește 40% în A). Pe 6 instanțe, "
                      "maximul a 11 strategii e umflat de întâmplare; scurtăturile reale sunt în secțiunea "
                      "„Verificarea sistematică”.", ""]
        peste = {t: v for t, v in r["maxim_pe_sablon_pct"].items() if v["A"] > 40}
        linii += [f"- {t}: A {v['A']}%, B {v['B']}%, C {v['C']}% ({v['strategia_maxima_A']})" for t, v in peste.items()]
        linii += [] if peste else ["- niciunul"]
        d = r["diacritice_pe_sarcina"]
        linii += ["", f"Diacritice pe sarcină în condiția A: minimum {d['min']}, mediana {d['mediana']}, "
                      f"maximum {d['max']}.", ""]
    linii += ["## Verificarea sistematică a scurtăturilor (300 de instanțe noi pe șablon)", "",
              "Strategiile de conținut care depășesc 40% (așteptarea la întâmplare: 25%):", ""]
    vs = out["verificare_sistematica"]
    linii += [f"- {t}: " + ", ".join(f"{k} {v}%" for k, v in d.items()) for t, d in vs.items()] or ["- niciuna"]
    linii += [""]
    linii += ["## Cuvinte care devin identice prin eliminarea diacriticelor (tot materialul)", "",
              "Lista inventariază doar formele prezente efectiv în material, nu toate interpretările posibile ale "
              "unui cuvânt fără diacritice.", "",
              "; ".join(f"{k}: {', '.join(v)}" for k, v in out["cuvinte_ambigue_in_B"].items()), ""]
    C.scrie_atomic(C.REZULTATE / "repere_naive.md", "\n".join(linii) + "\n")
    # C02: cate o instanta din fiecare sablon, in conditia B, pentru citirea de catre autor ca text autonom
    b = ["# Material de citit în condiția B (C02)", "",
         "Câte o instanță din fiecare șablon, exact cum o vede modelul în condiția B. Citește-o ca pe un text "
         "autonom și confirmă că varianta corectă e aceeași și că nu devin apărabile mai multe variante.", ""]
    for set_s in ("principal", "pilot"):
        vazute = set()
        for s in sorted(C.incarca_sarcini(set_s).values(), key=lambda x: x["id"]):
            if s["sablon"] in vazute:
                continue
            vazute.add(s["sablon"])
            b += [f"## {s['id']} ({set_s}) — varianta corectă: {s['corect']}", "", "```",
                  P.text_mesaj(s, "B"), "```", ""]
    C.scrie_atomic(C.REZULTATE / "material_B_de_citit.md", "\n".join(b) + "\n")
    print("\n".join(linii))
    return 0


if __name__ == "__main__":
    sys.exit(main())
