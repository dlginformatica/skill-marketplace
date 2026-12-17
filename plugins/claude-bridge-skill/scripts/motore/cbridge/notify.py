"""Notifiche del sistema operativo (Windows, macOS, Linux), senza dipendenze esterne.

Eventi: fine di un sync con modifiche, conflitti, presa in carico da parte dell'altro
PC, sync continuo fallito. Configurazione (sezione "notify"): enabled, e un interruttore
per tipo (sync, conflict, owner, error). Le notifiche uguali non si ripetono entro
`quiet_minutes` (predefinito 10), per non disturbare durante il sync continuo.
Ogni errore nell'invio e' ignorato: una notifica mancata non deve fermare nulla.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import threading
import time
from typing import Callable, Dict, List

from .config import Config

_last: Dict[str, float] = {}
_lock = threading.Lock()
# la finestra di controllo si registra qui per mostrare le notifiche anche al suo interno
listeners: List[Callable[[str, str, str], None]] = []

KINDS = ("sync", "conflict", "owner", "error", "update")

_PS = r"""
$ErrorActionPreference = 'Stop'
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
$t = [Security.SecurityElement]::Escape($env:CB_TITLE)
$b = [Security.SecurityElement]::Escape($env:CB_TEXT)
$x = New-Object Windows.Data.Xml.Dom.XmlDocument
$x.LoadXml("<toast><visual><binding template='ToastGeneric'><text>$t</text><text>$b</text></binding></visual></toast>")
$app = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe'
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show([Windows.UI.Notifications.ToastNotification]::new($x))
"""


def enabled(cfg: Config, kind: str) -> bool:
    n = cfg.data.get("notify") or {}
    return bool(n.get("enabled", True)) and bool(n.get(kind, True))


def _send_os(title: str, text: str) -> None:
    import os
    try:
        if sys.platform == "win32":
            ps = shutil.which("powershell") or shutil.which("powershell.exe")
            if not ps:
                return
            env = dict(os.environ, CB_TITLE=title, CB_TEXT=text)
            subprocess.Popen([ps, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                              "-Command", _PS], env=env, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        elif sys.platform == "darwin":
            esc = text.replace('"', "'")
            subprocess.Popen(["osascript", "-e",
                              f'display notification "{esc}" with title "{title}"'],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif shutil.which("notify-send"):
            subprocess.Popen(["notify-send", title, text], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
    except OSError:
        pass


def send(cfg: Config, kind: str, title: str, text: str, key: str = "") -> bool:
    """Invia la notifica se attiva e non ripetuta di recente. True se inviata."""
    if not enabled(cfg, kind):
        return False
    quiet = float((cfg.data.get("notify") or {}).get("quiet_minutes", 10)) * 60
    k = f"{kind}|{key or title}|{text if kind == 'error' else ''}"
    now = time.time()
    with _lock:
        if now - _last.get(k, 0) < quiet:
            return False
        _last[k] = now
    for fn in list(listeners):
        try:
            fn(kind, title, text)
        except Exception:  # noqa: BLE001
            pass
    _send_os(f"Claude Bridge: {title}", text)
    return True


def report(cfg: Config, rep) -> None:
    """Notifiche per l'esito di un sync (SyncReport)."""
    if rep.dry_run:
        return
    if rep.conflicts:
        send(cfg, "conflict", f"conflitti in {rep.project}",
             f"{len(rep.conflicts)} file modificati su entrambi i PC: copie di conflitto da "
             f"risolvere (Progetti > Conflitti).", key=rep.project)
    if rep.errors:
        send(cfg, "error", f"errori nel sync di {rep.project}", rep.errors[0][:200],
             key=rep.project)
    moved = [a for a in rep.actions if a["action"] in ("PUSH", "PULL", "DELETE-LOCAL",
                                                         "DELETE-REMOTE")]
    if moved:
        send(cfg, "sync", f"{rep.project} sincronizzato con {rep.peer}",
             f"{len(moved)} file aggiornati.", key=rep.project)
