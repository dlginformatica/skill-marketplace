"""Passaggio fra account Claude sullo stesso PC (dalla 4.0): `cbridge account ...`.

Claude Code tiene tutto cio' che e' personale in una cartella di configurazione:
`~/.claude` (Windows: %USERPROFILE%\\.claude) piu' il file `~/.claude.json`, oppure la
cartella indicata dalla variabile CLAUDE_CONFIG_DIR, che contiene allora anche
`.claude.json`. Con una cartella per account (per esempio un account personale Max/Ultra e
un account aziendale Enterprise) i due account convivono sullo stesso PC, ciascuno con il
proprio accesso, le proprie impostazioni e la propria storia. Riferimento:
code.claude.com/docs/en/settings (CLAUDE_CONFIG_DIR) e .../authentication.

  cbridge account list                     account registrati, accesso, progetti, sessioni
  cbridge account new <nome> [--dir D]     registra un account e crea il lanciatore
                                           claude-<nome>.cmd (CLAUDE_CONFIG_DIR impostata)
  cbridge account add <nome> --dir D       registra una cartella gia' esistente
  cbridge account policy                   impostazioni gestite dall'organizzazione su questo PC
  cbridge account migrate --da A --a B [--progetto P ...] [--anteprima] [--si]
                                           copia dall'account A all'account B: conversazioni,
                                           memoria, todo, cronologia dei file, skill, comandi,
                                           agenti, stili, CLAUDE.md utente, impostazioni,
                                           plugin e marketplace, server MCP e voci di progetto

MAI copiati (si rifa' l'accesso con `claude` nel nuovo account): credenziali
(.credentials.json), dati dell'account (oauthAccount, userID), chiavi e token; cache,
telemetria, registri di debug. I server MCP con chiavi passano con le chiavi solo se
`--con-segreti` (stesso PC, stesso utente): di norma le chiavi restano vuote.

Nulla viene sovrascritto nell'account di destinazione: un file diverso gia' presente
resta com'e' e la versione dell'account d'origine si salva accanto come copia di
conflitto; una conversazione che nella destinazione e' solo l'inizio di quella
d'origine viene estesa. Prima di modificare `settings.json` e `.claude.json` della
destinazione se ne salva una copia `<file>.cbridge-bak-<data>`.

Privacy: spostare conversazioni da un account personale a uno aziendale (o viceversa)
porta il loro contenuto sotto le regole dell'altro account (conservazione, accesso
dell'organizzazione). La migrazione chiede conferma esplicita (`--si` per gli script).
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .common import CBError, atomic_write_bytes, log, sha256_file
from .config import Config, safe_name
from .paths import encode_project_dir

DEFAULT_NAME = "predefinito"
COPY_DIRS = ["skills", "commands", "agents", "output-styles"]
COPY_FILES = ["CLAUDE.md", "keybindings.json"]
PLUGIN_FILES = ["plugins/known_marketplaces.json", "plugins/installed_plugins.json"]
PLUGIN_DIRS = ["plugins/marketplaces", "plugins/cache"]
NEVER = {".credentials.json", "statsig", "telemetry", "debug", "shell-snapshots",
         "session-env", "ide", "backups", "logs"}
CJ_NEVER = {"oauthAccount", "userID", "primaryApiKey", "customApiKeyResponses",
            "anonymousId", "cachedStatsigGates", "s1mAccessCache"}
SECRET_WORDS = ("token", "secret", "password", "apikey", "api_key", "credential",
                "authorization")


# ---------------------------------------------------------------------- #
# Registro degli account
# ---------------------------------------------------------------------- #
def accounts(cfg: Config) -> Dict[str, Dict[str, Any]]:
    acc = dict(cfg.data.get("accounts") or {})
    if DEFAULT_NAME not in acc:
        acc[DEFAULT_NAME] = {"config_dir": str(cfg.user_home / ".claude"),
                             "claude_json": str(cfg.user_home / ".claude.json")}
    return acc


def paths(cfg: Config, name: str) -> Tuple[Path, Path]:
    acc = accounts(cfg)
    if name not in acc:
        raise CBError(f"account '{name}' sconosciuto (registrati: {', '.join(sorted(acc))}); "
                      f"`cbridge account new {name}` o `cbridge account add {name} --dir ...`")
    a = acc[name]
    d = Path(a["config_dir"]).expanduser()
    cj = Path(a.get("claude_json") or (d / ".claude.json")).expanduser()
    return d, cj


def _load(p: Path) -> Any:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def info(cfg: Config, name: str) -> Dict[str, Any]:
    d, cj = paths(cfg, name)
    j = _load(cj) or {}
    proj = d / "projects"
    sessions = sum(1 for _ in proj.glob("*/*.jsonl")) if proj.is_dir() else 0
    login = "si" if (d / ".credentials.json").is_file() else \
        ("sconosciuto (portachiavi di macOS)" if sys.platform == "darwin" and
         isinstance(j, dict) and j.get("oauthAccount") else "no")
    org = ""
    if isinstance(j, dict) and isinstance(j.get("oauthAccount"), dict):
        org = str(j["oauthAccount"].get("organizationName") or "")
    return {"name": name, "config_dir": str(d), "claude_json": str(cj), "exists": d.is_dir(),
            "login": login, "organization": org,
            "projects": len(j.get("projects") or {}) if isinstance(j, dict) else 0,
            "history_folders": sum(1 for x in proj.iterdir() if x.is_dir())
            if proj.is_dir() else 0, "sessions": sessions,
            "skills": len([x for x in (d / "skills").iterdir() if x.is_dir()])
            if (d / "skills").is_dir() else 0}


def launcher(cfg: Config, name: str) -> Path:
    d, _ = paths(cfg, name)
    bindir = cfg.home / "bin"
    bindir.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        p = bindir / f"claude-{safe_name(name)}.cmd"
        text = (f'@echo off\r\nrem Claude Code con l\'account "{name}" (Claude Bridge)\r\n'
                f'set "CLAUDE_CONFIG_DIR={d}"\r\nclaude %*\r\n')
        p.write_bytes(text.encode("utf-8"))
    else:
        p = bindir / f"claude-{safe_name(name)}"
        p.write_text(f'#!/bin/sh\n# Claude Code con l\'account "{name}" (Claude Bridge)\n'
                     f'CLAUDE_CONFIG_DIR="{d}" exec claude "$@"\n', encoding="utf-8")
        p.chmod(0o755)
    return p


def register(cfg: Config, name: str, directory: Optional[str] = None,
             create: bool = True) -> Dict[str, Any]:
    name = safe_name(name)
    if name == DEFAULT_NAME:
        raise CBError(f"'{DEFAULT_NAME}' e' l'account predefinito (~/.claude): scegliere un "
                      "altro nome")
    d = Path(directory).expanduser() if directory else cfg.user_home / f".claude-{name}"
    if not create and not d.is_dir():
        raise CBError(f"cartella {d} inesistente")
    d.mkdir(parents=True, exist_ok=True)
    cfg.data.setdefault("accounts", {})[name] = {"config_dir": str(d),
                                                 "claude_json": str(d / ".claude.json")}
    cfg.save()
    lp = launcher(cfg, name)
    return {"name": name, "config_dir": str(d), "launcher": str(lp)}


# ---------------------------------------------------------------------- #
# Impostazioni gestite dall'organizzazione (file di sistema)
# ---------------------------------------------------------------------- #
def managed_dir() -> Path:
    if os.name == "nt":
        return Path(r"C:\Program Files\ClaudeCode")
    if sys.platform == "darwin":
        return Path("/Library/Application Support/ClaudeCode")
    return Path("/etc/claude-code")


POLICY_KEYS = ["forceLoginMethod", "forceLoginOrgUUID", "allowManagedMcpServersOnly",
               "allowedMcpServers", "deniedMcpServers", "strictKnownMarketplaces",
               "blockedMarketplaces", "disableClaudeAiConnectors", "availableModels"]


def policy(base: Optional[Path] = None) -> Dict[str, Any]:
    """Chiavi di policy rilevanti per la migrazione, dai file gestiti di questo PC.
    Le impostazioni gestite dal server (console di claude.ai) arrivano solo dopo
    l'accesso e non sono leggibili da qui: lo si dichiara nel risultato."""
    d = base or managed_dir()
    files = []
    if (d / "managed-settings.json").is_file():
        files.append(d / "managed-settings.json")
    dd = d / "managed-settings.d"
    if dd.is_dir():
        files += sorted(dd.glob("*.json"))
    merged: Dict[str, Any] = {}
    for f in files:
        j = _load(f)
        if isinstance(j, dict):
            for k in POLICY_KEYS:
                if k in j:
                    merged[k] = j[k]
    return {"dir": str(d), "files": [str(f) for f in files], "keys": merged,
            "managed_mcp": (d / "managed-mcp.json").is_file(),
            "note": "le impostazioni gestite dal server (console di claude.ai) si applicano "
                    "dopo l'accesso al nuovo account e qui non sono visibili"}


