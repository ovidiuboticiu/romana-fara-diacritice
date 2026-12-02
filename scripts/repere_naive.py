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

import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun as C  # noqa: E402
import prompturi as P  # noqa: E402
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


def repere(set_sarcini: str) -> dict:
    sarcini = list(C.incarca_sarcini(set_sarcini).values())
    rez = {}
    for limba in ("ro", "en"):
        scor = defaultdict(float)
        for s in sarcini:
            corect = P.LITERE.index(s["corect"])
            for nume, alegere in strategii(s, limba).items():
                # fara alegere posibila: strategia ghiceste (asteptare 25%)
                scor[nume] += 0.25 if alegere is None else float(alegere == corect)
        rez[limba] = {k: round(100 * v / len(sarcini), 1) for k, v in scor.items()}
        rez[limba]["la întâmplare (așteptare)"] = 25.0
    diac = [P.numar_diacritice(P.text_mesaj(s, "A")) for s in sarcini]
    return {"sarcini": len(sarcini), "repere_pct": rez,
            "diacritice_pe_sarcina": {"min": min(diac), "mediana": statistics.median(diac), "max": max(diac)}}


def ambiguitati() -> dict[str, list[str]]:
    harta = defaultdict(set)
    for set_s in ("principal", "pilot"):
        for s in C.incarca_sarcini(set_s).values():
            for w in re.findall(r"[\wăâîșțĂÂÎȘȚ-]+", P.text_mesaj(s, "A").lower()):
                harta[P.fara_diacritice(w)].add(w)
    return {k: sorted(v) for k, v in sorted(harta.items()) if len(v) > 1}


def main() -> int:
    out = {"principal": repere("principal"), "pilot": repere("pilot"), "cuvinte_ambigue_in_B": ambiguitati()}
    C.scrie_json(C.REZULTATE / "repere_naive.json", out)
    linii = ["# Reperele strategiilor naive (L27)", ""]
    for set_s in ("principal", "pilot"):
        r = out[set_s]
        linii += [f"## Setul {set_s} ({r['sarcini']} {de(r['sarcini'])}sarcini)", "", "| Strategie | RO (A, B) | EN (C) |",
                  "|---|---|---|"]
        for k in r["repere_pct"]["ro"]:
            linii.append(f"| {k} | {r['repere_pct']['ro'][k]}% | {r['repere_pct']['en'][k]}% |")
        d = r["diacritice_pe_sarcina"]
        linii += ["", f"Diacritice pe sarcină în condiția A: minimum {d['min']}, mediana {d['mediana']}, "
                      f"maximum {d['max']}.", ""]
    linii += ["## Cuvinte care devin identice prin eliminarea diacriticelor (tot materialul)", "",
              "; ".join(f"{k}: {', '.join(v)}" for k, v in out["cuvinte_ambigue_in_B"].items()), ""]
    C.scrie_atomic(C.REZULTATE / "repere_naive.md", "\n".join(linii) + "\n")
    print("\n".join(linii))
    return 0


if __name__ == "__main__":
    sys.exit(main())
