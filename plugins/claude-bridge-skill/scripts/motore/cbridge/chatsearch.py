"""Ricerca nelle conversazioni di Claude Code (dalla 4.0): `cbridge chats search`.

Cerca un testo nelle sessioni (file .jsonl della storia) dei progetti configurati e,
su richiesta, anche in tutte le cartelle di storia di Claude Code di questo PC
(`--tutte`). Con `--peer` la stessa ricerca viene eseguita sul PC abbinato tramite
`GET /v1/search` (solo se l'altro PC lo consente: `server.share_search`, attivo di
default perche' l'altro PC e' gia' autorizzato a sincronizzare le stesse conversazioni).

Si cercano i testi dei messaggi dell'utente e delle risposte (non i risultati degli
strumenti, se non con `--strumenti`). Ricerca senza distinzione fra maiuscole e
minuscole; piu' parole = tutte presenti nello stesso messaggio; "fra virgolette" = frase.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .config import Config

MAX_HITS = 200
SNIPPET = 160


def _terms(query: str) -> List[str]:
    try:
        parts = shlex.split(query)
    except ValueError:
        parts = query.split()
    return [p.lower() for p in parts if p.strip()]


def message_text(o: Dict[str, Any], tools: bool = False) -> Tuple[str, str]:
    """(ruolo, testo) di una riga di storia; ruolo "" se la riga non e' un messaggio."""
    typ = o.get("type")
    if typ not in ("user", "assistant"):
        return "", ""
    msg = o.get("message")
    c = msg.get("content") if isinstance(msg, dict) else msg
    parts: List[str] = []
    if isinstance(c, str):
        parts.append(c)
    elif isinstance(c, list):
        for x in c:
            if not isinstance(x, dict):
                continue
            if x.get("type") == "text":
                parts.append(str(x.get("text", "")))
            elif tools and x.get("type") == "tool_result":
                cc = x.get("content")
                if isinstance(cc, str):
                    parts.append(cc)
                elif isinstance(cc, list):
                    parts += [str(y.get("text", "")) for y in cc if isinstance(y, dict)]
            elif tools and x.get("type") == "tool_use":
                parts.append(json.dumps(x.get("input", {}), ensure_ascii=False))
    return typ, "\n".join(p for p in parts if p)


def _snippet(text: str, term: str) -> str:
    i = text.lower().find(term)
    if i < 0:
        i = 0
    a = max(0, i - SNIPPET // 2)
    s = text[a:a + SNIPPET].replace("\n", " ").strip()
    return ("…" if a > 0 else "") + s + ("…" if a + SNIPPET < len(text) else "")


def search_dirs(dirs: Iterable[Tuple[str, Path]], query: str, tools: bool = False,
                limit: int = MAX_HITS) -> List[Dict[str, Any]]:
    terms = _terms(query)
    if not terms:
        return []
    hits: List[Dict[str, Any]] = []
    for label, d in dirs:
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.jsonl"), key=lambda p: -p.stat().st_mtime):
            try:
                fh = open(f, "r", encoding="utf-8", errors="replace")
            except OSError:
                continue
            with fh:
                for n, line in enumerate(fh, 1):
                    low = line.lower()
                    if not all(t in low for t in terms):
                        continue        # filtro rapido sulla riga grezza
                    try:
                        o = json.loads(line)
                    except ValueError:
                        continue
                    role, text = message_text(o, tools)
                    if not role or not all(t in text.lower() for t in terms):
                        continue
                    hits.append({"project": label, "session": f.stem, "line": n,
                                 "role": "utente" if role == "user" else "Claude",
                                 "time": str(o.get("timestamp", ""))[:19],
                                 "text": _snippet(text, terms[0])})
                    if len(hits) >= limit:
                        return hits
    return hits


def local_dirs(cfg: Config, projects: Optional[List[str]] = None,
               everything: bool = False) -> List[Tuple[str, Path]]:
    from .local import LocalProject
    out: List[Tuple[str, Path]] = []
    seen = set()
    for n in sorted(cfg.data["projects"]):
        if projects and n not in projects:
            continue
        if cfg.data["projects"][n].get("type", "project") != "project":
            continue
        try:
            d = LocalProject(cfg, n).history_dir
        except Exception:  # noqa: BLE001 - un progetto mal configurato non ferma la ricerca
            continue
        out.append((n, d))
        seen.add(str(d))
    if everything:
        base = cfg.claude_dir / "projects"
        if base.is_dir():
            for d in sorted(base.iterdir()):
                if d.is_dir() and str(d) not in seen:
                    out.append((d.name, d))
    return out


def search(cfg: Config, query: str, projects: Optional[List[str]] = None,
           everything: bool = False, tools: bool = False,
           limit: int = MAX_HITS) -> List[Dict[str, Any]]:
    return search_dirs(local_dirs(cfg, projects, everything), query, tools, limit)


def lines(hits: List[Dict[str, Any]], where: str = "") -> List[str]:
    if not hits:
        return [f"Nessun risultato{(' su ' + where) if where else ''}."]
    out = [f"{len(hits)} risultati{(' su ' + where) if where else ''}:"]
    for h in hits:
        out.append(f"- [{h['project']}] {h['time']} {h['role']} (sessione "
                   f"{h['session'][:8]}, riga {h['line']}): {h['text']}")
    if len(hits) >= MAX_HITS:
        out.append(f"  (mostrati i primi {MAX_HITS}: restringere la ricerca)")
    return out


def valid_query(q: str) -> bool:
    return bool(q.strip()) and len(q) <= 500 and not re.search(r"[\x00-\x08]", q)
