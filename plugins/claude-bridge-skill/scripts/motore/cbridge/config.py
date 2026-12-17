"""Configurazione di Claude Bridge.

Cartella dati: ~/.claude-bridge/ (sovrascrivibile con la variabile d'ambiente
CBRIDGE_HOME o con --home). Contiene config.json, state/, tls/, trash/, logs/.
"""

from __future__ import annotations

import base64
import os
import secrets
import socket
from pathlib import Path
from typing import Any, Dict, List, Optional

from .common import CBError, load_json, save_json

SCHEMA = "claude-bridge/1"
DEFAULT_PORT = 47821

DEFAULT_EXCLUDES: List[str] = [
    ".git/", "node_modules/", ".venv/", "venv/", "env/", "__pycache__/", "*.pyc",
    ".pytest_cache/", ".mypy_cache/", ".ruff_cache/", ".tox/", "dist/", "build/",
    ".DS_Store", "Thumbs.db", "desktop.ini", "~$*", "*.tmp", "*.swp", ".cbtmp-*",
    ".claude-bridge/", ".claude-envsync/", ".capsule-backup/", "_PROGETTO_IN_CARICO_A_*",
]

# Chiavi volatili della voce di progetto in ~/.claude.json: restano locali.
VOLATILE_PREFIXES = ("last", "exampleFiles")

DEFAULT_COMPONENTS: Dict[str, Any] = {
    "files": True,          # cartella del progetto
    "history": True,        # ~/.claude/projects/<cartella-codificata>/ (sessioni, memoria)
    "claude_json": True,    # voce del progetto in ~/.claude.json (MCP, permessi, trust)
    "todos": True,          # ~/.claude/todos/<sessione>-*.json
    "file_history": True,   # ~/.claude/file-history/<sessione>/
    "skills": [],           # skill utente da ~/.claude/skills: elenco di nomi o "all"
    "extra": [],            # cartelle aggiuntive: [{"name": "cowork", "path": "..."}]
}

GLOBAL_ITEMS_DEFAULT = ["CLAUDE.md", "agents/", "commands/", "output-styles/", "settings.json",
                        "keybindings.json"]


def data_home(override: Optional[str] = None) -> Path:
    if override:
        return Path(override).expanduser()
    env = os.environ.get("CBRIDGE_HOME")
    if env:
        return Path(env).expanduser()
    return Path.home() / ".claude-bridge"


def default_machine() -> str:
    name = socket.gethostname() or "pc"
    return "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in name)[:48]


def new_secret() -> str:
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip("=")


def safe_name(name: str) -> str:
    s = "".join(ch if ch.isalnum() or ch in "-_." else "-" for ch in name.strip())
    s = s.strip(".-")
    if not s:
        raise CBError(f"nome non valido: {name!r}")
    return s[:80]


