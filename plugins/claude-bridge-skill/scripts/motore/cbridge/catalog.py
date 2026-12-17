"""Catalogo dei progetti Claude presenti su un PC.

Serve a scegliere un progetto da un elenco invece che dalla sola finestra di
scelta delle cartelle. Fonti, nell'ordine:

  1. ~/.claude.json, chiave "projects": i percorsi che Claude Code conosce
     (con server MCP, permessi, fiducia);
  2. ~/.claude/projects/<cartella-codificata>/: la storia delle chat. Il nome
     codificato non si decodifica in modo univoco, quindi il percorso si legge
     dal campo "cwd" delle sessioni (prime righe dei file .jsonl);
  3. le cartelle radice da esplorare: quella dei progetti ricevuti
     (server.projects_root) e quelle aggiunte dall'utente (catalog.roots):
     ogni sottocartella diretta e' un progetto candidato.

Per ogni progetto: percorso, nome proposto, fonti, numero di sessioni, ultima
attivita', presenza di memoria e di CLAUDE.md, server MCP, se la cartella
esiste e se e' gia' sincronizzato da Claude Bridge (e con quale nome).
Nessuna scrittura: solo lettura di file e metadati.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import Config, safe_name
from .paths import encode_project_dir, is_windows_path

MAX_JSONL_PROBE = 3        # file .jsonl letti per cartella di storia (i piu' recenti)
MAX_LINES_PROBE = 40       # righe lette per file alla ricerca di "cwd"
MAX_ROOT_CHILDREN = 400    # sottocartelle esaminate per ogni cartella radice


def _norm(p: str) -> str:
    """Chiave di confronto fra percorsi (separatori, maiuscole su Windows, barra finale)."""
    if not p:
        return ""
    q = p.replace("/", "\\") if is_windows_path(p) else p
    if len(q) > 3:
        q = q.rstrip("\\/")
    return q.lower() if (is_windows_path(q) or os.name == "nt") else q


def _native(p: str) -> str:
    if is_windows_path(p):
        p = p.replace("/", "\\")
    return p.rstrip("\\/") if len(p) > 3 else p


def _cwd_of(hist: Path) -> str:
    files = sorted(hist.glob("*.jsonl"), key=lambda f: f.stat().st_mtime, reverse=True)
    for f in files[:MAX_JSONL_PROBE]:
        try:
            with f.open("r", encoding="utf-8", errors="replace") as fh:
                for i, line in enumerate(fh):
                    if i >= MAX_LINES_PROBE:
                        break
                    if '"cwd"' not in line:
                        continue
                    try:
                        cwd = json.loads(line).get("cwd")
                    except ValueError:
                        continue
                    if isinstance(cwd, str) and cwd:
                        return cwd
        except OSError:
            continue
    return ""


def _history_info(hist: Path) -> Dict[str, Any]:
    sessions = 0
    last = 0.0
    size = 0
    try:
        for f in hist.iterdir():
            try:
                st = f.stat()
            except OSError:
                continue
            if f.is_file():
                size += st.st_size
                if f.suffix == ".jsonl":
                    sessions += 1
                    last = max(last, st.st_mtime)
    except OSError:
        pass
    return {"sessions": sessions, "last": last, "history_bytes": size,
            "memory": (hist / "memory").is_dir()}


def roots(cfg: Config) -> List[str]:
    """Cartelle radice da esplorare: progetti ricevuti + quelle scelte dall'utente."""
    out = [str(cfg.projects_root)]
    for r in (cfg.data.get("catalog") or {}).get("roots", []):
        if isinstance(r, str) and r and _norm(r) not in {_norm(x) for x in out}:
            out.append(r)
    return out


