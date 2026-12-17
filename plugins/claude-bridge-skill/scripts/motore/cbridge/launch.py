"""Comando con cui rilanciare Claude Bridge (script Python o eseguibile .exe).

Con l'eseguibile (PyInstaller, `sys.frozen`) i due programmi stanno nella
stessa cartella: `ClaudeBridge.exe` (finestra, nessuna console) e
`cbridge.exe` (riga di comando). Con lo script si usa l'interprete corrente
(`pythonw.exe` per l'avvio senza finestra su Windows) e `cbridge.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List

GUI_EXE = "ClaudeBridge.exe"
CLI_EXE = "cbridge.exe"


def frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def launcher_script() -> Path:
    return Path(__file__).resolve().parent.parent / "cbridge.py"


def _pythonw() -> str:
    exe = Path(sys.executable)
    w = exe.with_name("pythonw.exe")
    return str(w if w.exists() else exe)


def base_cmd(windowed: bool) -> List[str]:
    """Prefisso del comando: `[exe]` oppure `[python, cbridge.py]`."""
    if frozen():
        d = Path(sys.executable).resolve().parent
        cand = d / (GUI_EXE if windowed else CLI_EXE)
        return [str(cand if cand.exists() else Path(sys.executable).resolve())]
    py = _pythonw() if (windowed and sys.platform == "win32") else sys.executable
    return [py, str(launcher_script())]