class Config:
    def __init__(self, home: Path, data: Dict[str, Any]) -> None:
        self.home = home
        self.data = data

    # ------------------------------------------------------------------ #
    @property
    def path(self) -> Path:
        return self.home / "config.json"

    @classmethod
    def load(cls, home: Path, must_exist: bool = True) -> "Config":
        p = home / "config.json"
        data = load_json(p, None)
        if data is None:
            if must_exist:
                raise CBError(f"configurazione assente in {home}: eseguire prima `cbridge init`.")
            data = {}
        cfg = cls(home, data)
        cfg._fill_defaults()
        return cfg

    def save(self) -> None:
        self.home.mkdir(parents=True, exist_ok=True)
        save_json(self.path, self.data, mode=0o600)

    def _fill_defaults(self) -> None:
        d = self.data
        d.setdefault("schema", SCHEMA)
        d.setdefault("machine", default_machine())
        d.setdefault("secret", "")
        srv = d.setdefault("server", {})
        srv.setdefault("bind", "0.0.0.0")
        srv.setdefault("port", DEFAULT_PORT)
        srv.setdefault("advertise_host", "")
        srv.setdefault("allow_networks", [])
        srv.setdefault("accept_new_projects", True)
        srv.setdefault("projects_root", "")
        srv.setdefault("discovery", True)
        srv.setdefault("pin_attempts", 5)
        # catalogo: il PC abbinato puo' sfogliare l'elenco dei progetti Claude di questo PC;
        # con remote_share puo' anche chiedere di condividerne uno non ancora sincronizzato
        srv.setdefault("share_catalog", True)
        srv.setdefault("remote_share", False)
        # ambiente: il PC abbinato puo' leggere il profilo (versioni, plugin, nomi dei server
        # MCP) e la configurazione allineabile; le chiavi solo con share_secrets
        srv.setdefault("share_env", True)
        srv.setdefault("share_config", True)
        srv.setdefault("share_secrets", False)
        srv.setdefault("share_search", True)     # ricerca nelle conversazioni dal PC abbinato
        srv.setdefault("never_share_mcp", [])   # server MCP mai condivisi, nemmeno senza segreti
        srv.setdefault("accept_updates", True)   # aggiornamenti inviati dal PC abbinato
        tls = srv.setdefault("tls", {})
        tls.setdefault("enabled", True)
        tls.setdefault("cert", str(self.home / "tls" / "cert.pem"))
        tls.setdefault("key", str(self.home / "tls" / "key.pem"))
        d.setdefault("peers", {})
        d.setdefault("projects", {})
        sy = d.setdefault("sync", {})
        sy.setdefault("interval_seconds", 20)
        sy.setdefault("max_file_mb", 512)
        sy.setdefault("compress", True)
        sy.setdefault("keep_versions", 3)
        sy.setdefault("conflict_policy", "keep-both")
        sy.setdefault("mass_delete_ratio", 0.5)
        sy.setdefault("auto_relocate", True)
        sy.setdefault("paused", False)          # pausa del sync continuo
        sy.setdefault("hours", [])              # fasce orarie del sync continuo
        sy.setdefault("bandwidth_kbps", 0)      # limite di banda (0 = nessuno)
        sy.setdefault("ownership_lease_hours", 24)   # scadenza della prenotazione (0 = mai)
        sy.setdefault("ownership_auto_release", False)
        sy.setdefault("full_scan_minutes", 10)  # sync continuo: giro completo di sicurezza
        sy.setdefault("active_seconds", 15)     # sync continuo: rimanda i file appena scritti
        sy.setdefault("restore_points", 10)     # punti di ripristino per progetto (0 = nessuno)
        sy.setdefault("profile", "")            # profilo predefinito dei nuovi progetti
        nt = d.setdefault("notify", {})
        nt.setdefault("enabled", True)
        for k in ("sync", "conflict", "owner", "error", "update"):
            nt.setdefault(k, True)
        nt.setdefault("quiet_minutes", 10)
        d.setdefault("ui", {})
        cat = d.setdefault("catalog", {})
        cat.setdefault("roots", [])
        cat.setdefault("auto_add", False)       # aggiunge da solo i nuovi progetti trovati
        cat.setdefault("auto_share", False)     # ...e li condivide con il PC abbinato
        cat.setdefault("auto_profile", "tutto")
        d.setdefault("mailbox", {"folder": "", "peer": ""})
        d.setdefault("accounts", {})            # account Claude su questo PC (dalla 4.0)
        cl = d.setdefault("claude", {})
        cl.setdefault("config_dir", "")
        cl.setdefault("claude_json", "")
        cl.setdefault("user_home", "")
        cl.setdefault("desktop_config", "")   # "" = posizione predefinita di Claude Desktop

    # ------------------------------------------------------------------ #
    @property
    def machine(self) -> str:
        return self.data["machine"]

    @property
    def secret(self) -> bytes:
        s = self.data.get("secret") or ""
        if not s:
            raise CBError("segreto condiviso assente: eseguire `cbridge init` o `cbridge pair`.")
        pad = "=" * (-len(s) % 4)
        return base64.urlsafe_b64decode(s + pad)

    def secret_for(self, peer: str) -> bytes:
        """Segreto da usare con un peer: il suo segreto dedicato o quello globale."""
        p = self.data["peers"].get(peer) or {}
        s = p.get("secret") or ""
        if not s:
            return self.secret
        return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

    @property
    def user_home(self) -> Path:
        h = self.data["claude"].get("user_home") or ""
        return Path(h).expanduser() if h else Path.home()

    @property
    def claude_dir(self) -> Path:
        c = self.data["claude"].get("config_dir") or os.environ.get("CLAUDE_CONFIG_DIR") or ""
        return Path(c).expanduser() if c else self.user_home / ".claude"

    @property
    def claude_json(self) -> Path:
        c = self.data["claude"].get("claude_json") or ""
        if c:
            return Path(c).expanduser()
        if os.environ.get("CLAUDE_CONFIG_DIR"):
            return self.claude_dir / ".claude.json"
        return self.user_home / ".claude.json"

    @property
    def projects_root(self) -> Path:
        r = self.data["server"].get("projects_root") or ""
        return Path(r).expanduser() if r else self.user_home / "ClaudeProjects"

    def state_dir(self) -> Path:
        return self.home / "state"

    def trash_dir(self, project: str) -> Path:
        return self.home / "trash" / safe_name(project)

    def versions_dir(self, project: str) -> Path:
        return self.home / "versions" / safe_name(project)

    def log_path(self) -> Path:
        return self.home / "logs" / "cbridge.log"

    # ------------------------------------------------------------------ #
    def project(self, name: str) -> Dict[str, Any]:
        p = self.data["projects"].get(name)
        if p is None:
            raise CBError(f"progetto '{name}' non configurato su {self.machine}.")
        comps = p.setdefault("components", {})
        for k, v in DEFAULT_COMPONENTS.items():
            comps.setdefault(k, list(v) if isinstance(v, list) else v)
        p.setdefault("exclude", [])
        p.setdefault("include", [])
        p.setdefault("type", "project")
        p.setdefault("auto_sync", True)
        return p

    def add_project(self, name: str, path: str, components: Optional[Dict[str, Any]] = None,
                    kind: str = "project") -> Dict[str, Any]:
        name = safe_name(name)
        entry: Dict[str, Any] = {"path": str(Path(path).expanduser().resolve()), "type": kind,
                                 "auto_sync": True,
                                 "components": dict(DEFAULT_COMPONENTS), "exclude": [],
                                 "include": []}
        if kind == "global":
            entry["path"] = str(self.claude_dir)
            entry["components"] = {"files": True, "history": False, "claude_json": False,
                                   "todos": False, "file_history": False, "skills": [],
                                   "extra": []}
            entry["include"] = list(GLOBAL_ITEMS_DEFAULT)
        if components:
            entry["components"].update(components)
        self.data["projects"][name] = entry
        return entry

    def peer(self, name: str) -> Dict[str, Any]:
        p = self.data["peers"].get(name)
        if p is None:
            known = ", ".join(sorted(self.data["peers"])) or "nessuno"
            raise CBError(f"peer '{name}' sconosciuto (noti: {known}). Usare `cbridge pair`.")
        return p
