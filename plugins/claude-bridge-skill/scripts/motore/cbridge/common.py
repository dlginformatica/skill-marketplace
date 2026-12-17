"""Utilità condivise: I/O atomico, hash, JSON, tempo, log."""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any, Optional

CHUNK = 1024 * 1024
_LOG_LOCK = threading.Lock()
_LOG_FILE: Optional[Path] = None
VERBOSE = False


def set_log_file(path: Optional[Path]) -> None:
    global _LOG_FILE
    _LOG_FILE = path
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)


def log(msg: str, level: str = "INFO") -> None:
    line = f"{now_iso()} [{level}] {msg}"
    with _LOG_LOCK:
        if level != "DEBUG" or VERBOSE:
            try:
                print(line, file=sys.stderr, flush=True)
            except (UnicodeEncodeError, ValueError, OSError):
                pass
        if _LOG_FILE is not None:
            try:
                with open(_LOG_FILE, "a", encoding="utf-8", newline="\n") as fh:
                    fh.write(line + "\n")
            except OSError:
                pass


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def stamp() -> str:
    return _dt.datetime.now().strftime("%Y%m%d-%H%M%S")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def atomic_write_bytes(path: Path, data: bytes, mtime: Optional[float] = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".cbtmp-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        if mtime is not None:
            os.utime(tmp, (mtime, mtime))
        os.replace(tmp, str(path))
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def load_json(path: Path, default: Any = None) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default
    except (ValueError, OSError) as exc:
        if default is not None:
            log(f"JSON illeggibile {path}: {exc}; uso il valore predefinito", "WARN")
            return default
        raise


def save_json(path: Path, obj: Any, mode: Optional[int] = None) -> None:
    data = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=False) + "\n").encode("utf-8")
    atomic_write_bytes(path, data)
    if mode is not None:
        try:
            os.chmod(path, mode)
        except OSError:
            pass


def human_bytes(n: int) -> str:
    v = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if v < 1024 or unit == "GB":
            return f"{v:.0f} {unit}" if unit == "B" else f"{v:.1f} {unit}"
        v /= 1024
    return f"{n} B"


# compressione in memoria solo fino a questa dimensione; oltre, flusso diretto a blocchi
GZIP_MAX = 8 * 1024 * 1024


class CBError(Exception):
    """Errore applicativo con messaggio per l'utente."""


class Interrupted(Exception):
    """Operazione interrotta su richiesta dell'utente (stato coerente, riprendibile)."""
