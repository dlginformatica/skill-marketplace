"""Osservazione delle modifiche al file system (dalla 4.0).

Su Windows usa le notifiche del sistema (FindFirstChangeNotificationW tramite ctypes, sotto
cartelle comprese): il sync continuo sa quali progetti sono cambiati senza rileggere tutte
le cartelle a ogni giro. Ogni progetto ha un contatore di generazione che cresce a ogni
modifica osservata nella sua cartella o nella sua storia di Claude Code.

Sugli altri sistemi (e se le notifiche non sono disponibili) `supported` e' False e il
chiamante torna alla scansione periodica, come nelle versioni precedenti.
"""

from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Callable, Dict, List, Optional

FILE_NOTIFY = 0x1 | 0x2 | 0x8 | 0x10   # nome file, nome cartella, dimensione, ultima scrittura
INVALID_HANDLE = -1
WAIT_TIMEOUT = 0x102
MAX_HANDLES = 60                       # WaitForMultipleObjects accetta al massimo 64


def _kernel32():  # pragma: no cover - solo Windows
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.FindFirstChangeNotificationW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL, wintypes.DWORD]
    k.FindFirstChangeNotificationW.restype = wintypes.HANDLE
    k.FindNextChangeNotification.argtypes = [wintypes.HANDLE]
    k.FindNextChangeNotification.restype = wintypes.BOOL
    k.FindCloseChangeNotification.argtypes = [wintypes.HANDLE]
    k.FindCloseChangeNotification.restype = wintypes.BOOL
    k.WaitForMultipleObjects.argtypes = [wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE),
                                         wintypes.BOOL, wintypes.DWORD]
    k.WaitForMultipleObjects.restype = wintypes.DWORD
    return k


def native_available() -> bool:
    return os.name == "nt"


class Watcher:
    """Contatori di generazione per progetto, aggiornati da un thread di osservazione.

    `paths_of(name)` restituisce le cartelle da osservare per il progetto; `names()` i
    progetti correnti (riletti periodicamente, cosi' i progetti aggiunti entrano da soli).
    """

    def __init__(self, names: Callable[[], List[str]],
                 paths_of: Callable[[str], List[Path]], refresh_s: float = 60.0) -> None:
        self._names = names
        self._paths_of = paths_of
        self._refresh = refresh_s
        self.gen: Dict[str, int] = {}
        self.started = time.time()
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.supported = native_available()
        self._lock = threading.Lock()

    def bump(self, name: str) -> None:
        with self._lock:
            self.gen[name] = self.gen.get(name, 0) + 1

    def snapshot(self) -> Dict[str, int]:
        with self._lock:
            return dict(self.gen)

    def start(self) -> bool:
        if not self.supported:
            return False
        self._thread = threading.Thread(target=self._run, name="cb-fswatch", daemon=True)
        self._thread.start()
        return True

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=3)

    # ------------------------------------------------------------------ #
    def _run(self) -> None:  # pragma: no cover - solo Windows
        from ctypes import wintypes
        k = _kernel32()
        handles: List[int] = []
        owners: List[str] = []
        next_refresh = 0.0
        try:
            while not self._stop.is_set():
                if time.time() >= next_refresh:
                    for h in handles:
                        k.FindCloseChangeNotification(h)
                    handles, owners = [], []
                    for name in self._names():
                        for p in self._paths_of(name):
                            if len(handles) >= MAX_HANDLES or not p.is_dir():
                                continue
                            h = k.FindFirstChangeNotificationW(str(p), True, FILE_NOTIFY)
                            if h and int(h) not in (INVALID_HANDLE, 2 ** 64 - 1, 2 ** 32 - 1):
                                handles.append(h)
                                owners.append(name)
                    next_refresh = time.time() + self._refresh
                if not handles:
                    self._stop.wait(1.0)
                    continue
                arr = (wintypes.HANDLE * len(handles))(*handles)
                r = k.WaitForMultipleObjects(len(handles), arr, False, 1000)
                if r == WAIT_TIMEOUT or r >= len(handles):
                    continue
                self.bump(owners[r])
                k.FindNextChangeNotification(handles[r])
        finally:
            for h in handles:
                k.FindCloseChangeNotification(h)


def project_paths(cfg, name: str) -> List[Path]:
    """Cartelle osservate per un progetto: cartella del progetto e storia di Claude Code."""
    from .local import LocalProject
    try:
        lp = LocalProject(cfg, name)
    except Exception:  # noqa: BLE001 - progetto non valido: niente da osservare
        return []
    out = []
    if lp.kind != "global":
        out.append(lp.root)
    try:
        out.append(lp.history_dir)
    except Exception:  # noqa: BLE001
        pass
    return out