def scan(cfg: Config, include_roots: bool = True) -> List[Dict[str, Any]]:
    """Elenco dei progetti Claude trovati su questo PC, piu' recenti per primi."""
    found: Dict[str, Dict[str, Any]] = {}

    def entry(path: str, source: str) -> Dict[str, Any]:
        k = _norm(path)
        e = found.get(k)
        if e is None:
            e = found[k] = {"path": _native(path), "sources": [], "sessions": 0, "last": 0.0,
                            "history_bytes": 0, "memory": False, "mcp": 0}
        if source not in e["sources"]:
            e["sources"].append(source)
        return e

    # 1. ~/.claude.json
    try:
        cj = json.loads(cfg.claude_json.read_text(encoding="utf-8"))
        projs = cj.get("projects") if isinstance(cj, dict) else None
        if isinstance(projs, dict):
            for p, v in projs.items():
                if not isinstance(p, str) or not p:
                    continue
                e = entry(p, "Claude Code")
                if isinstance(v, dict) and isinstance(v.get("mcpServers"), dict):
                    e["mcp"] = len(v["mcpServers"])
    except (OSError, ValueError):
        pass

    # 2. storia delle chat
    by_enc = {encode_project_dir(e["path"]): k for k, e in found.items()}
    hroot = cfg.claude_dir / "projects"
    if hroot.is_dir():
        try:
            hdirs = [d for d in hroot.iterdir() if d.is_dir()]
        except OSError:
            hdirs = []
        for d in hdirs:
            k = by_enc.get(d.name)
            if k is not None:
                e = found[k]
                if "storia" not in e["sources"]:
                    e["sources"].append("storia")
            else:
                cwd = _cwd_of(d)
                if not cwd:
                    continue
                e = entry(cwd, "storia")
            info = _history_info(d)
            e["sessions"] += info["sessions"]
            e["last"] = max(e["last"], info["last"])
            e["history_bytes"] += info["history_bytes"]
            e["memory"] = e["memory"] or info["memory"]

    # 3. cartelle radice
    if include_roots:
        for r in roots(cfg):
            rp = Path(r).expanduser()
            if not rp.is_dir():
                continue
            try:
                kids = sorted(c for c in rp.iterdir() if c.is_dir()
                              and not c.name.startswith((".", "_", "$")))[:MAX_ROOT_CHILDREN]
            except OSError:
                continue
            for c in kids:
                entry(str(c), "cartella")

    # stato di ogni voce
    home = _norm(str(cfg.user_home))
    configured = {_norm(str(v.get("path", ""))): n for n, v in cfg.data["projects"].items()
                  if v.get("type", "project") == "project"}
    out: List[Dict[str, Any]] = []
    for k, e in found.items():
        p = Path(e["path"])
        e["exists"] = p.is_dir()
        e["home"] = (k == home)
        e["claude_md"] = e["exists"] and (p / "CLAUDE.md").is_file()
        e["configured_as"] = configured.get(k, "")
        e["name"] = e["configured_as"] or safe_name(p.name or "progetto")
        if not e["last"] and e["exists"]:
            try:
                e["last"] = p.stat().st_mtime
            except OSError:
                pass
        out.append(e)
    out.sort(key=lambda e: (not e["exists"], -e["last"], e["path"].lower()))
    return out


def find(entries: List[Dict[str, Any]], ref: str) -> Optional[Dict[str, Any]]:
    """Voce per numero (1-based, come stampato da `cbridge catalog list`) o per percorso."""
    if ref.isdigit():
        i = int(ref)
        return entries[i - 1] if 1 <= i <= len(entries) else None
    k = _norm(ref)
    for e in entries:
        if _norm(e["path"]) == k:
            return e
    return None


def unique_name(cfg: Config, base: str) -> str:
    name = safe_name(base) or "progetto"
    if name not in cfg.data["projects"]:
        return name
    i = 2
    while f"{name}-{i}" in cfg.data["projects"]:
        i += 1
    return f"{name}-{i}"


def describe(e: Dict[str, Any]) -> str:
    """Riga leggibile: fonti, sessioni, memoria, stato."""
    bits = [", ".join(e["sources"])]
    if e["sessions"]:
        bits.append(f"{e['sessions']} " + ("sessione" if e["sessions"] == 1 else "sessioni"))
    if e["memory"]:
        bits.append("memoria")
    if e.get("claude_md"):
        bits.append("CLAUDE.md")
    if e["mcp"]:
        bits.append(f"{e['mcp']} server MCP")
    if not e["exists"]:
        bits.append("cartella assente")
    if e.get("home"):
        bits.append("cartella utente")
    if e["configured_as"]:
        bits.append(f"gia' sincronizzato come {e['configured_as']}")
    return "; ".join(bits)
