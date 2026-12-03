"""Apelurile catre LM Studio si verificarile de provenienta (PROTOCOL 4.1; L05-L08, L15, L32).

- Cererile merg pe /api/v0/chat/completions, care intoarce la fiecare apel si `runtime` (numele si versiunea
  motorului llama.cpp), `model_info` (cuantizarea) si `stats` (timpul pana la primul token, viteza).
- ID-ul modelului se trimite explicit; din fiecare raspuns se salveaza `model` si `system_fingerprint` (daca
  exista); un `model` diferit de cel cerut face rularea INVALIDA (L05).
- Runtime-ul se citeste la fiecare apel; un nume sau o versiune diferita de cea din protocol face rularea INVALIDA
  si opreste sesiunea (L32). Cuantizarea din `model_info` se verifica la fel.
- Modelul incarcat se verifica la inceputul fiecarui bloc prin /api/v0/models (L06).
- Rationamentul se detecteaza la fiecare apel; oricare semn face rularea INVALIDA (L07).
- Toti parametrii de esantionare (cei recomandati de producatorul fiecarei familii) se trimit explicit la fiecare
  apel si se salveaza in rezultat (L08).
- Orice abatere de forma este o eroare de infrastructura, cu diagnostic complet (L15).
"""
from __future__ import annotations

import ctypes
import http.client
import json
import platform
import shutil
import subprocess
import time
import urllib.error
import urllib.request

import comun as C

GAZDA = "http://127.0.0.1:1234"
RUTA_CHAT = "/api/v0/chat/completions"
TIMEOUT_APEL_S = 600
# Esantionarea recomandata de fiecare producator pentru modul fara rationament (decizia autorului, 2 dec. 2026),
# aceeasi in toate conditiile; penalizarea repetitiei oprita (1,0) la toate. Parametrii pe care producatorul nu ii
# fixeaza primesc valorile implicite ale llama.cpp, trimise explicit (L08).
ESANTIONARE_PE_FAMILIE = {
    "qwen3.5": {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0.0, "repeat_penalty": 1.0},
    "gemma-4": {"temperature": 1.0, "top_p": 0.95, "top_k": 64, "min_p": 0.0, "repeat_penalty": 1.0},
    "ministral-3": {"temperature": 0.15, "top_p": 0.95, "top_k": 40, "min_p": 0.05, "repeat_penalty": 1.0},
}


def esantionare(model_id: str) -> dict:
    """Setarile de esantionare ale familiei modelului, dupa prefixul ID-ului LM Studio."""
    for prefix, setari in ESANTIONARE_PE_FAMILIE.items():
        if model_id.startswith(prefix):
            return dict(setari)
    raise ValueError(f"model fara setari de esantionare declarate: {model_id!r}")
MAX_TOKENS = 600                    # fixat dupa pilot: 2 x 300 (cel mai lung raspuns), rotunjit la 50 (L22)
MOTIVE_OPRIRE = ("stop", "length")


class EroareInfrastructura(Exception):
    """Rulare INVALIDA: nu este o greseala a modelului. `detalii` pastreaza diagnosticul complet (L15).
    `opreste` = sesiunea trebuie oprita imediat (de exemplu, runtime schimbat)."""

    def __init__(self, mesaj: str, etapa: str, corp_http: str | None = None, ruta: str = RUTA_CHAT,
                 opreste: bool = False):
        super().__init__(mesaj)
        self.detalii = {"ruta": ruta, "etapa": etapa, "mesaj": mesaj, "corp_http": corp_http}
        self.opreste = opreste


def memorie_sistem() -> dict | None:
    """Incarcarea memoriei fizice (Windows, GlobalMemoryStatusEx). Pe alte sisteme: None."""
    if platform.system() != "Windows":
        return None

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    try:
        st = MEMORYSTATUSEX()
        st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):     # type: ignore[attr-defined]
            return None
        return {"incarcare_pct": int(st.dwMemoryLoad), "total_mb": st.ullTotalPhys // 2 ** 20,
                "disponibil_mb": st.ullAvailPhys // 2 ** 20}
    except (OSError, AttributeError):
        return None


SELECTAT = "\u2713"                 # bifa din coloana SELECTED a `lms runtime ls`


def lms_runtime_ls() -> dict:
    """`lms runtime ls` la pornirea sesiunii (L32). Intoarce iesirea bruta si daca runtime-ul din protocol apare
    in ea, selectat: cod de iesire 0, iar un rand contine elementul exact `nume@versiune` si bifa de selectie.
    Formatul real (LM Studio 0.4.29, observat in pilot): `llama.cpp-win-x86_64-avx2@2.84.0   ✓   GGUF`."""
    exe = shutil.which("lms")
    if exe is None:
        return {"comanda_gasita": False, "iesire": None, "eroare": "comanda lms nu a fost gasita in PATH",
                "runtime_gasit": False}
    try:
        p = subprocess.run([exe, "runtime", "ls"], capture_output=True, timeout=60)
        iesire = (p.stdout + p.stderr).decode("utf-8", "replace")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"comanda_gasita": True, "iesire": None, "eroare": repr(exc), "runtime_gasit": False}
    tinta = f'{C.RUNTIME["name"]}@{C.RUNTIME["version"]}'
    gasit = p.returncode == 0 and any(tinta in rand.split() and SELECTAT in rand.split()
                                      for rand in iesire.splitlines())
    return {"comanda_gasita": True, "iesire": iesire, "eroare": None if p.returncode == 0 else
            f"cod de iesire {p.returncode}", "cod_iesire": p.returncode, "runtime_gasit": gasit}


