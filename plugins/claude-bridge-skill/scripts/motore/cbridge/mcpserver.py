"""Server MCP di Claude Bridge (dalla 4.0): Claude usa Claude Bridge come strumento.

`cbridge mcp serve` parla il Model Context Protocol su stdio (JSON-RPC 2.0, un messaggio
JSON per riga). `cbridge mcp install` lo registra:
  - in Claude Code, ambito utente: voce `mcpServers.claude-bridge` di ~/.claude.json
    (o del file indicato da claude.claude_json / CLAUDE_CONFIG_DIR);
  - in Claude Desktop: voce `mcpServers.claude-bridge` di claude_desktop_config.json.
Le voci esistenti con altri nomi non vengono toccate; prima di scrivere si salva una
copia `<file>.cbridge-bak`. `cbridge mcp uninstall` toglie solo la voce `claude-bridge`.

Strumenti esposti (tutti in italiano; quelli che modificano qualcosa lo dichiarano):
  stato, anteprima_sync, sync, simula, cerca_chat, titolarita', prendi_in_carico,
  passaggio_consegne, punti_ripristino. Nessuno strumento cancella file o espone segreti.
"""

from __future__ import annotations

import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, TextIO

from . import __version__
from .common import CBError, atomic_write_bytes
from .config import Config

SERVER_NAME = "claude-bridge"
PROTOCOLS = ["2024-11-05", "2025-03-26", "2025-06-18"]


def _schema(props: Dict[str, Any], required: Optional[List[str]] = None) -> Dict[str, Any]:
    return {"type": "object", "properties": props, "required": required or []}


_P = {"type": "string", "description": "nome del progetto"}
_PEER = {"type": "string", "description": "PC abbinato (facoltativo se uno solo)"}

TOOLS: List[Dict[str, Any]] = [
    {"name": "stato", "description": "Stato di Claude Bridge: PC abbinati, progetti, "
     "ultimo sync, titolarita'. Non modifica nulla.",
     "inputSchema": _schema({}), "annotations": {"readOnlyHint": True}},
    {"name": "anteprima_sync", "description": "Che cosa cambierebbe sincronizzando ora "
     "(nessuna modifica).", "inputSchema": _schema({"progetto": _P, "peer": _PEER}),
     "annotations": {"readOnlyHint": True}},
    {"name": "sync", "description": "Sincronizza ora con il PC abbinato. MODIFICA i file "
     "di entrambi i PC (con punto di ripristino).",
     "inputSchema": _schema({"progetto": _P, "peer": _PEER}),
     "annotations": {"readOnlyHint": False, "destructiveHint": False}},
    {"name": "simula", "description": "Simulazione di un trasferimento: che cosa arriva "
     "identico, che cosa adattato, che cosa si perde e come rimediare. Non modifica nulla.",
     "inputSchema": _schema({"operazione": {"type": "string", "description":
                             "sync | push | pull | harness | account"},
                             "progetto": _P, "peer": _PEER,
                             "verso": {"type": "string", "description":
                                       "harness o account di destinazione"}},
                            ["operazione", "progetto"]),
     "annotations": {"readOnlyHint": True}},
    {"name": "cerca_chat", "description": "Cerca un testo nelle conversazioni di Claude "
     "Code dei progetti (anche sul PC abbinato con peer).",
     "inputSchema": _schema({"testo": {"type": "string"}, "progetto": _P, "peer": _PEER},
                            ["testo"]), "annotations": {"readOnlyHint": True}},
    {"name": "titolarita", "description": "Chi e' titolare di ogni progetto (prenotazione).",
     "inputSchema": _schema({}), "annotations": {"readOnlyHint": True}},
    {"name": "prendi_in_carico", "description": "Prende in carico il progetto su questo PC: "
     "l'altro PC diventa sola lettura. MODIFICA la prenotazione.",
     "inputSchema": _schema({"progetto": _P, "peer": _PEER}, ["progetto"]),
     "annotations": {"readOnlyHint": False}},
    {"name": "passaggio_consegne", "description": "Sincronizza, lascia una nota di "
     "passaggio e passa il progetto all'altro PC. MODIFICA prenotazione e file.",
     "inputSchema": _schema({"progetto": _P, "peer": _PEER,
                             "messaggio": {"type": "string"}}, ["progetto"]),
     "annotations": {"readOnlyHint": False}},
    {"name": "punti_ripristino", "description": "Elenca i punti di ripristino di un "
     "progetto (per annullare un sync usare `cbridge rollback`).",
     "inputSchema": _schema({"progetto": _P}, ["progetto"]),
     "annotations": {"readOnlyHint": True}},
]