def policy_effects(pol: Dict[str, Any], mcp_names: List[str],
                   marketplaces: List[str]) -> List[str]:
    k = pol.get("keys", {})
    out = []
    if k.get("forceLoginOrgUUID") or k.get("forceLoginMethod"):
        out.append("questo PC impone l'accesso a un'organizzazione o a un metodo precisi "
                   "(forceLoginOrgUUID/forceLoginMethod): l'account di destinazione deve "
                   "rispettarli")
    denied = k.get("deniedMcpServers") or []
    names = {str(x.get("serverName")) for x in denied if isinstance(x, dict)}
    for n in mcp_names:
        if n in names:
            out.append(f"server MCP '{n}' vietato dalla policy (deniedMcpServers): verra' "
                       f"copiato ma non partira'")
    if k.get("allowManagedMcpServersOnly") or k.get("allowedMcpServers") is not None:
        allowed = {str(x.get("serverName")) for x in (k.get("allowedMcpServers") or [])
                   if isinstance(x, dict)}
        for n in mcp_names:
            if n not in allowed:
                out.append(f"server MCP '{n}' fuori dall'elenco ammesso (allowedMcpServers)")
    if k.get("strictKnownMarketplaces") is not None and marketplaces:
        out.append("la policy limita i marketplace di plugin (strictKnownMarketplaces): i "
                   "plugin di marketplace non ammessi non si attiveranno")
    return out


