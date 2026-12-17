"""Storico dei sync: una riga JSON per sync con modifiche o errori.

File: <cartella dati>/state/history.jsonl, limitato alle ultime MAX_LINES righe.
Lo legge la scheda Registro della finestra.
"""

from __future__ import annotations

import json
import threading
from typing import Any, Dict, List, Optional

from .common import now_iso
from .config import Config

MAX_LINES = 5000
_lock = threading.Lock()


def path(cfg: Config):
    return cfg.state_dir() / "history.jsonl"


def record(cfg: Config, rep: Any) -> None:
    """Accoda il riepilogo di un sync (SyncReport). Non solleva mai eccezioni."""
    try:
        counts = rep.counts()
        entry = {"t": now_iso(), "project": rep.project, "peer": rep.peer,
                 "counts": counts, "bytes_up": rep.bytes_up, "bytes_down": rep.bytes_down,
                 "conflicts": len(rep.conflicts), "errors": list(rep.errors[:20]),
                 "elapsed_s": round(rep.elapsed, 2),
                 "keys": [a["key"] for a in rep.actions[:50]]}
        p = path(cfg)
        with _lock:
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            if p.stat().st_size > MAX_LINES * 2000:
                lines = p.read_text(encoding="utf-8").splitlines()[-MAX_LINES:]
                p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except Exception:  # noqa: BLE001 - lo storico non deve mai fermare il sync
        pass


def read(cfg: Config, project: Optional[str] = None, errors_only: bool = False,
         limit: int = 500) -> List[Dict[str, Any]]:
    """Voci piu' recenti per prime."""
    p = path(cfg)
    if not p.exists():
        return []
    out: List[Dict[str, Any]] = []
    try:
        lines = p.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if project and e.get("project") != project:
            continue
        if errors_only and not (e.get("errors") or e.get("conflicts")):
            continue
        out.append(e)
        if len(out) >= limit:
            break
    return out


def read_log(cfg: Config, text: str = "", errors_only: bool = False,
             limit: int = 2000) -> List[str]:
    """Ultime righe del registro testuale, filtrate; piu' recenti per ultime."""
    p = cfg.log_path()
    if not p.exists():
        return []
    try:
        with p.open("r", encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()[-20000:]
    except OSError:
        return []
    t = text.lower()
    out = [ln for ln in lines
           if (not t or t in ln.lower())
           and (not errors_only or "[ERROR]" in ln or "[WARN]" in ln)]
    return out[-limit:]