def _capture(fn: Callable[[], Any]) -> str:
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = fn()
    text = buf.getvalue().strip()
    if rc not in (None, 0):
        text += f"\n(codice di uscita {rc})"
    return text or "(nessun output)"


def call_tool(cfg_loader: Callable[[], Config], name: str, a: Dict[str, Any]) -> str:
    from . import cli, engine, ownership, restorepoints
    cfg = cfg_loader()
    peer_arg = a.get("peer") or None
    proj = a.get("progetto") or None
    if name == "stato":
        return _capture(lambda: cli.cmd_status(cli.argparse.Namespace(home=str(cfg.home))))
    if name == "titolarita":
        return "\n".join(f"- {n}: {ownership.describe(cfg, n)}"
                         for n in sorted(cfg.data["projects"])) or "nessun progetto"
    if name == "punti_ripristino":
        pts = restorepoints.points(cfg, str(proj))
        return "\n".join(restorepoints.describe(p) for p in pts) or "nessun punto di ripristino"
    peer = cli._default_peer(cfg, peer_arg)
    if name == "anteprima_sync":
        reps = engine.preview_sync(cfg, peer, [proj] if proj else None)
        out = []
        for r in reps:
            out += engine.plan_summary(r)
        return "\n".join(out) or "niente da fare"
    if name == "sync":
        reps = engine.sync_peer(cfg, peer, [proj] if proj else None)
        return "\n".join(r.summary() + "".join(f"\n  [avviso] {e}" for e in r.errors)
                         for r in reps) or "nessun progetto in comune"
    if name == "simula":
        from . import simulate
        res = simulate.run(cfg, str(a.get("operazione")), str(proj), peer=peer,
                           target=a.get("verso") or "")
        return "\n".join(simulate.lines(res))
    if name == "cerca_chat":
        from . import chatsearch
        q = str(a.get("testo", ""))
        if peer_arg:
            rp, _ = engine.connect(cfg, peer)
            try:
                hits = rp.search(q, [proj] if proj else None).get("hits", [])
            finally:
                rp.close()
            return "\n".join(chatsearch.lines(hits, peer))
        return "\n".join(chatsearch.lines(chatsearch.search(cfg, q, [proj] if proj else None)))
    if name == "prendi_in_carico":
        return engine.take_ownership(cfg, peer, str(proj))
    if name == "passaggio_consegne":
        from . import handoff
        return "\n".join(handoff.lines(handoff.handoff(cfg, peer, str(proj),
                                                       str(a.get("messaggio") or ""))))
    raise CBError(f"strumento sconosciuto: {name}")


