"""Conflitti guidati, cronologia delle versioni e ripristino.

Conflitti: quando un file cambia su entrambi i PC, il sync tiene la versione piu'
recente con il nome originale e salva l'altra come copia
`nome.conflict-<PC>-<AAAAMMGG-hhmmss>.est`. Qui si confrontano le due versioni e si
sceglie: tenere l'originale, tenere la copia (che prende il posto dell'originale) o
tenerle entrambe (la copia viene rinominata `nome.versione-<PC>-<data>.est` e non
risulta piu' un conflitto). Tutto avviene su questo PC con le operazioni normali del
progetto (cestino e versioni precedenti compresi); il sync successivo porta la scelta
sull'altro PC.

Cronologia: prima di sovrascrivere un file il sync ne conserva le ultime versioni
(sync.keep_versions, predefinito 3) in <cartella dati>/versions/<progetto>/, e le
cancellazioni finiscono nel cestino <cartella dati>/trash/<progetto>/<data>/. Qui si
elencano e si ripristinano; il ripristino conserva a sua volta la versione corrente.
"""

from __future__ import annotations

import datetime as _dt
import difflib
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from .common import CBError, sha256_bytes
from .config import Config
from .local import LocalProject

_CK = re.compile(r"^(?P<stem>.*?)\.(?:conflict|merge)-(?P<pc>[A-Za-z0-9_-]+?)-(?P<ts>\d{8}-\d{6})"
                 r"(?P<ext>\.[^.]*)?$")


def _when(ts: str) -> str:
    try:
        return _dt.datetime.strptime(ts, "%Y%m%d-%H%M%S").strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return ts


# ---------------------------------------------------------------------- #
# Conflitti
# ---------------------------------------------------------------------- #
def parse_conflict(key: str) -> Optional[Dict[str, str]]:
    head, _, last = key.rpartition("/")
    m = _CK.match(last)
    if not m:
        return None
    orig = m.group("stem") + (m.group("ext") or "")
    return {"key": key, "original": f"{head}/{orig}" if head else orig,
            "machine": m.group("pc"), "stamp": m.group("ts"), "when": _when(m.group("ts"))}


def list_conflicts(lp: LocalProject) -> List[Dict[str, Any]]:
    out = []
    man = lp.manifest()
    for k in sorted(man):
        c = parse_conflict(k)
        if not c:
            continue
        p, _ = lp.resolve(k)
        op, _ = lp.resolve(c["original"])
        c.update({"path": str(p) if p else "", "original_path": str(op) if op else "",
                  "original_exists": c["original"] in man, "size": man[k].get("s", 0)})
        out.append(c)
    return out


def _canon(lp: LocalProject, key: str) -> Optional[bytes]:
    try:
        fh, _, _, _ = lp.open_read(key)
    except (FileNotFoundError, OSError):
        return None
    with fh:
        return fh.read()


def diff(lp: LocalProject, conflict_key: str, max_lines: int = 600) -> Dict[str, Any]:
    """Confronto fra originale e copia: testo unificato se entrambi sono testo."""
    c = parse_conflict(conflict_key)
    if not c:
        raise CBError(f"{conflict_key} non e' una copia di conflitto")
    a = _canon(lp, c["original"])
    b = _canon(lp, conflict_key)
    res: Dict[str, Any] = {"conflict": c, "original_size": len(a) if a is not None else None,
                           "copy_size": len(b) if b is not None else None, "text": False,
                           "lines": [], "same": a == b}
    if a is None or b is None:
        return res
    try:
        ta, tb = a.decode("utf-8"), b.decode("utf-8")
    except UnicodeDecodeError:
        return res
    res["text"] = True
    lines = list(difflib.unified_diff(
        ta.splitlines(), tb.splitlines(), fromfile=f"originale ({c['original']})",
        tofile=f"copia di {c['machine']} del {c['when']}", lineterm="", n=3))
    res["truncated"] = len(lines) > max_lines
    res["lines"] = lines[:max_lines]
    return res


