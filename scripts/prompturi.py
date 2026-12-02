"""Textele vazute de model (PROTOCOL 3.3). Un singur mesaj de utilizator, fara prompt de sistem.

- A: sarcina si instructiunea in romana, cu diacritice;
- B: exact textul lui A, cu toate diacriticele eliminate prin `fara_diacritice` (singura diferenta fata de A);
- C: sarcina si instructiunea in engleza, scrise in paralel.

Instructiunea nu contine niciun exemplu de litera (ca modelul sa nu copieze o litera din exemplu, L10).
"""
from __future__ import annotations

CONDITII = ("A", "B", "C")
LITERE = "ABCD"

# diacriticele limbii romane, inclusiv formele cu sedila (care pot aparea doar in raspunsuri)
_HARTA = str.maketrans("ăâîșțşţĂÂÎȘȚŞŢ", "aaistst" + "AAISTST")
DIACRITICE = set("ăâîșțşţĂÂÎȘȚŞŢ")

INSTRUCTIUNE_RO = ("Explică pe scurt, în cel mult două propoziții, apoi scrie pe ultimul rând doar cuvântul "
                   "„RĂSPUNS:” urmat de litera variantei corecte.")
INSTRUCTIUNE_EN = ("Explain briefly, in at most two sentences, then write on the last line only the word "
                   "“ANSWER:” followed by the letter of the correct option.")


def fara_diacritice(text: str) -> str:
    return text.translate(_HARTA)


def numar_diacritice(text: str) -> int:
    return sum(1 for ch in text if ch in DIACRITICE)


def _bloc(parte: dict, eticheta_intrebare: str, eticheta_variante: str, instructiune: str) -> str:
    variante = "\n".join(f"{LITERE[i]}) {o}" for i, o in enumerate(parte["optiuni"]))
    return (f"{parte['text']}\n\n{eticheta_intrebare}: {parte['intrebare']}\n\n{eticheta_variante}:\n{variante}"
            f"\n\n{instructiune}")


def text_mesaj(sarcina: dict, conditie: str) -> str:
    if conditie == "A":
        return _bloc(sarcina["ro"], "Întrebare", "Variante", INSTRUCTIUNE_RO)
    if conditie == "B":
        return fara_diacritice(text_mesaj(sarcina, "A"))
    if conditie == "C":
        return _bloc(sarcina["en"], "Question", "Options", INSTRUCTIUNE_EN)
    raise ValueError(f"conditie necunoscuta: {conditie!r}")


def mesaje(sarcina: dict, conditie: str) -> list[dict]:
    return [{"role": "user", "content": text_mesaj(sarcina, conditie)}]