def get_json(cale: str) -> tuple[dict | None, str | None]:
    """GET informativ. Intoarce (date, None) sau (None, descrierea erorii)."""
    try:
        with urllib.request.urlopen(f"{GAZDA}{cale}", timeout=30) as r:
            corp = r.read()
    except urllib.error.HTTPError as exc:
        return None, f"{cale}: HTTP {exc.code} {exc.reason}: {exc.read().decode('utf-8', 'replace')[:2000]}"
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, http.client.HTTPException) as exc:
        return None, f"{cale}: server inaccesibil ({exc!r})"
    try:
        d = json.loads(corp.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return None, f"{cale}: raspuns necitibil ({exc}): {corp[:2000].decode('utf-8', 'replace')}"
    if not isinstance(d, dict):
        return None, f"{cale}: raspunsul nu este un obiect JSON"
    return d, None


def payload(messages: list[dict], model_id: str, seed: int, max_tokens: int | None = None) -> dict:
    return {"model": model_id, "messages": messages, **esantionare(model_id), "seed": seed,
            "max_tokens": MAX_TOKENS if max_tokens is None else max_tokens, "stream": False}


def apel(messages: list[dict], model_id: str, seed: int, max_tokens: int | None = None) -> dict:
    """Un apel /api/v0/chat/completions. Intoarce textul raspunsului si metadatele de provenienta."""
    data = json.dumps(payload(messages, model_id, seed, max_tokens), ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(f"{GAZDA}{RUTA_CHAT}", data=data,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    mem0 = memorie_sistem()
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_APEL_S) as reply:
            corp = reply.read()
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", "replace")
        raise EroareInfrastructura(f"HTTP {exc.code} {exc.reason}", "http", text) from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, http.client.HTTPException) as exc:
        raise EroareInfrastructura(f"retea/timeout: {exc!r}", "retea") from exc
    durata = time.monotonic() - t0
    mem1 = memorie_sistem()
    try:
        raspuns = json.loads(corp.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise EroareInfrastructura(f"raspuns HTTP necitibil: {exc}", "decodare",
                                   corp.decode("utf-8", "replace")) from exc
    rez = interpreteaza(raspuns, model_id, durata)
    rez["memorie_inainte"], rez["memorie_dupa"] = mem0, mem1
    rez["esantionare"] = esantionare(model_id)
    return rez


def _nevid(x) -> bool:
    return isinstance(x, str) and bool(x.strip())


def interpreteaza(raspuns, model_id: str, durata: float) -> dict:
    """Valideaza forma raspunsului si provenienta. Separata de `apel` ca sa poata fi testata."""
    corp = json.dumps(raspuns, ensure_ascii=False)

    def rau(mesaj: str, etapa: str = "structura", opreste: bool = False):
        return EroareInfrastructura(mesaj, etapa, corp, opreste=opreste)

    if not isinstance(raspuns, dict):
        raise rau("raspunsul nu este un obiect JSON")
    choices = raspuns.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise rau("raspuns fara choices[0]")
    mesaj = choices[0].get("message")
    if not isinstance(mesaj, dict):
        raise rau("choices[0].message lipseste sau nu este un obiect")
    if "content" not in mesaj or not isinstance(mesaj["content"], str):
        # un text gol, dar prezent, e un raspuns valid al modelului; lipsa campului e eroare de structura
        raise rau("message.content lipseste sau nu este text")
    continut = mesaj["content"]
    if mesaj.get("tool_calls"):
        raise rau("raspuns cu apeluri de unealta, desi nu s-a trimis nicio unealta")
    finish = choices[0].get("finish_reason")
    if finish not in MOTIVE_OPRIRE:
        raise rau(f"finish_reason necunoscut sau lipsa: {finish!r}")
    for nume in ("usage", "stats", "model_info", "runtime"):
        if raspuns.get(nume) is not None and not isinstance(raspuns.get(nume), dict):
            raise rau(f"{nume} nu este un obiect")
    usage = raspuns.get("usage")
    if not isinstance(usage, dict):
        raise rau("usage lipseste")
    for camp in ("prompt_tokens", "completion_tokens"):
        v = usage.get(camp)
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            raise rau(f"usage.{camp} lipseste sau nu este un intreg nenegativ: {v!r}")
    detalii = usage.get("completion_tokens_details") or {}
    if not isinstance(detalii, dict):
        raise rau("usage.completion_tokens_details nu este un obiect")
    model_raspuns = raspuns.get("model")
    if model_raspuns != model_id:                                                          # L05
        raise rau(f"modelul din raspuns ({model_raspuns!r}) difera de cel cerut ({model_id!r})", "provenienta")
    runtime = raspuns.get("runtime")                                                       # L32
    if not isinstance(runtime, dict):
        raise rau("raspunsul nu contine campul runtime (ruta /api/v0 este obligatorie)", "runtime", True)
    if runtime.get("name") != C.RUNTIME["name"] or runtime.get("version") != C.RUNTIME["version"]:
        raise rau(f"runtime {runtime.get('name')!r} {runtime.get('version')!r}, protocolul cere "
                  f"{C.RUNTIME['name']} {C.RUNTIME['version']}", "runtime", True)
    info = raspuns.get("model_info") or {}
    if info.get("quant") != C.CUANTIZARE:
        raise rau(f"cuantizarea din model_info este {info.get('quant')!r}, nu {C.CUANTIZARE}", "provenienta", True)
    for camp in ("reasoning_content", "reasoning"):                                        # L07
        v = mesaj.get(camp)
        if v is not None and not isinstance(v, str):
            raise rau(f"message.{camp} are un tip neasteptat ({type(v).__name__})")
        if _nevid(v):
            raise rau(f"rationament detectat in message.{camp}", "rationament")
    if "<think>" in continut:
        raise rau("rationament detectat in continut (<think>)", "rationament")
    rt = detalii.get("reasoning_tokens")
    if rt is not None and (not isinstance(rt, (int, float)) or isinstance(rt, bool)):
        raise rau("usage.completion_tokens_details.reasoning_tokens are un tip neasteptat")
    if rt is not None and rt > 0:
        raise rau(f"rationament raportat de server ({rt} tokeni)", "rationament")
    return {"raspuns": continut,
            "finish_reason": finish,
            "model": model_raspuns,
            "system_fingerprint": raspuns.get("system_fingerprint"),
            "runtime": {"name": runtime.get("name"), "version": runtime.get("version")},
            "model_info": info,
            "tokeni_prompt": usage.get("prompt_tokens"),
            "tokeni_completare": usage.get("completion_tokens"),
            "stats": raspuns.get("stats"),
            "durata_s": round(durata, 3)}


def verifica_model_incarcat(model_id: str, v0: dict | None, eroare: str | None = None) -> list[str]:
    """L06: modelul cerut apare in /api/v0/models cu state=loaded, cuantizarea si contextul din protocol,
    iar niciun alt model nu este incarcat in acelasi timp."""
    if eroare:
        return [eroare]
    if not isinstance(v0, dict) or not isinstance(v0.get("data"), list):
        return ["/api/v0/models nu a intors lista de modele"]
    m = next((x for x in v0["data"] if isinstance(x, dict) and x.get("id") == model_id), None)
    if m is None:
        return [f"{model_id} nu apare in /api/v0/models"]
    probleme = []
    if m.get("state") != "loaded":
        probleme.append(f"{model_id}: state={m.get('state')!r}, nu 'loaded'")
    if m.get("quantization") != C.CUANTIZARE:
        probleme.append(f"{model_id}: cuantizare {m.get('quantization')!r}, nu {C.CUANTIZARE}")
    if m.get("loaded_context_length") != C.CONTEXT:
        probleme.append(f"{model_id}: context incarcat {m.get('loaded_context_length')!r}, nu {C.CONTEXT}")
    alte = [x.get("id") for x in v0["data"] if isinstance(x, dict) and x.get("state") == "loaded"
            and x.get("id") != model_id]
    if alte:
        probleme.append(f"alte modele incarcate in acelasi timp: {alte} "
                        "(activeaza „Only Keep Last JIT Loaded Model” sau descarca-le manual)")
    return probleme