# ---------------------------------------------------------------------- #
# Migrazione
# ---------------------------------------------------------------------- #
def _cwd_of(hist: Path) -> str:
    from .catalog import _cwd_of as c
    return c(hist)


def _project_dirs(src: Path, projects: Optional[List[str]]) -> List[Path]:
    base = src / "projects"
    if not base.is_dir():
        return []
    dirs = [d for d in sorted(base.iterdir()) if d.is_dir()]
    if not projects:
        return dirs
    want = set()
    for p in projects:
        want.add(encode_project_dir(str(Path(p).expanduser())))
        want.add(encode_project_dir(p))
    return [d for d in dirs if d.name in want or d.name.lower() in {w.lower() for w in want}
            or _cwd_of(d) in projects]


def _secretish(k: str) -> bool:
    lk = k.lower()
    return any(w in lk for w in SECRET_WORDS)


def _strip_secrets(obj: Any) -> Tuple[Any, int]:
    from .envcheck import looks_secret
    n = 0
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if isinstance(v, str) and (_secretish(k) or looks_secret(v)):
                out[k] = ""
                n += 1
            else:
                out[k], m = _strip_secrets(v)
                n += m
        return out, n
    if isinstance(obj, list):
        res = []
        for v in obj:
            if isinstance(v, str) and looks_secret(v):
                res.append("")
                n += 1
            else:
                x, m = _strip_secrets(v)
                res.append(x)
                n += m
        return res, n
    return obj, 0


class Plan:
    def __init__(self, src: str, dst: str) -> None:
        self.src, self.dst = src, dst
        self.items: List[Dict[str, str]] = []
        self.ops: List[Tuple[str, Path, Path]] = []      # (azione, origine, destinazione)
        self.json_ops: List[Tuple[str, Any]] = []

    def add(self, action: str, what: str, why: str = "") -> None:
        self.items.append({"azione": action, "elemento": what, "motivo": why})

    def counts(self) -> Dict[str, int]:
        c: Dict[str, int] = {}
        for i in self.items:
            c[i["azione"]] = c.get(i["azione"], 0) + 1
        return c


