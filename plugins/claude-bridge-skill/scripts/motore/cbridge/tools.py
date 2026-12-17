"""Strumenti sui progetti: verifica completa fra i due PC, esportazione e importazione
in zip, apertura della cartella o di Claude Code.
"""

from __future__ import annotations

import datetime as _dt
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __version__
from .common import CBError, human_bytes, now_iso, sha256_bytes
from .config import Config, safe_name
from .local import LocalProject, conflict_key, in_scope

EXPORT_FORMAT = "claude-bridge-export/1"
EXPORT_META = "claude-bridge-export.json"


# ---------------------------------------------------------------------- #
# Verifica completa
# ---------------------------------------------------------------------- #
def verify(cfg: Config, peer_name: str, project: str) -> Dict[str, Any]:
    """Confronta le impronte SHA-256 di tutti i file sui due PC, rileggendoli tutti.

    Non modifica nulla. Restituisce: uguali, diversi, solo qui, solo la' (entro
    l'ambito comune dei due PC), piu' il percorso del rapporto scritto su disco.
    """
    from .engine import connect
    lp = LocalProject(cfg, project)
    lp.no_cache = True
    rp, _ = connect(cfg, peer_name)
    try:
        L = lp.manifest()
        rman = rp.manifest(project, full=True)
    finally:
        rp.close()
    R: Dict[str, Dict[str, Any]] = rman.get("items", {})
    lscope = lp.scope()
    rscope = rman.get("scope") or lscope
    L = {k: v for k, v in L.items() if in_scope(k, lscope, rscope)}
    R = {k: v for k, v in R.items() if in_scope(k, lscope, rscope)}
    same = sorted(k for k in L if k in R and L[k]["h"] == R[k]["h"])
    diff = sorted(k for k in L if k in R and L[k]["h"] != R[k]["h"])
    only_l = sorted(k for k in L if k not in R)
    only_r = sorted(k for k in R if k not in L)
    res: Dict[str, Any] = {
        "project": project, "peer": peer_name, "machine": cfg.machine, "time": now_iso(),
        "same": len(same), "different": diff, "only_here": only_l, "only_there": only_r,
        "bytes": sum(int(v.get("s", 0) or 0) for v in L.values()),
        "skipped_here": list(lp.skipped), "skipped_there": list(rman.get("skipped", [])),
        "ok": not (diff or only_l or only_r)}
    rdir = cfg.home / "reports"
    rdir.mkdir(parents=True, exist_ok=True)
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    rpath = rdir / f"verifica-{safe_name(project)}-{stamp}.txt"
    rpath.write_text("\n".join(verify_lines(res)) + "\n", encoding="utf-8")
    res["report"] = str(rpath)
    return res


def verify_lines(res: Dict[str, Any]) -> List[str]:
    out = [f"Verifica completa di '{res['project']}' fra {res['machine']} e {res['peer']} "
           f"({res['time']})",
           f"File identici (stessa impronta SHA-256): {res['same']} "
           f"({human_bytes(res['bytes'])} riletti su questo PC)"]
    if res["ok"]:
        out.append("Esito: i due PC hanno lo stesso contenuto.")
    else:
        out.append(f"Esito: differenze. Diversi {len(res['different'])}, solo qui "
                   f"{len(res['only_here'])}, solo su {res['peer']} {len(res['only_there'])}. "
                   "Un sync le allinea (anteprima prima, se si vuole controllare).")
    for title, keys in (("Diversi", res["different"]), ("Solo su questo PC", res["only_here"]),
                        (f"Solo su {res['peer']}", res["only_there"])):
        if keys:
            out.append(f"{title}:")
            out.extend(f"  {k}" for k in keys[:500])
            if len(keys) > 500:
                out.append(f"  ... altri {len(keys) - 500}")
    for title, items in (("Esclusi qui", res["skipped_here"]),
                         (f"Esclusi su {res['peer']}", res["skipped_there"])):
        if items:
            out.append(f"{title} (troppo grandi o illeggibili): {len(items)}")
    return out


