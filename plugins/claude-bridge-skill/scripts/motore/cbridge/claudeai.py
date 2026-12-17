"""Chat di claude.ai: archivio leggibile dall'esportazione dei dati (dalla 4.0).

Le conversazioni di claude.ai (sito, app Desktop e mobile) non stanno sul PC: si
ottengono con Impostazioni > Privacy > Esporta dati; il collegamento arriva per email
e vale 24 ore. Sui piani Team ed Enterprise l'esportazione per il singolo utente e'
possibile solo se un proprietario dell'organizzazione l'ha consentita. Il pacchetto
contiene le conversazioni e i dati dell'account; NON contiene i file caricati ne' il
contenuto degli artefatti. Fonte: support.claude.com, articolo 9450526.
Claude.ai non consente di importare quelle conversazioni in un altro account personale:
questo modulo le rende quindi un archivio consultabile e collegabile ai progetti.

  cbridge account chats import <export.zip|cartella> [--out D] [--collega PROGETTO]
      crea D/index.md, una pagina Markdown per conversazione (D/conversazioni/), una
      cartella per progetto di claude.ai con le istruzioni e i documenti di conoscenza
      (D/progetti/<nome>/), e chats.json per la ricerca. Con --collega l'archivio viene
      copiato nella cartella `claude-ai-chat/` del progetto di Claude Code e CLAUDE.md
      riceve una sezione che lo indica (aggiunta in fondo, nulla viene tolto).
  cbridge account chats search <testo> [--out D]
      cerca nell'archivio.
I dati dell'account (users.json: nome, email) non vengono copiati nell'archivio.
"""

from __future__ import annotations

import json
import re
import shlex
import zipfile
from pathlib import Path
from typing import Any, Dict, List

from .common import CBError

INDEX_SECTION = "## Chat di claude.ai collegate (Claude Bridge)"


def _read_sources(src: str) -> Dict[str, Any]:
    p = Path(src).expanduser()
    out: Dict[str, Any] = {}

    def take(name: str, data: bytes) -> None:
        base = name.rsplit("/", 1)[-1]
        if base in ("conversations.json", "projects.json"):
            try:
                out[base] = json.loads(data.decode("utf-8"))
            except ValueError as exc:
                raise CBError(f"{name}: JSON non valido ({exc})") from None
    if p.is_file() and zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            for n in z.namelist():
                if n.endswith((".json",)):
                    take(n, z.read(n))
    elif p.is_dir():
        for f in p.rglob("*.json"):
            take(f.name, f.read_bytes())
    elif p.is_file():
        take(p.name, p.read_bytes())
    else:
        raise CBError(f"{src}: file o cartella inesistente")
    if "conversations.json" not in out:
        raise CBError("conversations.json non trovato: indicare lo zip dell'esportazione di "
                      "claude.ai o la cartella estratta")
    return out


def _slug(s: str, n: int = 60) -> str:
    s = re.sub(r"[^\w\- ]+", "", s, flags=re.UNICODE).strip().replace(" ", "-")
    return (s[:n] or "senza-titolo").strip("-") or "senza-titolo"


def _msg_text(m: Dict[str, Any]) -> str:
    t = m.get("text")
    if isinstance(t, str) and t.strip():
        return t
    parts = []
    for c in m.get("content") or []:
        if isinstance(c, dict) and c.get("type") == "text":
            parts.append(str(c.get("text", "")))
    return "\n".join(parts)


def conversation_md(c: Dict[str, Any]) -> str:
    title = c.get("name") or "(senza titolo)"
    out = [f"# {title}", "",
           f"- creata: {str(c.get('created_at', ''))[:19]}; aggiornata: "
           f"{str(c.get('updated_at', ''))[:19]}",
           f"- id claude.ai: `{c.get('uuid', '')}`", ""]
    for m in c.get("chat_messages") or []:
        who = "Utente" if m.get("sender") == "human" else "Claude"
        out += [f"## {who} · {str(m.get('created_at', ''))[:19]}", "", _msg_text(m).strip(), ""]
        atts = [a.get("file_name") for a in (m.get("attachments") or []) if isinstance(a, dict)]
        files = [f.get("file_name") for f in (m.get("files") or []) if isinstance(f, dict)]
        names = [x for x in atts + files if x]
        if names:
            out += ["Allegati (contenuto non incluso nell'esportazione): " +
                    ", ".join(names), ""]
    return "\r\n".join(out)


