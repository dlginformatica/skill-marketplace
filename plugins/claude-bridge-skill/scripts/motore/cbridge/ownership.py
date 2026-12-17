"""Prenotazione del progetto: un solo PC titolare alla volta.

Con la prenotazione attiva (`ownership.owner` non vuoto) solo il PC titolare
lavora sul progetto. Sugli altri PC:
  - i file della cartella del progetto sono in sola lettura;
  - nella cartella compare un avviso `_PROGETTO_IN_CARICO_A_<PC>.txt` (mai sincronizzato);
  - ogni modifica fatta comunque viene, al sync, salvata come copia di conflitto
    presso entrambi i PC e il file torna alla versione del titolare: nulla si perde,
    ma il lavoro "ufficiale" resta quello del titolare.
Il passaggio di consegne (`cbridge own take`) sincronizza, poi sposta la titolarita':
il vecchio titolare diventa sola lettura, il nuovo torna scrivibile. Ogni cambio
incrementa `epoch`: in caso di presa forzata con l'altro PC spento, prevale
l'epoca piu' alta quando i PC si ritrovano.

Scadenza (dalla 4.0): ogni contatto riuscito con il PC titolare aggiorna `seen`. Se il
titolare non si fa vivo per piu' di `sync.ownership_lease_hours` ore (predefinito 24,
0 = mai), la prenotazione risulta SCADUTA: la presa forzata non chiede altro, e con
`sync.ownership_auto_release` attivo i file tornano scrivibili da soli (il titolare,
quando ricompare, ritrova le modifiche come copie di conflitto: nulla si perde).
"""

from __future__ import annotations

import os
import stat
import time
from pathlib import Path
from typing import Any, Dict

from .common import log
from .config import Config

MARKER_PREFIX = "_PROGETTO_IN_CARICO_A_"


def get(cfg: Config, project: str) -> Dict[str, Any]:
    o = cfg.project(project).get("ownership") or {}
    return {"owner": str(o.get("owner", "")), "epoch": int(o.get("epoch", 0)),
            "seen": float(o.get("seen", 0) or 0)}


def lease_seconds(cfg: Config) -> float:
    try:
        return max(0.0, float(cfg.data["sync"].get("ownership_lease_hours", 24))) * 3600.0
    except (TypeError, ValueError):
        return 24 * 3600.0


def expired(cfg: Config, project: str, now: float = 0.0) -> bool:
    """True se il titolare (un altro PC) non si fa vivo da piu' della durata concessa."""
    o = get(cfg, project)
    if not o["owner"] or o["owner"] == cfg.machine:
        return False
    lease = lease_seconds(cfg)
    if lease <= 0 or not o["seen"]:
        return False
    return (now or time.time()) - o["seen"] > lease


def is_locked_here(cfg: Config, project: str) -> bool:
    o = get(cfg, project)
    if not o["owner"] or o["owner"] == cfg.machine:
        return False
    if expired(cfg, project) and cfg.data["sync"].get("ownership_auto_release", False):
        return False
    return True


def describe(cfg: Config, project: str) -> str:
    """Stato della prenotazione in una riga, per CLI e finestra."""
    o = get(cfg, project)
    if not o["owner"]:
        return "prenotazione disattivata"
    if o["owner"] == cfg.machine:
        return "TITOLARE: si lavora qui"
    s = f"sola lettura, titolare {o['owner']}"
    if o["seen"]:
        hours = (time.time() - o["seen"]) / 3600.0
        s += f", visto {hours:.0f} h fa" if hours >= 1 else ", visto da poco"
    if expired(cfg, project):
        s += " — PRENOTAZIONE SCADUTA: si puo' prendere in carico"
        if cfg.data["sync"].get("ownership_auto_release", False):
            s += " (file gia' scrivibili)"
    return s


def touch(cfg: Config, project: str, owner_machine: str, when: float = 0.0) -> None:
    """Registra un segno di vita del titolare (contatto riuscito con lui)."""
    p = cfg.project(project)
    o = p.get("ownership") or {}
    if str(o.get("owner", "")) != owner_machine:
        return
    o["seen"] = when or time.time()
    p["ownership"] = o
    cfg.save()


def apply(cfg: Config, project: str, own: Dict[str, Any]) -> None:
    p = cfg.project(project)
    prev = p.get("ownership") or {}
    seen = float(own.get("seen", 0) or 0)
    if not seen and str(prev.get("owner", "")) == str(own.get("owner", "")):
        seen = float(prev.get("seen", 0) or 0)
    p["ownership"] = {"owner": str(own.get("owner", "")), "epoch": int(own.get("epoch", 0)),
                      "seen": seen or time.time()}
    cfg.save()
    enforce(cfg, project)


def _writable(path: Path, flag: bool) -> None:
    try:
        mode = path.stat().st_mode
        if flag:
            os.chmod(path, mode | stat.S_IWUSR)
        else:
            os.chmod(path, mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    except OSError:
        pass


def make_writable(path: Path) -> None:
    try:
        if not path.stat().st_mode & stat.S_IWUSR:
            _writable(path, True)
    except OSError:
        pass


def enforce(cfg: Config, project: str) -> None:
    """Applica sola lettura e avviso secondo la titolarita' corrente."""
    from .local import LocalProject
    p = cfg.project(project)
    if p.get("type") == "global":
        return
    root = Path(p["path"]).expanduser()
    if not root.is_dir():
        return
    o = get(cfg, project)
    locked = is_locked_here(cfg, project)
    for m in root.glob(MARKER_PREFIX + "*"):
        try:
            m.unlink()
        except OSError:
            pass
    lp = LocalProject(cfg, project)
    for key in list(lp.manifest()):
        if key.startswith("f/"):
            path, _ = lp.resolve(key)
            if path is not None:
                _writable(path, not locked)
    if locked:
        ensure_marker(cfg, project)
    log(f"{project}: {'sola lettura (titolare ' + o['owner'] + ')' if locked else 'scrivibile'}",
        "DEBUG")


def ensure_marker(cfg: Config, project: str) -> None:
    """Scrive l'avviso di prenotazione nella cartella del progetto, se manca."""
    p = cfg.project(project)
    root = Path(p["path"]).expanduser()
    o = get(cfg, project)
    if not is_locked_here(cfg, project) or not root.is_dir():
        return
    marker = root / f"{MARKER_PREFIX}{o['owner']}.txt"
    if marker.exists():
        return
    for m in root.glob(MARKER_PREFIX + "*"):
        try:
            m.unlink()
        except OSError:
            pass
    marker.write_text(
        f"Questo progetto e' prenotato dal PC '{o['owner']}'.\r\n"
        f"Su questo PC ({cfg.machine}) i file sono in sola lettura: le modifiche fatte qui\r\n"
        f"verrebbero salvate solo come copie di conflitto e il file tornerebbe alla versione\r\n"
        f"del titolare.\r\n"
        f"Per lavorare qui: Claude Bridge > Progetti > Prendi in carico\r\n"
        f"oppure: cbridge own take {project}\r\n", encoding="utf-8")
