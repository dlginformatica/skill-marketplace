"""Lock di progetto su file, condiviso fra i processi dello stesso PC.

Impedisce che due sync tocchino lo stesso progetto nello stesso momento (ad
esempio un sync manuale e il sync continuo, o un sync avviato dall'altro PC).
Il lock scade da solo (TTL) se il processo che lo detiene termina male.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Optional

from .config import Config, safe_name

TTL = 900


def _path(cfg: Config, project: str) -> Path:
    d = cfg.state_dir() / "locks"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{safe_name(project)}.lock"


def holder(cfg: Config, project: str) -> Optional[str]:
    p = _path(cfg, project)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if float(data.get("expires", 0)) < time.time():
        return None
    owner = str(data.get("owner"))
    if owner.startswith("local:") and not _alive(int(data.get("pid") or 0)):
        return None  # il processo locale che lo deteneva non esiste piu'
    return owner


def _alive(pid: int) -> bool:
    """Vero se il processo esiste su questo PC (in dubbio: vero)."""
    if pid <= 0:
        return True
    if pid == os.getpid():
        return True
    if os.name == "nt":
        import ctypes
        k32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        h = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return k32.GetLastError() == 5  # accesso negato: esiste
        try:
            code = ctypes.c_ulong()
            if k32.GetExitCodeProcess(h, ctypes.byref(code)):
                return code.value == 259  # STILL_ACTIVE
            return True
        finally:
            k32.CloseHandle(h)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return True
    return True


def acquire(cfg: Config, project: str, owner: str, ttl: int = TTL) -> bool:
    """Acquisisce o rinnova il lock. False se detenuto da altri."""
    p = _path(cfg, project)
    for _ in range(3):
        cur = holder(cfg, project)
        if cur is not None and cur != owner:
            return False
        payload = json.dumps({"owner": owner, "expires": time.time() + ttl,
                              "pid": os.getpid()}).encode("utf-8")
        if cur == owner or (cur is None and p.exists()):
            tmp = p.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_bytes(payload)
            os.replace(tmp, p)
            if holder(cfg, project) == owner:
                return True
            continue
        try:
            fd = os.open(str(p), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            continue
        with os.fdopen(fd, "wb") as fh:
            fh.write(payload)
        return True
    return False


def release(cfg: Config, project: str, owner: str) -> None:
    if holder(cfg, project) == owner:
        try:
            _path(cfg, project).unlink()
        except OSError:
            pass
