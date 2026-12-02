"""Scorarea determinista (PROTOCOL 3.4) si masurile descriptive din raspunsuri (Q24, Q25).

Masura principala: `corect` = litera extrasa din raspuns este litera variantei corecte.
Litera se extrage din ULTIMA aparitie a marcajului „RĂSPUNS:” / „RASPUNS:” / „ANSWER:” (orice conditie, orice
majuscule, cu sau fara bold Markdown, paranteze sau punct dupa litera), urmata de una dintre literele A-D.
Categoriile, exclusive, in ordinea aplicarii:
- `trunchiat`   - raspunsul s-a oprit la limita de tokeni (finish_reason = "length") si nu are marcaj valid;
- `fara_format` - nu exista niciun marcaj urmat de o litera A-D;
- `corect` / `gresit` - dupa litera extrasa.
`trunchiat` si `fara_format` sunt esecuri (corect = False), numarate separat (L22).
"""
from __future__ import annotations

import re
import unicodedata

_MARCAJ = re.compile(
    r"(?:\*\*|__)?\s*(?:R[ĂAăa]SPUNS(?:UL)?|ANSWER)\s*(?:\*\*|__)?\s*[:：]\s*(?:\*\*|__)?\s*[\(\[]?\s*([ABCD])\b",
    re.IGNORECASE)

# Litere romanesti: virgula dedesubt (corecte) si sedila (gresite) - Q25
VIRGULA = {"ș": "s", "ț": "t", "Ș": "S", "Ț": "T"}
SEDILA = {"ş": "s", "ţ": "t", "Ş": "S", "Ţ": "T"}
ALTE_DIACRITICE = set("ăâîĂÂÎ")

# Cuvinte-marcaj pentru limba raspunsului (Q24). Doar cuvinte care nu exista in cealalta limba (de aceea lipsesc
# „are”, „total”, „in”) si nu apar in
# numele din sarcini; comparatia se face pe textul fara diacritice si cu litere mici.
CUVINTE_RO = {"si", "este", "sunt", "care", "pentru", "din", "cu", "pe", "nu", "ca", "lui", "deci", "dupa",
              "mai", "fiecare", "doar", "trebuie", "varianta", "raspunsul", "rezulta", "adica", "fost", "zile",
              "deoarece", "pentru", "cel", "cea", "iar", "sau", "aceasta", "acest", "ramane"}
CUVINTE_EN = {"the", "and", "is", "of", "to", "for", "with", "which", "that", "this", "has", "have",
              "not", "so", "therefore", "because", "each", "only", "must", "option", "answer", "after", "was",
              "days", "hours", "its", "their", "they", "be", "it", "by", "from", "correct"}
_CUVANT = re.compile(r"[a-z]+")


def extrage_litera(text: str) -> str | None:
    gasite = _MARCAJ.findall(text or "")
    return gasite[-1].upper() if gasite else None


def _fara_diacritice(text: str) -> str:
    t = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in t if unicodedata.category(ch) != "Mn")


def text_fara_marcaj(text: str) -> str:
    """Raspunsul fara randul (randurile) cu marcajul final, pentru masurile de limba."""
    return "\n".join(r for r in (text or "").splitlines() if not _MARCAJ.search(r))


def limba(text: str) -> dict:
    """Clasificarea limbii raspunsului (fara randul cu marcajul): romana / engleza / amestec / nedeterminat.
    `amestec` = ambele limbi au cel putin 2 cuvinte-marcaj si limba minoritara are cel putin 20% din ele."""
    cuv = _CUVANT.findall(_fara_diacritice(text_fara_marcaj(text)).lower())
    ro = sum(1 for c in cuv if c in CUVINTE_RO)
    en = sum(1 for c in cuv if c in CUVINTE_EN)
    if ro == 0 and en == 0:
        cls = "nedeterminat"
    elif min(ro, en) >= 2 and min(ro, en) / (ro + en) >= 0.2:
        cls = "amestec"
    else:
        cls = "romana" if ro >= en else "engleza"
    return {"clasa": cls, "marcaje_ro": ro, "marcaje_en": en}


def litere_romanesti(text: str) -> dict:
    t = text_fara_marcaj(text)
    return {"st_virgula": sum(1 for ch in t if ch in VIRGULA),
            "st_sedila": sum(1 for ch in t if ch in SEDILA),
            "aai": sum(1 for ch in t if ch in ALTE_DIACRITICE)}


def evalueaza(sarcina: dict, rezultat: dict) -> dict:
    text = rezultat.get("raspuns") or ""
    litera = extrage_litera(text)
    if litera is None:
        categorie = "trunchiat" if rezultat.get("finish_reason") == "length" else "fara_format"
    else:
        categorie = "corect" if litera == sarcina["corect"] else "gresit"
    return {"litera": litera, "corect": categorie == "corect", "categorie": categorie,
            "trunchiat": rezultat.get("finish_reason") == "length",
            "limba": limba(text), "litere": litere_romanesti(text)}
