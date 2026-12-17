"""Avvio automatico all'accesso (Utilita' di pianificazione di Windows; cron/launchd altrove).

Su Windows crea un'attivita' "ClaudeBridge" che all'accesso dell'utente avvia
`pythonw cbridge.py run` (o `ClaudeBridge.exe run` con l'eseguibile) (server + sync continuo, senza finestra). Su macOS e
Linux stampa la riga da aggiungere a crontab (@reboot) o a un'unita' systemd.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from typing import List, Optional

from . import launch

TASK = "ClaudeBridge"


def command(peer: Optional[str], home: Optional[str]) -> List[str]:
    cmd = launch.base_cmd(windowed=True)
    if home:
        cmd += ["--home", home]
    cmd += ["run"]
    if peer:
        cmd += ["--peer", peer]
    return cmd


def install(peer: Optional[str], home: Optional[str]) -> int:
    cmd = command(peer, home)
    line = subprocess.list2cmdline(cmd)
    if sys.platform != "win32":
        print("Avvio automatico su questo sistema: aggiungere a `crontab -e` la riga")
        print(f"  @reboot {line} >/dev/null 2>&1")
        return 0
    if not shutil.which("schtasks"):
        print("[errore] schtasks non disponibile")
        return 2
    r = subprocess.run(["schtasks", "/Create", "/F", "/TN", TASK, "/SC", "ONLOGON",
                        "/RL", "LIMITED", "/TR", line], capture_output=True, text=True)
    print((r.stdout or r.stderr).strip())
    if r.returncode == 0:
        print(f"Attivita' '{TASK}' creata: parte a ogni accesso. Avvio immediato:")
        subprocess.run(["schtasks", "/Run", "/TN", TASK], capture_output=True)
        print("  avviata.")
    return r.returncode


def uninstall() -> int:
    if sys.platform != "win32":
        print("Rimuovere la riga @reboot da `crontab -e`.")
        return 0
    subprocess.run(["schtasks", "/End", "/TN", TASK], capture_output=True)
    r = subprocess.run(["schtasks", "/Delete", "/F", "/TN", TASK], capture_output=True, text=True)
    print((r.stdout or r.stderr).strip())
    return r.returncode


def is_installed() -> Optional[bool]:
    """True/False su Windows; None dove non si puo' sapere (cron)."""
    if sys.platform != "win32" or not shutil.which("schtasks"):
        return None
    r = subprocess.run(["schtasks", "/Query", "/TN", TASK], capture_output=True, text=True)
    return r.returncode == 0


def status() -> int:
    if sys.platform != "win32":
        print("Verificare con `crontab -l`.")
        return 0
    r = subprocess.run(["schtasks", "/Query", "/TN", TASK, "/V", "/FO", "LIST"],
                       capture_output=True, text=True)
    print((r.stdout or r.stderr).strip())
    return r.returncode
