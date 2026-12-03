"""Fisierele GGUF ale modelelor: cale, marime, SHA-256 si sablonul de chat implicit (PROTOCOL 4.1, 12; Codex 13).

python scripts/modele_gguf.py [--dosar CALE_MODELE_LM_STUDIO]

Cauta fisierele in dosarul de modele al LM Studio (implicit ~/.lmstudio/models), pentru toate cele 7 modele din
pilot. Sablonul de chat se citeste din metadatele GGUF (tokenizer.chat_template), deci e cel implicit al
modelului; o modificare facuta de mana in LM Studio (Prompt Template) nu se vede aici. Scrie
rezultate/modele_gguf.json si cate un fisier rezultate/sabloane_chat/<model>.jinja.
"""
from __future__ import annotations

import argparse
import hashlib
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import comun as C  # noqa: E402

CHEI = ("general.architecture", "general.name", "general.file_type", "tokenizer.chat_template")
_SCALARI = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i", 6: "<f", 7: "<?", 10: "<Q", 11: "<q", 12: "<d"}


class EroareGGUF(Exception):
    pass


def _citeste(f, n: int) -> bytes:
    b = f.read(n)
    if len(b) != n:
        raise EroareGGUF("fisier GGUF trunchiat")
    return b


def _sir(f) -> bytes:
    (n,) = struct.unpack("<Q", _citeste(f, 8))
    return _citeste(f, n)


def _valoare(f, tip: int, pastreaza: bool):
    if tip in _SCALARI:
        fmt = _SCALARI[tip]
        return struct.unpack(fmt, _citeste(f, struct.calcsize(fmt)))[0]
    if tip == 8:
        b = _sir(f)
        return b.decode("utf-8", "replace") if pastreaza else None
    if tip == 9:
        (sub, n) = struct.unpack("<IQ", _citeste(f, 12))
        if sub in _SCALARI:                                  # tablouri numerice: sarite in bloc
            f.seek(n * struct.calcsize(_SCALARI[sub]), 1)
        else:
            for _ in range(n):
                _valoare(f, sub, False)
        return None
    raise EroareGGUF(f"tip de metadate necunoscut: {tip}")


def metadate(cale: Path) -> dict:
    """Citeste antetul GGUF si intoarce versiunea si cheile din CHEI (cele lipsa nu apar)."""
    with open(cale, "rb") as f:
        if _citeste(f, 4) != b"GGUF":
            raise EroareGGUF(f"{cale}: nu este un fisier GGUF")
        (versiune,) = struct.unpack("<I", _citeste(f, 4))
        if versiune < 2:
            raise EroareGGUF(f"{cale}: versiunea GGUF {versiune} nu e suportata")
        (_tensori, n_kv) = struct.unpack("<QQ", _citeste(f, 16))
        rez = {"gguf_versiune": versiune}
        for _ in range(n_kv):
            cheie = _sir(f).decode("utf-8", "replace")
            (tip,) = struct.unpack("<I", _citeste(f, 4))
            v = _valoare(f, tip, cheie in CHEI)
            if cheie in CHEI:
                rez[cheie] = v
        return rez


def sha256(cale: Path, bloc: int = 8 << 20) -> str:
    h = hashlib.sha256()
    with open(cale, "rb") as f:
        for b in iter(lambda: f.read(bloc), b""):
            h.update(b)
    return h.hexdigest()


def gaseste(dosar: Path, model_id: str) -> list[Path]:
    """Fisierele GGUF Q4_K_M ale modelului (fara proiectorul de imagine mmproj), dupa numele fisierului."""
    tinta = f"{model_id}-{C.CUANTIZARE}.gguf".lower()
    toate = [p for p in dosar.rglob("*.gguf") if not p.name.lower().startswith("mmproj")]
    return sorted(p for p in toate if p.name.lower() == tinta)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dosar", default=str(Path.home() / ".lmstudio" / "models"))
    a = ap.parse_args(argv)
    dosar = Path(a.dosar).expanduser()
    if not dosar.is_dir():
        print(f"OPRIT: dosarul de modele nu exista: {dosar}\nDa-l cu --dosar (LM Studio: My Models, calea de sus).")
        return 2
    iesire, probleme = {"dosar_modele": str(dosar), "modele": {}}, []
    dosar_sabloane = C.REZULTATE / "sabloane_chat"
    for model, mid in C.MODELE.items():
        gasite = gaseste(dosar, mid)
        if len(gasite) != 1:
            probleme.append(f"{model} ({mid}): {len(gasite)} fisiere potrivite "
                            f"{[str(p) for p in gasite] or ''}")
            continue
        p = gasite[0]
        print(f"{model}: {p} ... ", end="", flush=True)
        try:
            md = metadate(p)
        except (EroareGGUF, OSError) as exc:
            probleme.append(f"{model}: {exc}")
            print("EROARE")
            continue
        sablon = md.pop("tokenizer.chat_template", None)
        intrare = {"model_id": mid, "cale": str(p), "cale_relativa": p.relative_to(dosar).as_posix(),
                   "octeti": p.stat().st_size, "sha256": sha256(p), **md,
                   "sablon_chat_gasit": sablon is not None,
                   "sha256_sablon_chat": C.sha256_bytes(sablon.encode("utf-8")) if sablon is not None else None}
        if sablon is not None:
            dosar_sabloane.mkdir(parents=True, exist_ok=True)
            C.scrie_atomic(dosar_sabloane / f"{model}.jinja", sablon)
            intrare["fisier_sablon"] = f"rezultate/sabloane_chat/{model}.jinja"
        else:
            probleme.append(f"{model}: fisierul GGUF nu are tokenizer.chat_template")
        iesire["modele"][model] = intrare
        print(intrare["sha256"][:16])
    iesire["probleme"] = probleme
    C.scrie_json(C.REZULTATE / "modele_gguf.json", iesire)
    print(f"\nScris: {C.REZULTATE / 'modele_gguf.json'}")
    if probleme:
        print("PROBLEME:\n  " + "\n  ".join(probleme))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
