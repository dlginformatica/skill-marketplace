"""Passaggio di consegne a un altro PC (dalla 4.0): `cbridge handoff <progetto>`.

In un solo comando:
  1. sincronizza il progetto con il PC abbinato (file, conversazioni, memoria, todo);
  2. scrive nella memoria del progetto una nota di passaggio (`HANDOFF.md` nella cartella
     memory della storia di Claude Code) con l'ultima sessione, i file modificati di
     recente e l'eventuale messaggio dell'utente: Claude Code sull'altro PC la ritrova;
  3. sincronizza di nuovo, cosi' la nota arriva subito;
  4. passa la titolarita' al PC abbinato (con la prenotazione attiva, questo PC diventa
     sola lettura);
  5. restituisce il comando da usare sull'altro PC per riprendere la conversazione:
     `claude --resume <id-sessione>` nella cartella del progetto (oppure `claude -c`).

Riferimento per le opzioni di Claude Code: code.claude.com/docs/en/cli-reference
(`--continue`/`-c` riprende la conversazione piu' recente della cartella corrente;
`--resume`/`-r` riprende una sessione per ID o per nome).
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List

from . import ownership
from .common import CBError, atomic_write_bytes
from .config import Config
from .local import LocalProject

NOTE = "HANDOFF.md"


def last_session(lp: LocalProject) -> Dict[str, Any]:
    """Sessione piu' recente: id, data, ultimo messaggio dell'utente (troncato)."""
    hd = lp.history_dir
    best = None
    for p in hd.glob("*.jsonl") if hd.is_dir() else []:
        try:
            m = p.stat().st_mtime
        except OSError:
            continue
        if best is None or m > best[0]:
            best = (m, p)
    if best is None:
        return {}
    last_user = ""
    try:
        with open(best[1], "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                if o.get("type") == "user":
                    msg = o.get("message") or {}
                    c = msg.get("content") if isinstance(msg, dict) else msg
                    if isinstance(c, list):
                        c = " ".join(x.get("text", "") for x in c
                                     if isinstance(x, dict) and x.get("type") == "text")
                    if isinstance(c, str) and c.strip():
                        last_user = c.strip()
    except OSError:
        pass
    return {"id": best[1].stem, "mtime": best[0], "last_user": last_user[:400]}


def recent_files(lp: LocalProject, hours: float = 24.0, limit: int = 15) -> List[str]:
    cutoff = time.time() - hours * 3600
    out = []
    for key, v in lp.manifest().items():
        if key.startswith("f/") and float(v.get("m", 0)) >= cutoff:
            out.append((float(v["m"]), key[2:]))
    return [k for _, k in sorted(out, reverse=True)[:limit]]


def write_note(cfg: Config, project: str, to_machine: str, message: str = "") -> Path:
    lp = LocalProject(cfg, project)
    sess = last_session(lp)
    files = recent_files(lp)
    when = time.strftime("%d/%m/%Y %H:%M")
    lines = [f"# Passaggio di consegne: da {cfg.machine} a {to_machine} ({when})", ""]
    if message:
        lines += ["## Messaggio", "", message, ""]
    if sess:
        lines += ["## Ultima sessione", "",
                  f"- ID: `{sess['id']}` (riprendere con `claude --resume {sess['id']}` "
                  f"nella cartella del progetto)",
                  f"- ultima attivita': "
                  f"{time.strftime('%d/%m/%Y %H:%M', time.localtime(sess['mtime']))}"]
        if sess.get("last_user"):
            lines.append("- ultima richiesta: " + sess["last_user"].replace("\n", " "))
        lines.append("")
    if files:
        lines += ["## File modificati nelle ultime 24 ore", ""] + [f"- {f}" for f in files]
        lines.append("")
    lines += ["Nota scritta da Claude Bridge (`cbridge handoff`). Puo' essere cancellata.", ""]
    path = lp.history_dir / "memory" / NOTE
    atomic_write_bytes(path, "\n".join(lines).encode("utf-8"))
    return path


def handoff(cfg: Config, peer: str, project: str, message: str = "",
            keep_owner: bool = False) -> Dict[str, Any]:
    from .engine import connect, sync_project
    cfg.project(project)
    if ownership.is_locked_here(cfg, project):
        raise CBError(f"{project}: questo PC non e' titolare; il passaggio di consegne parte "
                      f"dal PC su cui si sta lavorando")
    rp, info = connect(cfg, peer)
    try:
        if project not in info.get("projects", []):
            raise CBError(f"{project} non esiste su {peer}: inviarlo prima con "
                          f"`cbridge push-project {project}`")
        other = info.get("machine") or peer
        r1 = sync_project(cfg, peer, project, remote=rp)
        note = write_note(cfg, project, other, message)
        r2 = sync_project(cfg, peer, project, remote=rp)
        moved = ""
        if not keep_owner:
            cur = ownership.get(cfg, project)
            new = {"owner": other, "epoch": cur["epoch"] + 1}
            rp.owner(project, new)
            ownership.apply(cfg, project, new)
            ownership.enforce(cfg, project)
            moved = other
        sess = last_session(LocalProject(cfg, project))
    finally:
        rp.close()
    return {"project": project, "to": other, "note": str(note), "owner": moved,
            "session": sess.get("id", ""),
            "resume": (f"claude --resume {sess['id']}" if sess.get("id") else "claude -c"),
            "errors": r1.errors + r2.errors,
            "sent": r1.counts().get("PUSH", 0) + r2.counts().get("PUSH", 0)}


def lines(res: Dict[str, Any]) -> List[str]:
    out = [f"Passaggio di consegne di {res['project']} a {res['to']} completato."]
    out.append(f"  file inviati: {res['sent']}; nota: {res['note']}")
    if res["owner"]:
        out.append(f"  titolare ora: {res['owner']} (qui sola lettura)")
    out.append(f"  sull'altro PC, nella cartella del progetto: {res['resume']}")
    for e in res["errors"]:
        out.append(f"  [avviso] {e}")
    return out