def _plan_file(plan: Plan, s: Path, t: Path, label: str) -> None:
    if not t.exists():
        plan.add("COPIA", label)
        plan.ops.append(("copy", s, t))
        return
    if t.is_file() and sha256_file(s) == sha256_file(t):
        plan.add("UGUALE", label)
        return
    if s.suffix == ".jsonl" and t.is_file():
        a, b = s.read_bytes(), t.read_bytes()
        if a.startswith(b):
            plan.add("ESTENSIONE", label, "la conversazione d'origine continua quella presente")
            plan.ops.append(("copy", s, t))
            return
        if b.startswith(a):
            plan.add("UGUALE", label, "la destinazione contiene gia' tutta la conversazione")
            return
    ck = t.with_name(f"{t.stem}.conflict-{safe_name(plan.src)}-"
                     f"{time.strftime('%Y%m%d-%H%M%S')}{t.suffix}")
    plan.add("CONFLITTO", label, f"diverso nella destinazione: l'origine va in {ck.name}")
    plan.ops.append(("copy", s, ck))


def _plan_tree(plan: Plan, s: Path, t: Path, label: str) -> None:
    if not s.is_dir():
        return
    for f in sorted(s.rglob("*")):
        if f.is_file() and not f.is_symlink():
            rel = f.relative_to(s)
            if rel.parts and rel.parts[0] in NEVER:
                continue
            _plan_file(plan, f, t / rel, f"{label}/{rel.as_posix()}")


def plan_migration(cfg: Config, src_name: str, dst_name: str,
                   projects: Optional[List[str]] = None, secrets: bool = False,
                   global_items: bool = True) -> Plan:
    if src_name == dst_name:
        raise CBError("origine e destinazione sono lo stesso account")
    sd, sj = paths(cfg, src_name)
    dd, dj = paths(cfg, dst_name)
    if not sd.is_dir():
        raise CBError(f"cartella dell'account '{src_name}' inesistente: {sd}")
    plan = Plan(src_name, dst_name)
    # conversazioni, memoria, todo e cronologia dei file dei progetti scelti
    pdirs = _project_dirs(sd, projects)
    if projects and not pdirs:
        raise CBError("nessuna storia trovata per i progetti indicati nell'account d'origine")
    sids = set()
    for pdir in pdirs:
        _plan_tree(plan, pdir, dd / "projects" / pdir.name, f"projects/{pdir.name}")
        sids |= {p.stem for p in pdir.glob("*.jsonl")}
    td = sd / "todos"
    if td.is_dir():
        for f in sorted(td.iterdir()):
            if f.is_file() and any(f.name.startswith(s) for s in sids):
                _plan_file(plan, f, dd / "todos" / f.name, f"todos/{f.name}")
    for sid in sorted(sids):
        _plan_tree(plan, sd / "file-history" / sid, dd / "file-history" / sid,
                   f"file-history/{sid}")
    if global_items:
        for name in COPY_DIRS:
            _plan_tree(plan, sd / name, dd / name, name)
        for name in COPY_FILES + PLUGIN_FILES:
            if (sd / name).is_file():
                _plan_file(plan, sd / name, dd / name, name)
        for name in PLUGIN_DIRS:
            _plan_tree(plan, sd / name, dd / name, name)
        if (sd / "settings.json").is_file():
            plan.add("UNIONE", "settings.json", "chiavi mancanti aggiunte, elenchi uniti; i "
                                                "valori della destinazione restano")
            plan.json_ops.append(("settings", (sd / "settings.json", dd / "settings.json")))
    # ~/.claude.json: voci dei progetti e server MCP dell'utente
    sjd = _load(sj) or {}
    if isinstance(sjd, dict):
        projs = sjd.get("projects") or {}
        keep = {}
        for p, v in projs.items():
            if not projects or p in projects or encode_project_dir(p) in \
                    {d.name for d in pdirs}:
                keep[p] = v
        mcp = (sjd.get("mcpServers") or {}) if global_items else {}
        if keep or mcp:
            plan.add("UNIONE", ".claude.json", f"{len(keep)} voci di progetto e {len(mcp)} "
                                               f"server MCP dell'utente; mai dati dell'account")
            plan.json_ops.append(("claude_json", (keep, mcp, dj, secrets)))
        for k in sorted(CJ_NEVER & set(sjd)):
            plan.add("ESCLUSO", f".claude.json:{k}", "dato dell'account d'origine: non si copia")
    plan.add("ESCLUSO", ".credentials.json", "credenziali: accedere con `claude` nel nuovo "
                                             "account")
    return plan