def resolve(cfg: Config, project: str, conflict_key: str, keep: str) -> str:
    """keep: original | copy | both. Restituisce una frase con l'esito."""
    lp = LocalProject(cfg, project)
    if lp.readonly:
        raise CBError(f"{project} e' prenotato da {lp.pcfg['ownership']['owner']}: prenderlo "
                      "in carico prima di risolvere i conflitti (altrimenti il sync annulla la "
                      "scelta)")
    c = parse_conflict(conflict_key)
    if not c:
        raise CBError(f"{conflict_key} non e' una copia di conflitto")
    copy = _canon(lp, conflict_key)
    if copy is None:
        raise CBError(f"copia di conflitto non trovata: {conflict_key}")
    cur_copy = sha256_bytes(copy)
    if keep == "original":
        lp.delete(conflict_key, cur_copy)
        return f"tenuto l'originale {c['original']}; la copia e' nel cestino di Claude Bridge"
    if keep == "copy":
        orig = _canon(lp, c["original"])
        lp.write_bytes(c["original"], copy, None, sha256_bytes(orig) if orig is not None
                       else None)
        lp.delete(conflict_key, cur_copy)
        return (f"la copia di {c['machine']} ha preso il posto di {c['original']}; la versione "
                "sostituita resta fra le versioni precedenti")
    if keep == "both":
        head, _, last = conflict_key.rpartition("/")
        new_last = re.sub(r"\.(?:conflict|merge)-", ".versione-", last, count=1)
        new_key = f"{head}/{new_last}" if head else new_last
        lp.write_bytes(new_key, copy, None, None)
        lp.delete(conflict_key, cur_copy)
        return f"tenute entrambe: la copia ora si chiama {new_last}"
    raise CBError("scelta non valida: original, copy o both")


# ---------------------------------------------------------------------- #
# Cronologia e ripristino
# ---------------------------------------------------------------------- #
_VER = re.compile(r"^(?P<name>.+)\.(?P<ts>\d{8}-\d{6})$")


def list_history(cfg: Config, project: str, contains: str = "") -> List[Dict[str, Any]]:
    """Versioni precedenti e file nel cestino, piu' recenti per primi."""
    out: List[Dict[str, Any]] = []
    t = contains.lower()
    vroot = cfg.versions_dir(project)
    if vroot.is_dir():
        for f in vroot.rglob("*"):
            if not f.is_file():
                continue
            m = _VER.match(f.name)
            if not m:
                continue
            rel = f.parent.relative_to(vroot).as_posix()
            key = f"{rel}/{m.group('name')}" if rel != "." else m.group("name")
            out.append({"kind": "versione", "key": key, "stamp": m.group("ts"),
                        "when": _when(m.group("ts")), "path": str(f),
                        "size": f.stat().st_size})
    troot = cfg.trash_dir(project)
    if troot.is_dir():
        for d in troot.iterdir():
            if not d.is_dir():
                continue
            for f in d.rglob("*"):
                if f.is_file():
                    key = f.relative_to(d).as_posix()
                    out.append({"kind": "cestino", "key": key, "stamp": d.name,
                                "when": _when(d.name), "path": str(f),
                                "size": f.stat().st_size})
    out = [e for e in out if not t or t in e["key"].lower()]
    out.sort(key=lambda e: (e["stamp"], e["key"]), reverse=True)
    return out


def restore(cfg: Config, project: str, entry: Dict[str, Any],
            to: Optional[str] = None) -> str:
    """Ripristina una versione o un file del cestino al suo posto (o in `to`)."""
    src = Path(entry["path"])
    if not src.is_file():
        raise CBError(f"file non piu' presente: {src}")
    data = src.read_bytes()
    if to:
        dest = Path(to).expanduser()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return f"copiato in {dest}"
    lp = LocalProject(cfg, project)
    if lp.readonly and entry["key"].startswith("f/"):
        raise CBError(f"{project} e' prenotato da {lp.pcfg['ownership']['owner']}: prenderlo "
                      "in carico prima di ripristinare, oppure ripristinare in un'altra "
                      "cartella (--to)")
    path, mode = lp.resolve(entry["key"])
    if mode == "rewrite":
        # i file conservati sono nella forma locale: si riportano a quella canonica
        data = lp.rw.canonical_bytes(data, Path(entry["key"]).suffix)[0]
    cur = lp.current(entry["key"])
    lp.write_bytes(entry["key"], data, src.stat().st_mtime, cur)
    return (f"ripristinato {entry['key']} ({entry['kind']} del {entry['when']}) in "
            f"{path}; la versione che c'era prima resta fra le versioni precedenti")
