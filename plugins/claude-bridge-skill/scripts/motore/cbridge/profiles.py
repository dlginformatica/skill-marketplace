"""Profili di sync (dalla 4.0): insiemi predefiniti di componenti ed esclusioni.

Un profilo si applica a un progetto con `cbridge project profile <progetto> <profilo>`
e modifica i suoi componenti e le sue esclusioni aggiuntive; le altre impostazioni del
progetto restano come sono. Il profilo applicato e' annotato in `profile` del progetto.

  tutto               file, conversazioni, memoria, todo, cronologia dei file, voce di
                      configurazione: il comportamento predefinito
  solo-codice         solo i file della cartella del progetto (niente conversazioni)
  solo-conversazioni  conversazioni, memoria, todo, cronologia dei file e configurazione
                      del progetto; nessun file della cartella
  leggero             file e conversazioni, senza cronologia dei file e senza i file
                      pesanti piu' comuni (archivi, video, immagini disco, modelli)

Nota: il sync tocca solo cio' che e' gestito da ENTRAMBI i PC (intersezione), quindi un
profilo ridotto su un PC riduce il sync anche se l'altro PC usa `tutto`.
"""

from __future__ import annotations

from typing import Any, Dict, List

from .common import CBError
from .config import Config

HEAVY = ["*.zip", "*.7z", "*.rar", "*.tar", "*.gz", "*.iso", "*.img", "*.vhd", "*.vhdx",
         "*.mp4", "*.mov", "*.mkv", "*.avi", "*.bin", "*.safetensors", "*.gguf", "*.onnx",
         "*.pt", "*.ckpt"]

PROFILES: Dict[str, Dict[str, Any]] = {
    "tutto": {
        "desc": "file, conversazioni, memoria, todo, cronologia dei file, configurazione",
        "components": {"files": True, "history": True, "claude_json": True, "todos": True,
                       "file_history": True},
        "exclude": [],
    },
    "solo-codice": {
        "desc": "solo i file della cartella del progetto",
        "components": {"files": True, "history": False, "claude_json": False,
                       "todos": False, "file_history": False},
        "exclude": [],
    },
    "solo-conversazioni": {
        "desc": "conversazioni, memoria, todo, cronologia dei file, configurazione",
        "components": {"files": False, "history": True, "claude_json": True, "todos": True,
                       "file_history": True},
        "exclude": [],
    },
    "leggero": {
        "desc": "file e conversazioni, senza cronologia dei file e senza file pesanti",
        "components": {"files": True, "history": True, "claude_json": True, "todos": True,
                       "file_history": False},
        "exclude": HEAVY,
    },
}

MARK = "profilo:"


def names() -> List[str]:
    return list(PROFILES)


def apply(cfg: Config, project: str, name: str) -> Dict[str, Any]:
    if name not in PROFILES:
        raise CBError(f"profilo sconosciuto '{name}': valori ammessi {', '.join(PROFILES)}")
    p = cfg.project(project)
    if p.get("type") == "global":
        raise CBError("i profili valgono per i progetti, non per l'ambiente globale")
    prof = PROFILES[name]
    p["components"].update(prof["components"])
    # le esclusioni aggiunte da un profilo precedente vengono tolte; quelle dell'utente restano
    old = set(p.get("profile_exclude") or [])
    p["exclude"] = [e for e in p.get("exclude", []) if e not in old]
    for e in prof["exclude"]:
        if e not in p["exclude"]:
            p["exclude"].append(e)
    p["profile_exclude"] = list(prof["exclude"])
    p["profile"] = name
    return p


def current(cfg: Config, project: str) -> str:
    p = cfg.project(project)
    name = p.get("profile") or ""
    if name in PROFILES:
        want = PROFILES[name]["components"]
        if all(p["components"].get(k) == v for k, v in want.items()):
            return name
        return name + " (modificato)"
    return "personalizzato" if name else "tutto"
