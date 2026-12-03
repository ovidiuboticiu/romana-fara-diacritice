"""Citirea antetului GGUF, pe un fisier sintetic (scripts/modele_gguf.py)."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import comun as C  # noqa: E402
import modele_gguf as G  # noqa: E402


def _s(t: str) -> bytes:
    b = t.encode("utf-8")
    return struct.pack("<Q", len(b)) + b


def gguf(sablon: str | None) -> bytes:
    kv = [_s("general.architecture") + struct.pack("<I", 8) + _s("mistral3"),
          _s("general.file_type") + struct.pack("<I", 4) + struct.pack("<I", 15),
          _s("tokenizer.ggml.tokens") + struct.pack("<IIQ", 9, 8, 3) + _s("a") + _s("ș") + _s("c"),
          _s("tokenizer.ggml.scores") + struct.pack("<IIQ", 9, 6, 3) + struct.pack("<fff", 0, 1, 2)]
    if sablon is not None:
        kv.append(_s("tokenizer.chat_template") + struct.pack("<I", 8) + _s(sablon))
    return b"GGUF" + struct.pack("<IQQ", 3, 0, len(kv)) + b"".join(kv) + b"\0" * 64


class TestGGUF(unittest.TestCase):
    def test_metadate_si_sablon(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.gguf"
            p.write_bytes(gguf("{{ bos_token }}[SYSTEM_PROMPT]Ești…"))
            md = G.metadate(p)
            self.assertEqual(md["gguf_versiune"], 3)
            self.assertEqual(md["general.architecture"], "mistral3")
            self.assertEqual(md["general.file_type"], 15)
            self.assertEqual(md["tokenizer.chat_template"], "{{ bos_token }}[SYSTEM_PROMPT]Ești…")
            self.assertEqual(G.sha256(p, bloc=7), hashlib.sha256(p.read_bytes()).hexdigest())

    def test_fisier_invalid_sau_trunchiat(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.gguf"
            p.write_bytes(b"NOPE" + b"\0" * 20)
            with self.assertRaises(G.EroareGGUF):
                G.metadate(p)
            p.write_bytes(gguf("abc")[:60])
            with self.assertRaises(G.EroareGGUF):
                G.metadate(p)

    def test_cautare_si_raport(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as r:
            vechi = C.REZULTATE
            C.REZULTATE = Path(r)
            try:
                dosar = Path(d)
                for i, mid in enumerate(C.MODELE.values()):
                    sub = dosar / "lmstudio-community" / f"m{i}"
                    sub.mkdir(parents=True)
                    (sub / f"{mid}-Q4_K_M.gguf").write_bytes(gguf(f"sablon {i}"))
                    (sub / f"mmproj-{mid}-Q4_K_M.gguf").write_bytes(gguf(None))
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(G.main(["--dosar", str(dosar)]), 0)
                rez = json.loads((Path(r) / "modele_gguf.json").read_text(encoding="utf-8"))
                self.assertEqual(set(rez["modele"]), set(C.MODELE))
                self.assertEqual(rez["probleme"], [])
                primul = next(iter(C.MODELE))
                self.assertEqual((Path(r) / "sabloane_chat" / f"{primul}.jinja").read_text(encoding="utf-8"),
                                 "sablon 0")
                # Un model fara fisier -> cod 1 si problema raportata.
                next(dosar.rglob(f"{C.MODELE[primul]}-Q4_K_M.gguf")).unlink()
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(G.main(["--dosar", str(dosar)]), 1)
            finally:
                C.REZULTATE = vechi


if __name__ == "__main__":
    unittest.main()