def build_archive(src: str, out: str) -> Dict[str, Any]:
    data = _read_sources(src)
    convs = data["conversations.json"]
    if not isinstance(convs, list):
        raise CBError("conversations.json: formato inatteso (attesa una lista)")
    root = Path(out).expanduser()
    cdir = root / "conversazioni"
    cdir.mkdir(parents=True, exist_ok=True)
    index = ["# Archivio delle chat di claude.ai", "",
             f"{len(convs)} conversazioni. Generato da Claude Bridge "
             "(`cbridge account chats import`).", "",
             "Limiti dell'esportazione: i file caricati e il contenuto degli artefatti non "
             "sono inclusi; restano i loro nomi.", "", "## Conversazioni", ""]
    entries = []
    used = set()
    for c in sorted(convs, key=lambda x: str(x.get("updated_at", "")), reverse=True):
        if not isinstance(c, dict):
            continue
        day = str(c.get("created_at", ""))[:10] or "senza-data"
        base = f"{day}_{_slug(str(c.get('name') or ''))}"
        name = base
        i = 2
        while name in used:
            name = f"{base}-{i}"
            i += 1
        used.add(name)
        (cdir / f"{name}.md").write_bytes(conversation_md(c).encode("utf-8"))
        msgs = c.get("chat_messages") or []
        index.append(f"- {day} [{c.get('name') or '(senza titolo)'}](conversazioni/{name}.md)"
                     f" ({len(msgs)} messaggi)")
        entries.append({"file": f"conversazioni/{name}.md", "title": c.get("name") or "",
                        "uuid": c.get("uuid", ""), "created": c.get("created_at", ""),
                        "messages": [{"who": m.get("sender"), "text": _msg_text(m)}
                                     for m in msgs]})
    nproj = 0
    projs = data.get("projects.json")
    if isinstance(projs, list) and projs:
        index += ["", "## Progetti di claude.ai", ""]
        for p in projs:
            if not isinstance(p, dict):
                continue
            pdir = root / "progetti" / _slug(str(p.get("name") or "progetto"))
            pdir.mkdir(parents=True, exist_ok=True)
            lines = [f"# Progetto {p.get('name', '')}", "", str(p.get("description") or ""), ""]
            if p.get("prompt_template"):
                lines += ["## Istruzioni del progetto", "", str(p["prompt_template"]), ""]
            (pdir / "PROGETTO.md").write_bytes("\r\n".join(lines).encode("utf-8"))
            for d in p.get("docs") or []:
                if isinstance(d, dict) and d.get("filename"):
                    fn = Path(str(d["filename"])).name or "documento.txt"
                    (pdir / fn).write_text(str(d.get("content", "")), encoding="utf-8")
            nproj += 1
            index.append(f"- [{p.get('name', '')}](progetti/{pdir.name}/PROGETTO.md)")
    (root / "index.md").write_bytes("\r\n".join(index + [""]).encode("utf-8"))
    (root / "chats.json").write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
    return {"out": str(root), "conversations": len(entries), "projects": nproj}


def search(out: str, query: str, limit: int = 100) -> List[Dict[str, Any]]:
    p = Path(out).expanduser() / "chats.json"
    if not p.is_file():
        raise CBError(f"archivio non trovato in {out}: eseguire prima `cbridge account chats "
                      f"import`")
    try:
        terms = [t.lower() for t in shlex.split(query)]
    except ValueError:
        terms = [t.lower() for t in query.split()]
    hits = []
    for e in json.loads(p.read_text(encoding="utf-8")):
        for m in e.get("messages", []):
            low = (m.get("text") or "").lower()
            if terms and all(t in low for t in terms):
                i = low.find(terms[0])
                snip = (m.get("text") or "")[max(0, i - 70): i + 90].replace("\n", " ")
                hits.append({"file": e["file"], "title": e["title"],
                             "who": "utente" if m.get("who") == "human" else "Claude",
                             "text": snip})
                if len(hits) >= limit:
                    return hits
    return hits


def link_to_project(archive: str, project_root: Path, add_claude_md: bool = True
                    ) -> Dict[str, Any]:
    import shutil
    src = Path(archive).expanduser()
    dest = project_root / "claude-ai-chat"
    if dest.exists():
        raise CBError(f"{dest} esiste gia': toglierla o scegliere un altro progetto")
    shutil.copytree(str(src), str(dest))
    added = False
    if add_claude_md:
        cm = project_root / "CLAUDE.md"
        old = cm.read_text(encoding="utf-8") if cm.is_file() else ""
        if INDEX_SECTION not in old:
            nl = "\r\n" if "\r\n" in old else "\n"
            text = (old.rstrip() + nl + nl if old.strip() else "") + INDEX_SECTION + nl + nl + \
                ("Le conversazioni avute su claude.ai per questo lavoro sono archiviate in "
                 "`claude-ai-chat/` (indice: `claude-ai-chat/index.md`). Consultarle quando "
                 "servono decisioni o contesto precedenti." + nl)
            cm.write_bytes(text.encode("utf-8"))   # write_text(newline=) solo da Python 3.10
            added = True
    return {"path": str(dest), "claude_md": added}


def lines_search(hits: List[Dict[str, Any]]) -> List[str]:
    if not hits:
        return ["Nessun risultato nell'archivio delle chat di claude.ai."]
    return [f"{len(hits)} risultati:"] + [f"- {h['title'] or '(senza titolo)'} ({h['file']}),"
                                          f" {h['who']}: …{h['text']}…" for h in hits]