def _union_settings(mine: Any, theirs: Any) -> Any:
    if isinstance(mine, dict) and isinstance(theirs, dict):
        out = dict(mine)
        for k, v in theirs.items():
            out[k] = _union_settings(mine[k], v) if k in mine else v
        return out
    if isinstance(mine, list) and isinstance(theirs, list):
        return mine + [x for x in theirs if x not in mine]
    return mine


def _backup(p: Path) -> None:
    if p.is_file():
        shutil.copy2(str(p), str(p.with_name(p.name + ".cbridge-bak-" +
                                             time.strftime("%Y%m%d-%H%M%S"))))


def apply_migration(cfg: Config, plan: Plan) -> Dict[str, Any]:
    done = {"files": 0, "json": 0, "secrets_blanked": 0, "errors": []}
    for _act, s, t in plan.ops:
        try:
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(s), str(t))
            done["files"] += 1
        except OSError as exc:
            done["errors"].append(f"{t}: {exc}")
    for kind, data in plan.json_ops:
        try:
            if kind == "settings":
                sp, dp = data
                mine = _load(dp) if dp.is_file() else {}
                theirs = _load(sp) or {}
                if not isinstance(mine, dict):
                    raise CBError(f"{dp} non e' JSON valido: non lo modifico")
                theirs, n = _strip_secrets(theirs)
                done["secrets_blanked"] += n
                _backup(dp)
                dp.parent.mkdir(parents=True, exist_ok=True)
                atomic_write_bytes(dp, (json.dumps(_union_settings(mine, theirs),
                                                   ensure_ascii=False, indent=2) + "\n")
                                   .encode("utf-8"))
                done["json"] += 1
            elif kind == "claude_json":
                keep, mcp, dj, secrets = data
                cur = _load(dj) if dj.is_file() else {}
                if not isinstance(cur, dict):
                    raise CBError(f"{dj} non e' JSON valido: non lo modifico")
                if not secrets:
                    keep, n1 = _strip_secrets(keep)
                    mcp, n2 = _strip_secrets(mcp)
                    done["secrets_blanked"] += n1 + n2
                cp = cur.setdefault("projects", {})
                for p, v in keep.items():
                    cp[p] = _union_settings(cp.get(p, {}), v) if p in cp else v
                cm = cur.setdefault("mcpServers", {})
                for n, v in mcp.items():
                    cm.setdefault(n, v)
                _backup(dj)
                dj.parent.mkdir(parents=True, exist_ok=True)
                atomic_write_bytes(dj, (json.dumps(cur, ensure_ascii=False, indent=2) + "\n")
                                   .encode("utf-8"))
                done["json"] += 1
        except (CBError, OSError) as exc:
            done["errors"].append(f"{kind}: {exc}")
    log(f"migrazione {plan.src} -> {plan.dst}: {done['files']} file, {done['json']} json, "
        f"{len(done['errors'])} errori")
    return done


def plan_lines(plan: Plan, verbose: bool = False) -> List[str]:
    c = plan.counts()
    out = [f"Migrazione dall'account '{plan.src}' all'account '{plan.dst}': " +
           ", ".join(f"{k} {v}" for k, v in sorted(c.items()))]
    for i in plan.items:
        if verbose or i["azione"] not in ("UGUALE", "COPIA"):
            out.append(f"  {i['azione']:<11} {i['elemento']}" +
                       (f"  — {i['motivo']}" if i["motivo"] else ""))
    return out
