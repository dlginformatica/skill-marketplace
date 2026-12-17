"""Aggiunta automatica dei nuovi progetti (dalla 4.0).

Con `catalog.auto_add` attivo, a ogni giro completo del sync continuo (e con
`cbridge catalog auto`) Claude Bridge cerca nelle cartelle del catalogo i progetti Claude
non ancora sincronizzati e li aggiunge con il profilo `catalog.auto_profile`. Con
`catalog.auto_share` li invia anche al PC abbinato (trasferimento con sync attivo).

Si aggiungono solo progetti con una cartella esistente sotto una delle radici del
catalogo (`catalog.roots`): mai cartelle trovate solo nella storia di Claude Code fuori
dalle radici, per non sincronizzare per sbaglio cartelle di sistema o temporanee.
I progetti rifiutati con `cbridge catalog auto --ignora <nome>` non vengono riproposti.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from . import catalog, profiles
from .common import log
from .config import Config


def _under(path: str, roots: List[str]) -> bool:
    try:
        p = Path(path).expanduser().resolve()
    except OSError:
        return False
    for r in roots:
        try:
            rr = Path(r).expanduser().resolve()
        except OSError:
            continue
        if p != rr and rr in p.parents:
            return True
    return False


def candidates(cfg: Config) -> List[Dict[str, Any]]:
    roots = catalog.roots(cfg)
    if not roots:
        return []
    ignored = set(cfg.data["catalog"].get("ignored") or [])
    out = []
    for e in catalog.scan(cfg, include_roots=True):
        if e.get("configured_as") or not e.get("exists") or e.get("home"):
            continue
        path = e.get("path") or ""
        if not path or not Path(path).is_dir() or not _under(path, roots):
            continue
        if path in ignored or Path(path).name in ignored:
            continue
        out.append(e)
    return out


def run(cfg: Config, dry_run: bool = False) -> List[str]:
    """Aggiunge i nuovi progetti; restituisce i nomi aggiunti (o che si aggiungerebbero)."""
    added: List[str] = []
    prof = cfg.data["catalog"].get("auto_profile") or "tutto"
    for e in candidates(cfg):
        name = catalog.unique_name(cfg, Path(e["path"]).name)
        added.append(name)
        if dry_run:
            continue
        cfg.add_project(name, e["path"])
        if prof in profiles.PROFILES:
            profiles.apply(cfg, name, prof)
        cfg.data["projects"][name]["auto_added"] = True
        log(f"aggiunto automaticamente il progetto {name} ({e['path']}), profilo {prof}")
    if added and not dry_run:
        cfg.save()
    return added


def share_new(cfg: Config, peer: str, names: List[str]) -> List[str]:
    """Invia al PC abbinato i progetti appena aggiunti (se catalog.auto_share)."""
    from .engine import push_project
    done = []
    for n in names:
        try:
            push_project(cfg, peer, n, keep_sync=True, reserve=False)
            done.append(n)
        except Exception as exc:  # noqa: BLE001 - un progetto non blocca gli altri
            log(f"invio automatico di {n} a {peer} non riuscito: {exc}", "WARN")
    return done
