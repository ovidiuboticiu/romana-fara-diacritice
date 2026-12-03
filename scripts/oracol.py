"""Scorarea determinista (PROTOCOL 3.4) si masurile descriptive din raspunsuri (Q24, Q25).

Masura principala: `corect` = litera extrasa din raspuns este litera variantei corecte.
Textul se normalizeaza la NFC doar pentru evaluare (textul brut ramane neschimbat in jurnal).
Decide ULTIMUL marcaj „RĂSPUNS:” / „RASPUNS:” / „RĂSPUNSUL:” / „ANSWER:” din raspuns (orice conditie; marcajul
e cuvant separat, cu orice majuscule, cu sau fara bold Markdown). Dupa ultimul marcaj trebuie sa urmeze o singura
litera A-D (majuscula; minuscula doar daca e urmata de sfarsit de rand sau de punctuatie), eventual in paranteze,
urmata de punct, paranteza sau text. Daca dupa ultimul marcaj urmeaza altceva (o litera E, nimic, sau doua litere
de tipul „A/B”, „A sau B”), raspunsul este `fara_format`, chiar daca un marcaj anterior avea o litera valida.
Categoriile, exclusive, in ordinea aplicarii:
- `trunchiat`   - raspunsul s-a oprit la limita de tokeni (finish_reason = "length") si nu are litera valida;
- `fara_format` - nicio litera valida dupa ultimul marcaj (sau niciun marcaj);
- `corect` / `gresit` - dupa litera extrasa.
`trunchiat` si `fara_format` sunt esecuri (corect = False), numarate separat (L22).
"""
from __future__ import annotations

import re
import unicodedata

_MARCAJ = re.compile(r"(?<![^\W_])(?:\*\*|__)?(?:R[ĂA]SPUNS(?:UL)?|ANSWER)(?:\*\*|__)?\s*(?:\*\*|__)?\s*[:：]",
                     re.IGNORECASE)
_LITERA = re.compile(
    r"\s*(?:\*\*|__)?\s*[\(\[]?\s*(?:([ABCD])(?![\w])|([abcd])(?=\s*(?:$|[.)\]*_])))"
    r"(?!\s*(?:/|,|\+|&|\bsau\b|\bor\b|\bși\b|\bsi\b|\band\b)\s*\(?[A-Da-d](?![\w]))", re.MULTILINE)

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


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text or "")


def extrage_litera(text: str) -> str | None:
    t = _nfc(text)
    marcaje = list(_MARCAJ.finditer(t))
    if not marcaje:
        return None
    m = _LITERA.match(t, marcaje[-1].end())
    if m is None:
        return None
    return (m.group(1) or m.group(2)).upper()


def _fara_diacritice(text: str) -> str:
    t = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in t if unicodedata.category(ch) != "Mn")


def text_fara_marcaj(text: str) -> str:
    """Raspunsul fara marcajul final, pentru masurile de limba: pe fiecare rand cu marcaj se taie de la marcaj
    pana la capatul randului; textul dinaintea marcajului de pe acelasi rand ramane (corectura dupa pilot)."""
    randuri = []
    for r in _nfc(text).splitlines():
        m = _MARCAJ.search(r)
        randuri.append(r[:m.start()] if m else r)
    return "\n".join(randuri)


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