# ---------------------------------------------------------------------- #
# Esportazione e importazione
# ---------------------------------------------------------------------- #
def export_project(cfg: Config, project: str, out: Optional[str] = None) -> Dict[str, Any]:
    """Zip con tutti gli elementi del progetto in forma canonica e l'elenco delle impronte.

    Forma canonica: i percorsi assoluti (cartella del progetto, cartella utente) sono
    sostituiti da segnaposto, come nel sync: l'archivio si importa su qualunque PC.
    """
    lp = LocalProject(cfg, project)
    man = lp.manifest()
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = Path(out).expanduser() if out else \
        cfg.home / "exports" / f"{safe_name(project)}-{stamp}.zip"
    if dest.is_dir():
        dest = dest / f"{safe_name(project)}-{stamp}.zip"
    dest.parent.mkdir(parents=True, exist_ok=True)
    items: Dict[str, Dict[str, Any]] = {}
    tmp = dest.with_name(dest.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        for key in sorted(man):
            try:
                fh, size, sha, mtime = lp.open_read(key)
            except (FileNotFoundError, OSError):
                continue
            with fh:
                data = fh.read()
            if sha256_bytes(data) != sha:
                raise CBError(f"{key}: il file e' cambiato durante l'esportazione, riprovare")
            zi = zipfile.ZipInfo("items/" + key,
                                 _dt.datetime.fromtimestamp(max(mtime, 315532800)).timetuple()[:6])
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
            items[key] = {"h": sha, "s": size, "m": mtime}
        meta = {"format": EXPORT_FORMAT, "version": __version__, "project": project,
                "machine": cfg.machine, "time": now_iso(), "type": lp.kind,
                "components": dict(lp.comps),
                "include": lp.includes, "exclude": list(lp.pcfg.get("exclude", [])),
                "skipped": list(lp.skipped), "items": items}
        z.writestr(EXPORT_META, json.dumps(meta, ensure_ascii=False, indent=2))
    os.replace(str(tmp), str(dest))
    return {"path": str(dest), "items": len(items), "bytes": sum(v["s"] for v in items.values()),
            "size": dest.stat().st_size, "skipped": list(lp.skipped)}


def read_export(path: str) -> Dict[str, Any]:
    with zipfile.ZipFile(Path(path).expanduser()) as z:
        try:
            meta = json.loads(z.read(EXPORT_META).decode("utf-8"))
        except KeyError:
            raise CBError(f"{path} non e' un'esportazione di Claude Bridge") from None
    if meta.get("format") != EXPORT_FORMAT:
        raise CBError(f"formato di esportazione non riconosciuto: {meta.get('format')}")
    return meta


def import_project(cfg: Config, path: str, dest: str, name: Optional[str] = None
                   ) -> Dict[str, Any]:
    """Importa un'esportazione nella cartella `dest`, verificando ogni impronta.

    Se la cartella contiene gia' un file con lo stesso nome e contenuto diverso, il file
    importato viene salvato come copia di conflitto: nulla viene sovrascritto.
    """
    meta = read_export(path)
    project = safe_name(name or meta["project"])
    kind = meta.get("type", "project")
    if project in cfg.data["projects"]:
        raise CBError(f"il progetto '{project}' esiste gia' su questo PC: scegliere un altro "
                      "nome (--name)")
    zpath = Path(path).expanduser()
    with zipfile.ZipFile(zpath) as z:
        # verifica di tutte le impronte prima di scrivere qualunque cosa
        for key, v in meta["items"].items():
            if sha256_bytes(z.read("items/" + key)) != v["h"]:
                raise CBError(f"archivio danneggiato: impronta diversa per {key}")
        entry = cfg.add_project(project, "" if kind == "global" else dest,
                                dict(meta.get("components") or {}), kind=kind)
        if kind == "global":
            entry["include"] = list(meta.get("include") or entry["include"])
        entry["exclude"] = list(meta.get("exclude") or [])
        cfg.save()
        lp = LocalProject(cfg, project)
        written = conflicts = 0
        for key, v in sorted(meta["items"].items()):
            data = z.read("items/" + key)
            cur = lp.current(key)
            if cur == v["h"]:
                continue
            target = key if cur is None else conflict_key(key, "import")
            if cur is not None:
                conflicts += 1
            lp.write_bytes(target, data, float(v.get("m") or 0) or None, None)
            written += 1
    return {"project": project, "path": cfg.data["projects"][project]["path"],
            "written": written, "conflicts": conflicts, "from": meta.get("machine"),
            "time": meta.get("time")}


# ---------------------------------------------------------------------- #
# Apertura
# ---------------------------------------------------------------------- #
def open_folder(path: Path) -> None:
    if not path.exists():
        raise CBError(f"{path} non esiste")
    if sys.platform == "win32":
        os.startfile(str(path))  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def claude_command() -> Optional[str]:
    return shutil.which("claude") or shutil.which("claude.cmd") or shutil.which("claude.exe")


def open_claude(path: Path) -> str:
    """Apre un terminale nella cartella del progetto con Claude Code avviato."""
    if not path.is_dir():
        raise CBError(f"{path} non esiste")
    exe = claude_command()
    if not exe:
        raise CBError("Claude Code (comando `claude`) non trovato: installarlo da "
                      "https://claude.com/claude-code oppure aprire la cartella e avviarlo da li'")
    if sys.platform == "win32":
        subprocess.Popen(["cmd", "/c", "start", "Claude Code", "/D", str(path), "cmd", "/k",
                          "claude"], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    elif sys.platform == "darwin":
        script = f'tell application "Terminal" to do script "cd {str(path)!r} && claude"'
        subprocess.Popen(["osascript", "-e", script])
    else:
        term = shutil.which("x-terminal-emulator") or shutil.which("gnome-terminal") or \
            shutil.which("konsole") or shutil.which("xterm")
        if not term:
            raise CBError("nessun terminale trovato: aprire un terminale nella cartella e "
                          "avviare `claude`")
        subprocess.Popen([term, "-e", "bash", "-lc", f"cd {str(path)!r} && claude; exec bash"])
    return f"Claude Code avviato in {path}"