def handle(cfg_loader: Callable[[], Config], msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    mid = msg.get("id")
    method = msg.get("method", "")
    if mid is None:
        return None                      # notifica (es. notifications/initialized)

    def ok(result: Dict[str, Any]) -> Dict[str, Any]:
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    if method == "initialize":
        want = (msg.get("params") or {}).get("protocolVersion")
        ver = want if want in PROTOCOLS else PROTOCOLS[-1]
        return ok({"protocolVersion": ver, "capabilities": {"tools": {}},
                   "serverInfo": {"name": SERVER_NAME, "version": __version__},
                   "instructions": "Claude Bridge sincronizza progetti Claude fra due PC. "
                                   "Usare prima gli strumenti in sola lettura (stato, "
                                   "anteprima_sync, simula) e chiedere conferma all'utente "
                                   "prima di sync, prendi_in_carico, passaggio_consegne."})
    if method == "ping":
        return ok({})
    if method == "tools/list":
        return ok({"tools": TOOLS})
    if method == "tools/call":
        p = msg.get("params") or {}
        try:
            text = call_tool(cfg_loader, str(p.get("name")), p.get("arguments") or {})
            return ok({"content": [{"type": "text", "text": text}], "isError": False})
        except Exception as exc:  # noqa: BLE001 - l'errore va a Claude, non chiude il server
            return ok({"content": [{"type": "text", "text": f"[errore] {exc}"}],
                       "isError": True})
    return {"jsonrpc": "2.0", "id": mid,
            "error": {"code": -32601, "message": f"metodo non supportato: {method}"}}


def serve(cfg_loader: Callable[[], Config], fin: TextIO = sys.stdin,
          fout: TextIO = sys.stdout) -> None:
    for line in fin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            resp: Optional[Dict[str, Any]] = {
                "jsonrpc": "2.0", "id": None,
                "error": {"code": -32700, "message": "JSON non valido"}}
        else:
            resp = handle(cfg_loader, msg) if isinstance(msg, dict) else {
                "jsonrpc": "2.0", "id": None,
                "error": {"code": -32600, "message": "richiesta non valida"}}
        if resp is not None:
            fout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            fout.flush()


# ---------------------------------------------------------------------- #
# Registrazione in Claude Code e Claude Desktop
# ---------------------------------------------------------------------- #
def server_entry(home: Optional[str] = None) -> Dict[str, Any]:
    from . import launch
    cmd = launch.base_cmd(False)
    args = cmd[1:] + (["--home", home] if home else []) + ["mcp", "serve"]
    return {"type": "stdio", "command": cmd[0], "args": args, "env": {}}


def _edit(path: Path, fn: Callable[[Dict[str, Any]], bool]) -> bool:
    data: Dict[str, Any] = {}
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise CBError(f"{path} non e' JSON valido: non lo modifico ({exc})") from None
        if not isinstance(data, dict):
            raise CBError(f"{path}: contenuto inatteso, non lo modifico")
    if not fn(data):
        return False
    if path.is_file():
        bak = path.with_name(path.name + ".cbridge-bak")
        bak.write_bytes(path.read_bytes())
    atomic_write_bytes(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n")
                       .encode("utf-8"))
    return True


def install(cfg: Config, desktop: bool = True, home: Optional[str] = None) -> List[str]:
    from .envcheck import desktop_config_path
    entry = server_entry(home)
    done = []

    def add_code(d: Dict[str, Any]) -> bool:
        m = d.setdefault("mcpServers", {})
        if m.get(SERVER_NAME) == entry:
            return False
        m[SERVER_NAME] = entry
        return True
    if _edit(cfg.claude_json, add_code):
        done.append(f"Claude Code: {cfg.claude_json}")
    if desktop:
        dp = desktop_config_path(cfg)
        dentry = {k: v for k, v in entry.items() if k != "type"}

        def add_desk(d: Dict[str, Any]) -> bool:
            m = d.setdefault("mcpServers", {})
            if m.get(SERVER_NAME) == dentry:
                return False
            m[SERVER_NAME] = dentry
            return True
        if dp.parent.is_dir() and _edit(dp, add_desk):
            done.append(f"Claude Desktop: {dp}")
    return done


def uninstall(cfg: Config) -> List[str]:
    from .envcheck import desktop_config_path
    done = []

    def rm(d: Dict[str, Any]) -> bool:
        m = d.get("mcpServers")
        if isinstance(m, dict) and SERVER_NAME in m:
            del m[SERVER_NAME]
            return True
        return False
    for p in (cfg.claude_json, desktop_config_path(cfg)):
        if p.is_file() and _edit(p, rm):
            done.append(str(p))
    return done
