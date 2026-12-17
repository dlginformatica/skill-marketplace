"""Punti di ripristino (dalla 4.0): annullare un sync, una ricezione o un'unione.

Prima che un'operazione modifichi un file locale di un progetto, il contenuto attuale
(forma canonica) viene copiato in `<dati>/restore/<progetto>/objects/<sha256>`; il punto
di ripristino (`<dati>/restore/<progetto>/<id>.json`) elenca, per ogni chiave toccata,
l'impronta che aveva prima (None = l'elemento non esisteva). Si salvano quindi solo i
file che l'operazione cambia davvero, una volta sola anche se cambiano piu' volte.

`cbridge rollback <progetto>` riporta ogni chiave allo stato del punto: rimette il
contenuto salvato, oppure sposta nel cestino cio' che l'operazione aveva creato. Prima
di farlo crea a sua volta un punto di ripristino, quindi anche il rollback si annulla.

Il rollback agisce solo su questo PC: al sync successivo le modifiche ripristinate
vengono trasmesse al PC abbinato come normali modifiche locali.
"""

from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from .common import CBError, log, sha256_bytes
from .config import Config, safe_name

KEEP_DEFAULT = 10


def _dir(cfg: Config, project: str) -> Path:
    return cfg.home / "restore" / safe_name(project)


class RestorePoint:
    """Raccoglie il contenuto precedente delle chiavi modificate da un'operazione."""

    _taken: set = set()     # identificativi gia' assegnati in questo processo

    def __init__(self, cfg: Config, project: str, reason: str) -> None:
        self.cfg = cfg
        self.project = project
        self.reason = reason
        self.created = time.time()
        base = time.strftime("%Y%m%d-%H%M%S", time.localtime(self.created))
        n = 1
        d = _dir(cfg, project)
        while (d / f"{base}-{n:02d}.json").exists() or (base, n) in RestorePoint._taken:
            n += 1
        RestorePoint._taken.add((base, n))
        self.id = f"{base}-{n:02d}"
        self.items: Dict[str, Optional[str]] = {}
        self.lp: Any = None
        self.saved = False

    # chiamata da LocalProject.on_change, prima della modifica
    def __call__(self, key: str) -> None:
        if key in self.items or self.lp is None:
            return
        try:
            fh, _size, sha, _mtime = self.lp.open_read(key)
        except (FileNotFoundError, OSError):
            self.items[key] = None
            return
        with fh:
            data = fh.read()
        obj = _dir(self.cfg, self.project) / "objects" / sha
        if not obj.exists():
            obj.parent.mkdir(parents=True, exist_ok=True)
            tmp = obj.with_suffix(".tmp")
            tmp.write_bytes(data)
            os.replace(str(tmp), str(obj))
        self.items[key] = sha

    def attach(self, lp: Any) -> "RestorePoint":
        self.lp = lp
        lp.on_change = self
        return self

    def save(self) -> Optional[Path]:
        """Scrive il punto se l'operazione ha toccato qualcosa; restituisce il percorso."""
        if self.lp is not None and self.lp.on_change is self:
            self.lp.on_change = None
        if not self.items or self.saved:
            return None
        d = _dir(self.cfg, self.project)
        d.mkdir(parents=True, exist_ok=True)
        p = d / f"{self.id}.json"
        p.write_text(json.dumps({"id": self.id, "project": self.project,
                                 "reason": self.reason, "created": self.created,
                                 "items": self.items}, ensure_ascii=False, indent=1),
                     encoding="utf-8")
        self.saved = True
        prune(self.cfg, self.project)
        return p


def enabled(cfg: Config) -> bool:
    return int(cfg.data["sync"].get("restore_points", KEEP_DEFAULT) or 0) > 0


def begin(cfg: Config, project: str, reason: str, lp: Any) -> Optional[RestorePoint]:
    if not enabled(cfg):
        return None
    return RestorePoint(cfg, project, reason).attach(lp)


def points(cfg: Config, project: str) -> List[Dict[str, Any]]:
    d = _dir(cfg, project)
    out = []
    for p in sorted(d.glob("*.json")) if d.is_dir() else []:
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return sorted(out, key=lambda x: x.get("created", 0))


def prune(cfg: Config, project: str) -> None:
    keep = int(cfg.data["sync"].get("restore_points", KEEP_DEFAULT) or 0)
    pts = points(cfg, project)
    d = _dir(cfg, project)
    for pt in pts[:-keep] if keep > 0 else pts:
        try:
            (d / f"{pt['id']}.json").unlink()
        except OSError:
            pass
    used = {h for pt in points(cfg, project) for h in pt.get("items", {}).values() if h}
    od = d / "objects"
    if od.is_dir():
        for o in od.iterdir():
            if o.name not in used:
                try:
                    o.unlink()
                except OSError:
                    pass


def describe(pt: Dict[str, Any]) -> str:
    when = time.strftime("%d/%m/%Y %H:%M:%S", time.localtime(pt.get("created", 0)))
    n = len(pt.get("items", {}))
    created = sum(1 for v in pt.get("items", {}).values() if v is None)
    return (f"{pt['id']}  {when}  {pt.get('reason', '')}: {n} elementi"
            + (f" ({created} creati dall'operazione)" if created else ""))


def rollback(cfg: Config, project: str, point_id: str = "", dry_run: bool = False
             ) -> Dict[str, Any]:
    """Riporta il progetto allo stato precedente il punto `point_id` (l'ultimo se vuoto)."""
    from .local import LocalProject
    pts = points(cfg, project)
    if not pts:
        raise CBError(f"{project}: nessun punto di ripristino")
    pt = next((x for x in pts if x["id"] == point_id), None) if point_id else pts[-1]
    if pt is None:
        raise CBError(f"{project}: punto di ripristino '{point_id}' inesistente "
                      f"(elenco: cbridge rollback {project} --elenco)")
    lp = LocalProject(cfg, project)
    if lp.readonly:
        raise CBError(f"{project}: progetto in carico a un altro PC; prenderlo in carico "
                      f"prima del rollback (cbridge own take)")
    od = _dir(cfg, project) / "objects"
    res: Dict[str, Any] = {"id": pt["id"], "restored": [], "removed": [], "same": [],
                           "errors": []}
    guard = None if dry_run else RestorePoint(cfg, project, f"prima del rollback a {pt['id']}")
    if guard is not None:
        guard.attach(lp)
    try:
        for key, h in sorted(pt.get("items", {}).items()):
            try:
                cur = lp.current(key)
                if cur == h:
                    res["same"].append(key)
                    continue
                if h is None:
                    res["removed"].append(key)
                    if not dry_run:
                        lp.delete(key, cur)
                    continue
                obj = od / h
                if not obj.is_file():
                    res["errors"].append(f"{key}: contenuto salvato mancante")
                    continue
                data = obj.read_bytes()
                if sha256_bytes(data) != h:
                    res["errors"].append(f"{key}: contenuto salvato alterato")
                    continue
                res["restored"].append(key)
                if not dry_run:
                    lp.write_bytes(key, data, None, cur)
            except (CBError, OSError) as exc:
                res["errors"].append(f"{key}: {exc}")
    finally:
        if guard is not None:
            p = guard.save()
            res["undo"] = guard.id if p else ""
    log(f"{project}: rollback a {pt['id']}: {len(res['restored'])} ripristinati, "
        f"{len(res['removed'])} tolti, {len(res['errors'])} errori")
    return res


def clear(cfg: Config, project: str) -> None:
    d = _dir(cfg, project)
    if d.is_dir():
        shutil.rmtree(d, ignore_errors=True)
