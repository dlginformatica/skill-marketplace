"""Verifica e allineamento degli ambienti dei due PC (origine e destinazione).

Un progetto Claude funziona su un altro PC solo se anche l'ambiente intorno e' pronto:
versione di Claude Code, strumenti usati dai server MCP e dalle librerie (node, npx,
python, uv, git), plugin e marketplace di Claude Code, server MCP dell'utente, skill,
impostazioni, configurazione di Claude Desktop. Questo modulo:

  profile(cfg)        descrive l'ambiente di questo PC (senza segreti: dei server MCP e
                      delle impostazioni si riportano nomi e impronte, non i valori);
  compare(a, b)       confronta due profili e produce righe con esito e rimedio;
  client_config(cfg)  restituisce le sezioni di configurazione allineabili (con i valori:
                      viaggia solo fra PC abbinati, su canale cifrato e firmato);
  plan_apply / apply  porta su questo PC la configurazione del PC partner: unione che
                      aggiunge cio' che manca e non toglie nulla, con copia di sicurezza
                      di ogni file prima di scriverlo.

Fonti (Claude Code): ~/.claude/settings.json (enabledPlugins, extraKnownMarketplaces),
~/.claude/plugins/installed_plugins.json e known_marketplaces.json, ~/.claude.json
(mcpServers dell'utente), ~/.claude/skills, commands, agents; Claude Desktop:
claude_desktop_config.json nella cartella dell'app.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import __version__
from .common import CBError, atomic_write_bytes, log, stamp
from .config import Config

TOOLS = ["claude", "node", "npm", "npx", "python", "py", "uv", "uvx", "git", "tailscale"]
BRIDGE_KEYS = {
    "sync": ["interval_seconds", "max_file_mb", "compress", "keep_versions", "mass_delete_ratio",
             "auto_relocate", "hours", "bandwidth_kbps"],
    "notify": ["enabled", "sync", "conflict", "owner", "error", "update", "quiet_minutes"],
}
SECTIONS = ("plugins", "mcp", "desktop", "settings", "bridge")
SECTION_NAMES = {"plugins": "plugin e marketplace di Claude Code",
                 "mcp": "server MCP dell'utente (~/.claude.json)",
                 "desktop": "configurazione di Claude Desktop",
                 "settings": "altre impostazioni di Claude Code (settings.json)",
                 "bridge": "opzioni di Claude Bridge"}
# impostazioni di Claude Code gestite a parte o legate alla macchina
SETTINGS_SKIP = {"enabledPlugins", "extraKnownMarketplaces", "apiKeyHelper", "awsAuthRefresh",
                 "awsCredentialExport", "otelHeadersHelper"}
_VER_RE = re.compile(r"(\d+(?:\.\d+)+)")


# ---------------------------------------------------------------------- #
# Lettura
# ---------------------------------------------------------------------- #
def _load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _digest(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False)
                          .encode("utf-8")).hexdigest()[:12]


def settings_path(cfg: Config) -> Path:
    return cfg.claude_dir / "settings.json"


def plugins_dir(cfg: Config) -> Path:
    env = os.environ.get("CLAUDE_CODE_PLUGIN_CACHE_DIR")
    return Path(env).expanduser() if env else cfg.claude_dir / "plugins"


def desktop_config_path(cfg: Config) -> Path:
    c = cfg.data.get("claude", {}).get("desktop_config") or ""
    if c:
        return Path(c).expanduser()
    home = cfg.user_home
    if sys.platform == "win32":
        # con una cartella utente impostata a mano (claude.user_home) si resta dentro di essa
        base = (str(home / "AppData" / "Roaming") if cfg.data.get("claude", {}).get("user_home")
                else os.environ.get("APPDATA") or str(home / "AppData" / "Roaming"))
        return Path(base) / "Claude" / "claude_desktop_config.json"
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    return home / ".config" / "Claude" / "claude_desktop_config.json"


def _tool_version(name: str, runner: Callable[..., Any]) -> Optional[str]:
    exe = shutil.which(name)
    if not exe:
        return None
    if name in ("npx", "uvx", "py"):
        return "presente"
    try:
        cp = runner([exe, "--version"], capture_output=True, text=True, timeout=15,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        out = (cp.stdout or cp.stderr or "").strip().splitlines()
        m = _VER_RE.search(out[0]) if out else None
        return m.group(1) if m else (out[0][:40] if out else "presente")
    except (OSError, subprocess.SubprocessError, ValueError):
        return "presente"


def installed_plugins(cfg: Config) -> Dict[str, Dict[str, Any]]:
    """id -> {version, scope} da installed_plugins.json (formati noti, letti con prudenza)."""
    data = _load(plugins_dir(cfg) / "installed_plugins.json")
    out: Dict[str, Dict[str, Any]] = {}
    plugins = data.get("plugins") if isinstance(data, dict) else None
    if not isinstance(plugins, dict):
        return out
    for pid, v in plugins.items():
        recs = v if isinstance(v, list) else [v]
        rec = next((r for r in recs if isinstance(r, dict)), {})
        out[str(pid)] = {"version": str(rec.get("version", "")),
                         "scope": str(rec.get("scope", ""))}
    return out


def format_warnings(cfg: Config) -> List[str]:
    """File di Claude Code presenti ma con una struttura diversa da quella nota (dalla 4.0):
    senza questo controllo un cambio di formato farebbe apparire elenchi vuoti, e il
    confronto direbbe «manca» dove invece c'e'."""
    out: List[str] = []
    checks = [
        (plugins_dir(cfg) / "installed_plugins.json",
         lambda d: isinstance(d, dict) and isinstance(d.get("plugins"), dict)),
        (plugins_dir(cfg) / "known_marketplaces.json",
         lambda d: isinstance(d, dict) and all(isinstance(v, dict) and
                                               isinstance(v.get("source"), dict)
                                               for v in d.values())),
        (settings_path(cfg), lambda d: isinstance(d, dict)),
        (cfg.claude_json, lambda d: isinstance(d, dict) and
         isinstance(d.get("projects", {}), dict) and isinstance(d.get("mcpServers", {}), dict)),
        (desktop_config_path(cfg), lambda d: isinstance(d, dict) and
         isinstance(d.get("mcpServers", {}), dict)),
    ]
    for path, ok in checks:
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            out.append(f"{path.name}: non leggibile come JSON")
            continue
        if not ok(data):
            out.append(f"{path.name}: formato non riconosciuto (Claude Code aggiornato?)")
    return out


def known_marketplaces(cfg: Config) -> Dict[str, Any]:
    data = _load(plugins_dir(cfg) / "known_marketplaces.json")
    out: Dict[str, Any] = {}
    if isinstance(data, dict):
        for name, v in data.items():
            if isinstance(v, dict) and isinstance(v.get("source"), dict):
                out[str(name)] = v["source"]
    return out


def _names(d: Path, files: bool = True, suffix: str = "") -> List[str]:
    try:
        return sorted(p.name[: -len(suffix)] if suffix and p.name.endswith(suffix) else p.name
                      for p in d.iterdir()
                      if (p.is_file() if files else p.is_dir()) and not p.name.startswith("."))
    except OSError:
        return []


def _project_requirements(cfg: Config, name: str) -> Dict[str, Any]:
    """Che cosa serve a un progetto di questo PC sull'altro PC: comandi dei server MCP,
    versioni delle librerie, plugin abilitati nelle impostazioni del progetto."""
    try:
        p = cfg.project(name)
    except CBError:
        return {}
    if p.get("type") == "global":
        return {}
    root = Path(p["path"])
    tools: Dict[str, str] = {}
    mcp: List[str] = []
    servers: Dict[str, Any] = {}
    mj = _load(root / ".mcp.json")
    if isinstance(mj, dict) and isinstance(mj.get("mcpServers"), dict):
        servers.update(mj["mcpServers"])
    cj = _load(cfg.claude_json)
    if isinstance(cj, dict) and isinstance(cj.get("projects"), dict):
        for k, v in cj["projects"].items():
            if isinstance(v, dict) and _same_path(k, str(root)) and \
                    isinstance(v.get("mcpServers"), dict):
                servers.update(v["mcpServers"])
    for sname, sdef in sorted(servers.items()):
        mcp.append(sname)
        cmd = sdef.get("command") if isinstance(sdef, dict) else None
        if isinstance(cmd, str) and cmd:
            base = Path(cmd.replace("\\", "/")).name.lower()
            base = re.sub(r"\.(exe|cmd|bat)$", "", base)
            tools.setdefault(base, f"server MCP {sname}")
    env = _load(root / ".cbridge" / "deps" / "env.json")
    if isinstance(env, dict):
        if env.get("python"):
            tools.setdefault("python", f"librerie Python (versione {env.get('python')})")
        if env.get("node"):
            tools.setdefault("node", f"librerie Node (versione {env.get('node')})")
    plugins: List[str] = []
    for f in (root / ".claude" / "settings.json", root / ".claude" / "settings.local.json"):
        s = _load(f)
        if isinstance(s, dict) and isinstance(s.get("enabledPlugins"), dict):
            plugins += [k for k, v in s["enabledPlugins"].items() if v]
    return {"path": str(root), "tools": tools, "mcp": mcp, "plugins": sorted(set(plugins))}


def _same_path(a: str, b: str) -> bool:
    na = a.replace("\\", "/").rstrip("/")
    nb = b.replace("\\", "/").rstrip("/")
    if re.match(r"^[A-Za-z]:", na) or re.match(r"^[A-Za-z]:", nb):
        return na.lower() == nb.lower()
    return na == nb


def profile(cfg: Config, runner: Callable[..., Any] = subprocess.run) -> Dict[str, Any]:
    """Descrizione dell'ambiente di questo PC, senza valori riservati."""
    settings = _load(settings_path(cfg))
    settings = settings if isinstance(settings, dict) else {}
    cj = _load(cfg.claude_json)
    cj = cj if isinstance(cj, dict) else {}
    user_mcp = cj.get("mcpServers") if isinstance(cj.get("mcpServers"), dict) else {}
    desk = _load(desktop_config_path(cfg))
    desk = desk if isinstance(desk, dict) else None
    skills_dir = cfg.claude_dir / "skills"
    skills: Dict[str, str] = {}
    for n in _names(skills_dir, files=False):
        f = skills_dir / n / "SKILL.md"
        try:
            skills[n] = hashlib.sha256(f.read_bytes()).hexdigest()[:12]
        except OSError:
            skills[n] = ""
    ep = settings.get("enabledPlugins") if isinstance(settings.get("enabledPlugins"), dict) else {}
    ekm = settings.get("extraKnownMarketplaces") \
        if isinstance(settings.get("extraKnownMarketplaces"), dict) else {}
    bridge = {sec: {k: cfg.data.get(sec, {}).get(k) for k in keys}
              for sec, keys in BRIDGE_KEYS.items()}
    return {
        "format": "claude-bridge-env/1",
        "machine": cfg.machine, "time": time.time(), "bridge_version": __version__,
        "system": {"os": f"{platform.system()} {platform.release()}",
                   "python": platform.python_version(), "arch": platform.machine()},
        "home": str(cfg.user_home),
        "tools": {t: _tool_version(t, runner) for t in TOOLS},
        "claude": {"config_dir": str(cfg.claude_dir),
                   "config_dir_exists": cfg.claude_dir.is_dir(),
                   "claude_json_exists": cfg.claude_json.is_file()},
        "plugins": {"enabled": {k: bool(v) for k, v in ep.items()},
                    "installed": installed_plugins(cfg),
                    "marketplaces": sorted(set(known_marketplaces(cfg)) | set(ekm))},
        "mcp_user": {k: _digest(v) for k, v in user_mcp.items()},
        "desktop": None if desk is None else {
            "path": str(desktop_config_path(cfg)),
            "mcp": {k: _digest(v) for k, v in (desk.get("mcpServers") or {}).items()}
            if isinstance(desk.get("mcpServers"), dict) else {},
            "keys": sorted(k for k in desk if k != "mcpServers")},
        "skills": skills,
        "commands": _names(cfg.claude_dir / "commands", suffix=".md"),
        "agents": _names(cfg.claude_dir / "agents", suffix=".md"),
        "settings": {k: _digest(v) for k, v in settings.items() if k not in SETTINGS_SKIP},
        "bridge": bridge,
        "projects": {n: _project_requirements(cfg, n) for n in sorted(cfg.data["projects"])},
        "format_warnings": format_warnings(cfg),
    }


# ---------------------------------------------------------------------- #
# Confronto
# ---------------------------------------------------------------------- #
OK, DIFF, MISS_HERE, MISS_THERE, INFO, WARN = ("uguale", "diverso", "manca qui", "manca la'",
                                               "info", "attenzione")


def _vt(v: Optional[str]) -> Tuple[int, ...]:
    m = _VER_RE.search(v or "")
    return tuple(int(x) for x in m.group(1).split(".")) if m else ()


def compare(here: Dict[str, Any], there: Dict[str, Any],
            projects: Optional[List[str]] = None) -> List[Dict[str, str]]:
    """Righe {area, voce, qui, la, esito, rimedio}. 'qui' = questo PC, 'la' = partner."""
    rows: List[Dict[str, str]] = []
    peer = there.get("machine", "partner")

    def add(area: str, voce: str, a: Any, b: Any, esito: str, rimedio: str = "") -> None:
        rows.append({"area": area, "voce": voce, "qui": "" if a is None else str(a),
                     "la": "" if b is None else str(b), "esito": esito, "rimedio": rimedio})

    # programma
    va, vb = here.get("bridge_version", ""), there.get("bridge_version", "")
    add("Claude Bridge", "versione", va, vb, OK if va == vb else DIFF,
        "" if va == vb else "aggiornare entrambi alla stessa versione (Opzioni > Aggiorna)")
    add("sistema", "sistema operativo", here.get("system", {}).get("os"),
        there.get("system", {}).get("os"), INFO)
    for side, prof in (("qui", here), ("la'", there)):
        for w in prof.get("format_warnings") or []:
            add("formati", w.split(":", 1)[0], w if side == "qui" else "",
                w if side != "qui" else "", WARN,
                "il confronto di questa voce non e' affidabile: aggiornare Claude Bridge o "
                "segnalare il nuovo formato")
    # strumenti
    th, tt = here.get("tools", {}), there.get("tools", {})
    for t in TOOLS:
        a, b = th.get(t), tt.get(t)
        if a is None and b is None:
            continue
        if a is None:
            add("strumenti", t, None, b, MISS_HERE, f"installare {t} su questo PC")
        elif b is None:
            add("strumenti", t, a, None, MISS_THERE, f"installare {t} su {peer}")
        elif _vt(a) and _vt(b) and _vt(a) != _vt(b):
            esito = DIFF
            rim = ""
            if t == "claude":
                rim = "aggiornare Claude Code sul PC con la versione piu' vecchia (`claude update`)"
            elif _vt(a)[:1] != _vt(b)[:1]:
                rim = "versioni principali diverse: possibili incompatibilita'"
            add("strumenti", t, a, b, esito, rim)
        else:
            add("strumenti", t, a, b, OK)
    # plugin
    ph, pt = here.get("plugins", {}), there.get("plugins", {})
    eh, et = ph.get("enabled", {}), pt.get("enabled", {})
    ih, it = ph.get("installed", {}), pt.get("installed", {})
    for pid in sorted(set(eh) | set(et) | set(ih) | set(it)):
        a = "attivo" if eh.get(pid) else ("installato" if pid in ih else
                                          ("disattivato" if pid in eh else None))
        b = "attivo" if et.get(pid) else ("installato" if pid in it else
                                          ("disattivato" if pid in et else None))
        if a and ih.get(pid, {}).get("version"):
            a += f" {ih[pid]['version']}"
        if b and it.get(pid, {}).get("version"):
            b += f" {it[pid]['version']}"
        if a == b:
            add("plugin", pid, a, b, OK)
        elif a is None:
            add("plugin", pid, None, b, MISS_HERE,
                "`cbridge env apply --only plugins` (lo dichiara qui; Claude Code lo scarica "
                f"al prossimo avvio) oppure `claude plugin install {pid}`")
        elif b is None:
            add("plugin", pid, a, None, MISS_THERE, f"su {peer}: `cbridge env apply --only plugins`")
        else:
            add("plugin", pid, a, b, DIFF, "versione o stato diversi: `claude plugin update` o "
                "`claude plugin enable` sul PC indietro")
    mh, mt = set(ph.get("marketplaces", [])), set(pt.get("marketplaces", []))
    for m in sorted(mh | mt):
        if m in mh and m in mt:
            add("marketplace", m, "presente", "presente", OK)
        elif m in mt:
            add("marketplace", m, None, "presente", MISS_HERE, "`cbridge env apply --only plugins`")
        else:
            add("marketplace", m, "presente", None, MISS_THERE,
                f"su {peer}: `cbridge env apply --only plugins`")
    # MCP dell'utente e di Claude Desktop
    for area, ka, kb in (("MCP utente", here.get("mcp_user", {}), there.get("mcp_user", {})),
                         ("MCP Claude Desktop", (here.get("desktop") or {}).get("mcp", {}),
                          (there.get("desktop") or {}).get("mcp", {}))):
        only = "mcp" if area == "MCP utente" else "desktop"
        for n in sorted(set(ka) | set(kb)):
            if n in ka and n in kb:
                add(area, n, "presente", "presente", OK if ka[n] == kb[n] else DIFF,
                    "" if ka[n] == kb[n] else "definizioni diverse (comando, argomenti o "
                    f"variabili): `cbridge env apply --only {only} --prefer partner` per "
                    "prendere quella del partner")
            elif n in kb:
                add(area, n, None, "presente", MISS_HERE, f"`cbridge env apply --only {only}`")
            else:
                add(area, n, "presente", None, MISS_THERE, f"su {peer}: `cbridge env apply "
                    f"--only {only}`")
    if (here.get("desktop") is None) != (there.get("desktop") is None):
        add("Claude Desktop", "configurazione", "presente" if here.get("desktop") else None,
            "presente" if there.get("desktop") else None,
            MISS_HERE if here.get("desktop") is None else MISS_THERE,
            "Claude Desktop non installato o mai avviato su uno dei due PC")
    # skill, comandi, agenti
    sh, st = here.get("skills", {}), there.get("skills", {})
    for n in sorted(set(sh) | set(st)):
        if n in sh and n in st:
            add("skill", n, "presente", "presente", OK if sh[n] == st[n] else DIFF,
                "" if sh[n] == st[n] else "SKILL.md diverso: sincronizzare con un progetto "
                "che includa la skill (`project add ... --skills`) o con l'ambiente globale")
        elif n in st:
            add("skill", n, None, "presente", MISS_HERE, "includerla in un progetto (`--skills "
                f"{n}`) e sincronizzare, oppure ricevere l'ambiente globale")
        else:
            add("skill", n, "presente", None, MISS_THERE, "includerla in un progetto e "
                "sincronizzare")
    for area, key in (("comandi", "commands"), ("agenti", "agents")):
        a, b = set(here.get(key, [])), set(there.get(key, []))
        for n in sorted(a ^ b):
            add(area, n, "presente" if n in a else None, "presente" if n in b else None,
                MISS_HERE if n in b else MISS_THERE, "sincronizzare l'ambiente globale "
                "(`project add-global`)")
    # impostazioni
    sa, sb = here.get("settings", {}), there.get("settings", {})
    for k in sorted(set(sa) | set(sb)):
        if k in sa and k in sb:
            if sa[k] != sb[k]:
                add("impostazioni", k, "valore A", "valore B", DIFF,
                    "`cbridge env apply --only settings --prefer partner` per prendere il valore "
                    "del partner")
        elif k in sb:
            add("impostazioni", k, None, "presente", MISS_HERE, "`cbridge env apply --only "
                "settings`")
        else:
            add("impostazioni", k, "presente", None, MISS_THERE, f"su {peer}: `cbridge env apply "
                "--only settings`")
    # opzioni di Claude Bridge
    for sec, keys in BRIDGE_KEYS.items():
        for k in keys:
            a = here.get("bridge", {}).get(sec, {}).get(k)
            b = there.get("bridge", {}).get(sec, {}).get(k)
            if a != b:
                add("opzioni Claude Bridge", f"{sec}.{k}", a, b, DIFF,
                    "`cbridge env apply --only bridge` per copiare le opzioni del partner")
    # requisiti dei progetti (origine -> destinazione)
    for side, src, dst, where in (("qui", here, there, peer), ("la'", there, here, "questo PC")):
        for name, req in sorted((src.get("projects") or {}).items()):
            if projects and name not in projects:
                continue
            if not req:
                continue
            dtools = dst.get("tools", {})
            for tool, why in sorted((req.get("tools") or {}).items()):
                alias = {"python3": "python", "python.exe": "python"}.get(tool, tool)
                if alias == "python" and (dtools.get("python") or dtools.get("py")):
                    continue
                if alias in TOOLS and not dtools.get(alias):
                    add(f"progetto {name}", f"richiede {tool}",
                        "presente" if side == "qui" else None,
                        None if side == "qui" else "presente", WARN,
                        f"{why}: installare {tool} su {where}")
            dplug = dst.get("plugins", {})
            for pid in req.get("plugins") or []:
                if pid not in (dplug.get("installed") or {}) and \
                        not (dplug.get("enabled") or {}).get(pid):
                    add(f"progetto {name}", f"plugin {pid}", "richiesto" if side == "qui" else None,
                        None if side == "qui" else "richiesto", WARN,
                        f"plugin abilitato nelle impostazioni del progetto: installarlo su {where} "
                        f"(`claude plugin install {pid}`)")
    return rows


def summary(rows: List[Dict[str, str]]) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for r in rows:
        out[r["esito"]] = out.get(r["esito"], 0) + 1
    return out


def lines(rows: List[Dict[str, str]], here_name: str, there_name: str,
          show_equal: bool = False) -> List[str]:
    out = [f"Confronto degli ambienti: {here_name} (qui) e {there_name} (partner)"]
    area = None
    for r in rows:
        if r["esito"] == OK and not show_equal:
            continue
        if r["area"] != area:
            area = r["area"]
            out.append(f"\n{area}")
        out.append(f"  [{r['esito']}] {r['voce']}: qui {r['qui'] or '-'}, partner {r['la'] or '-'}")
        if r["rimedio"]:
            out.append(f"        rimedio: {r['rimedio']}")
    s = summary(rows)
    out.append("\nEsito: " + ", ".join(f"{k} {v}" for k, v in sorted(s.items())))
    return out


# ---------------------------------------------------------------------- #
# Configurazione allineabile
# ---------------------------------------------------------------------- #
SECRET = "@@CB.SECRET@@"
_SECRET_KEY = re.compile(r"(key|token|secret|passw|auth|cred|cookie|bearer)", re.IGNORECASE)


_SECRET_PREFIXES = ("sk-", "sk_", "pk_live", "rk_live", "ghp_", "gho_", "ghu_", "ghs_", "ghr_",
                    "github_pat_", "glpat-", "xoxb-", "xoxp-", "xoxa-", "xapp-", "AKIA", "ASIA",
                    "AIza", "ya29.", "hf_", "npm_", "pypi-", "shpat_", "SG.", "Bearer ",
                    "bearer ")
_URL_CRED = re.compile(r"(://[^/@\s]+:[^/@\s]+@)|([?&](api[_-]?key|key|token|access_token|"
                       r"secret|password|pwd|sig|signature)=)", re.IGNORECASE)


def _entropy(s: str) -> float:
    import math
    if not s:
        return 0.0
    freq: Dict[str, int] = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1
    return -sum(c / len(s) * math.log2(c / len(s)) for c in freq.values())


def looks_secret(value: Any) -> bool:
    """Riconosce dal valore (non dal nome) le stringhe che sembrano chiavi o token: prefissi
    noti dei principali servizi, JWT, URL con credenziali, stringhe lunghe ad alta entropia
    senza spazi che non sono percorsi."""
    if not isinstance(value, str):
        return False
    v = value.strip()
    if not v or SECRET in v:
        return False
    if v.startswith(_SECRET_PREFIXES):
        return True
    if _URL_CRED.search(v):
        return True
    if v.count(".") == 2 and v.startswith("eyJ") and len(v) > 40:
        return True                                     # JWT
    if len(v) < 24 or " " in v or "/" in v or "\\" in v or v.startswith("-"):
        return False
    if re.fullmatch(r"[0-9a-fA-F-]{36}", v):           # UUID: identificativo, non segreto
        return False
    has_alpha = any(c.isalpha() for c in v)
    has_digit = any(c.isdigit() for c in v)
    return has_alpha and has_digit and _entropy(v) >= 3.6


def _redact_server(sdef: Any) -> Any:
    """Toglie i valori delle variabili d'ambiente e delle intestazioni di un server MCP
    (dove stanno chiavi e token); restano i nomi, con il segnaposto SECRET. Negli argomenti
    nasconde il valore dopo un'opzione dal nome sospetto (`--api-key X`, `--token=X`) e,
    dalla 4.0, ogni argomento che dal valore sembra una chiave (vedi `looks_secret`)."""
    if not isinstance(sdef, dict):
        return sdef
    out = dict(sdef)
    for k in ("env", "headers"):
        if isinstance(out.get(k), dict):
            out[k] = {n: SECRET for n in out[k]}
    if isinstance(out.get("url"), str) and _URL_CRED.search(out["url"]):
        out["url"] = SECRET
    if isinstance(out.get("args"), list):
        args, hide = [], False
        for a in out["args"]:
            if hide:
                args.append(SECRET)
                hide = False
                continue
            if isinstance(a, str) and a.startswith("--") and _SECRET_KEY.search(a):
                if "=" in a:
                    args.append(a.split("=", 1)[0] + "=" + SECRET)
                    continue
                hide = True
            elif isinstance(a, str) and a.startswith("--") and "=" in a and \
                    looks_secret(a.split("=", 1)[1]):
                args.append(a.split("=", 1)[0] + "=" + SECRET)
                continue
            elif looks_secret(a):
                args.append(SECRET)
                continue
            args.append(a)
        out["args"] = args
    return out


def secret_preview(cfg: Config) -> List[Dict[str, str]]:
    """Per ogni server MCP: che cosa verrebbe trasmesso e che cosa resta nascosto. Serve
    all'anteprima e alla simulazione, per decidere prima di condividere."""
    rows: List[Dict[str, str]] = []
    cj = _load(cfg.claude_json)
    desk = _load(desktop_config_path(cfg))
    sources = [("Claude Code", (cj or {}).get("mcpServers") if isinstance(cj, dict) else None),
               ("Claude Desktop", (desk or {}).get("mcpServers") if isinstance(desk, dict)
                else None)]
    never = set(cfg.data.get("server", {}).get("never_share_mcp", []) or [])
    for where, servers in sources:
        if not isinstance(servers, dict):
            continue
        for name, sdef in sorted(servers.items()):
            if name in never:
                rows.append({"dove": where, "server": name, "esito": "mai condiviso",
                             "dettaglio": "escluso da server.never_share_mcp"})
                continue
            red = _redact_server(sdef)
            hidden = json.dumps(red).count(SECRET)
            args = (red.get("args") or []) if isinstance(red, dict) else []
            shown = [a for a in args if isinstance(a, str) and SECRET not in a]
            rows.append({"dove": where, "server": name,
                         "esito": f"{hidden} valori nascosti" if hidden else "nessun segreto "
                                  "riconosciuto",
                         "dettaglio": "argomenti trasmessi: " + (" ".join(shown)[:200] or "-")})
    return rows


def _redact_settings(st: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(st)
    if isinstance(out.get("env"), dict):
        out["env"] = {k: (SECRET if _SECRET_KEY.search(k) or looks_secret(v) else v)
                      for k, v in out["env"].items()}
    return out


def has_secret_placeholder(obj: Any) -> bool:
    return SECRET in json.dumps(obj, ensure_ascii=False)


def client_config(cfg: Config, secrets: Optional[bool] = None) -> Dict[str, Any]:
    """Le sezioni che `apply` puo' portare su un altro PC. Senza `secrets` (opzione
    server.share_secrets, spenta in modo predefinito) i valori di variabili d'ambiente,
    intestazioni e argomenti che sembrano chiavi sono sostituiti da SECRET."""
    if secrets is None:
        secrets = bool(cfg.data.get("server", {}).get("share_secrets", False))
    settings = _load(settings_path(cfg))
    settings = settings if isinstance(settings, dict) else {}
    cj = _load(cfg.claude_json)
    cj = cj if isinstance(cj, dict) else {}
    desk = _load(desktop_config_path(cfg))
    ekm = dict(settings.get("extraKnownMarketplaces") or {}) \
        if isinstance(settings.get("extraKnownMarketplaces"), dict) else {}
    for name, src in known_marketplaces(cfg).items():
        # marketplace da cartella locale: il percorso non vale sull'altro PC
        if name not in ekm and src.get("source") not in ("directory", "file"):
            ekm[name] = {"source": src}
    mcp = dict(cj.get("mcpServers") or {}) if isinstance(cj.get("mcpServers"), dict) else {}
    dmcp = (dict(desk.get("mcpServers") or {})
            if isinstance(desk, dict) and isinstance(desk.get("mcpServers"), dict) else None)
    sett = {k: v for k, v in settings.items() if k not in SETTINGS_SKIP}
    never = set(cfg.data.get("server", {}).get("never_share_mcp", []) or [])
    mcp = {k: v for k, v in mcp.items() if k not in never}
    if dmcp is not None:
        dmcp = {k: v for k, v in dmcp.items() if k not in never}
    if not secrets:
        mcp = {k: _redact_server(v) for k, v in mcp.items()}
        if dmcp is not None:
            dmcp = {k: _redact_server(v) for k, v in dmcp.items()}
        sett = _redact_settings(sett)
    return {
        "format": "claude-bridge-clientconfig/1", "machine": cfg.machine,
        "secrets": bool(secrets),
        "home": str(cfg.user_home),
        "plugins": {"enabledPlugins": dict(settings.get("enabledPlugins") or {})
                    if isinstance(settings.get("enabledPlugins"), dict) else {},
                    "extraKnownMarketplaces": ekm},
        "mcp": mcp,
        "desktop": dmcp,
        "settings": sett,
        "bridge": {sec: {k: cfg.data.get(sec, {}).get(k) for k in keys}
                   for sec, keys in BRIDGE_KEYS.items()},
    }


def _rehome(obj: Any, old: str, new: str) -> Any:
    """Sostituisce la cartella utente del partner con quella di questo PC (tre forme)."""
    if not old or not new or old == new:
        return obj
    from .paths import variants
    va, vb = variants(old), variants(new)
    pairs = sorted(((va[k], vb[k]) for k in ("J", "N", "F")), key=lambda t: -len(t[0]))
    text = json.dumps(obj, ensure_ascii=False)
    for a, b in pairs:
        if a and a != b:
            a_js = json.dumps(a, ensure_ascii=False)[1:-1]
            b_js = json.dumps(b, ensure_ascii=False)[1:-1]
            text = re.sub(re.escape(a_js) + r"(?=$|[\\/\"])", lambda _m: b_js, text,
                          flags=re.IGNORECASE if re.match(r"^[A-Za-z]:", a) else 0)
    return json.loads(text)


def _fill(remote: Any, local: Any) -> Any:
    """Rimette al posto del segnaposto SECRET il valore che questo PC gia' ha (stessa
    posizione); dove questo PC non l'ha, lascia una stringa vuota da completare."""
    if remote == SECRET:
        return local if isinstance(local, str) and local != SECRET else ""
    if isinstance(remote, str) and remote.endswith("=" + SECRET):
        pre = remote[: -len(SECRET)]
        if isinstance(local, str) and local.startswith(pre) and SECRET not in local:
            return local
        return pre
    if isinstance(remote, dict):
        loc = local if isinstance(local, dict) else {}
        return {k: _fill(v, loc.get(k)) for k, v in remote.items()}
    if isinstance(remote, list):
        loc = local if isinstance(local, list) else []
        return [_fill(v, loc[i] if i < len(loc) else None) for i, v in enumerate(remote)]
    return copy.deepcopy(remote)


def _same(local: Any, remote: Any) -> bool:
    """Uguali, a meno dei valori nascosti (SECRET) nella copia del partner."""
    return local == remote or _fill(remote, local) == local


def _union(mine: Dict[str, Any], theirs: Dict[str, Any], prefer_partner: bool
           ) -> Tuple[Dict[str, Any], List[str], List[str]]:
    """Unione per chiave: (risultato, chiavi aggiunte, chiavi sostituite)."""
    out = dict(mine)
    added, replaced = [], []
    for k, v in theirs.items():
        if k not in out:
            out[k] = _fill(v, None)
            added.append(k)
        elif not _same(out[k], v) and prefer_partner:
            out[k] = _fill(v, out[k])
            replaced.append(k)
    return out, added, replaced


def _to_complete(theirs: Dict[str, Any], merged: Dict[str, Any], keys: List[str]) -> List[str]:
    """Voci aggiunte o sostituite in cui un valore nascosto e' rimasto vuoto."""
    return [k for k in keys if has_secret_placeholder(theirs.get(k))
            and _blank_secrets(theirs[k], merged.get(k))]


def _blank_secrets(remote: Any, value: Any) -> bool:
    if remote == SECRET:
        return value == ""
    if isinstance(remote, str) and remote.endswith("=" + SECRET):
        return value == remote[: -len(SECRET)]
    if isinstance(remote, dict) and isinstance(value, dict):
        return any(_blank_secrets(v, value.get(k)) for k, v in remote.items())
    if isinstance(remote, list) and isinstance(value, list):
        return any(_blank_secrets(v, value[i]) for i, v in enumerate(remote) if i < len(value))
    return False


def plan_apply(cfg: Config, remote: Dict[str, Any], only: Optional[List[str]] = None,
               prefer_partner: bool = False) -> List[Dict[str, Any]]:
    """Che cosa cambierebbe su questo PC: [{section, file, added[], replaced[], kept[]}]."""
    secs = [s for s in SECTIONS if not only or s in only]
    local = client_config(cfg, secrets=True)
    rhome = str(remote.get("home", ""))
    lhome = str(cfg.user_home)
    plan: List[Dict[str, Any]] = []
    for sec in secs:
        if sec == "plugins":
            for key in ("enabledPlugins", "extraKnownMarketplaces"):
                r = _rehome(remote.get("plugins", {}).get(key, {}), rhome, lhome)
                _, a, rep = _union(local["plugins"].get(key, {}), r, prefer_partner)
                kept = [k for k in r if k in local["plugins"].get(key, {})
                        and not _same(local["plugins"][key][k], r[k]) and k not in rep]
                plan.append({"section": sec, "key": key, "file": str(settings_path(cfg)),
                             "added": a, "replaced": rep, "kept": kept})
        elif sec in ("mcp", "desktop", "settings"):
            r = remote.get(sec)
            if r is None:
                if sec == "desktop":
                    plan.append({"section": sec, "key": "mcpServers", "file": "",
                                 "added": [], "replaced": [], "kept": [],
                                 "note": "Claude Desktop non configurato sul partner"})
                continue
            r = _rehome(r, rhome, lhome)
            mine = local.get(sec) or {}
            merged, a, rep = _union(mine, r, prefer_partner)
            kept = [k for k in r if k in mine and not _same(mine[k], r[k]) and k not in rep]
            f = {"mcp": cfg.claude_json, "desktop": desktop_config_path(cfg),
                 "settings": settings_path(cfg)}[sec]
            plan.append({"section": sec, "key": "mcpServers" if sec != "settings" else "*",
                         "file": str(f), "added": a, "replaced": rep, "kept": kept,
                         "complete": _to_complete(r, merged, a + rep)})
        elif sec == "bridge":
            changes = []
            for s2, keys in BRIDGE_KEYS.items():
                for k in keys:
                    rv = remote.get("bridge", {}).get(s2, {}).get(k)
                    if rv is not None and cfg.data.get(s2, {}).get(k) != rv:
                        changes.append(f"{s2}.{k}")
            plan.append({"section": sec, "key": "*", "file": str(cfg.path), "added": [],
                         "replaced": changes, "kept": []})
    return plan


def _backup(cfg: Config, path: Path) -> Optional[Path]:
    if not path.is_file():
        return None
    d = cfg.home / "backups"
    d.mkdir(parents=True, exist_ok=True)
    base = path.name.lstrip(".")
    if path.parent.name == "Claude":
        base = "desktop-" + base          # claude_desktop_config.json di Claude Desktop
    dst = d / f"{base}.{stamp()}.bak"
    shutil.copy2(str(path), str(dst))
    for o in sorted(d.glob(f"{base}.*.bak"))[:-10]:   # ultime 10 per file
        o.unlink()
    return dst


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_bytes(path, (json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
                       .encode("utf-8"))


def apply(cfg: Config, remote: Dict[str, Any], only: Optional[List[str]] = None,
          prefer_partner: bool = False, install: bool = False,
          runner: Callable[..., Any] = subprocess.run) -> List[str]:
    """Porta su questo PC la configurazione del partner. Non toglie mai nulla.
    Restituisce le righe dell'esito."""
    secs = [s for s in SECTIONS if not only or s in only]
    rhome, lhome = str(remote.get("home", "")), str(cfg.user_home)
    out: List[str] = []
    if "plugins" in secs or "settings" in secs:
        sp = settings_path(cfg)
        cur = _load(sp)
        if cur is not None and not isinstance(cur, dict):
            raise CBError(f"{sp} non e' un oggetto JSON: non lo modifico")
        cur = cur or {}
        new = dict(cur)
        if "plugins" in secs:
            for key in ("enabledPlugins", "extraKnownMarketplaces"):
                r = _rehome(remote.get("plugins", {}).get(key, {}), rhome, lhome)
                merged, a, rep = _union(cur.get(key) or {}, r, prefer_partner)
                if a or rep:
                    new[key] = merged
                    out.append(f"{key}: aggiunti {len(a)}, sostituiti {len(rep)}")
        if "settings" in secs and isinstance(remote.get("settings"), dict):
            r = _rehome(remote["settings"], rhome, lhome)
            mine = {k: v for k, v in new.items() if k not in SETTINGS_SKIP}
            merged, a, rep = _union(mine, r, prefer_partner)
            for k in a + rep:
                new[k] = merged[k]
            if a or rep:
                out.append(f"impostazioni di Claude Code: aggiunte {len(a)}, sostituite "
                           f"{len(rep)} ({', '.join((a + rep)[:10])})")
        if new != cur:
            b = _backup(cfg, sp)
            _write_json(sp, new)
            out.append(f"scritto {sp}" + (f" (copia di sicurezza {b})" if b else ""))
    if "mcp" in secs and isinstance(remote.get("mcp"), dict):
        cj = _load(cfg.claude_json)
        if cj is not None and not isinstance(cj, dict):
            raise CBError(f"{cfg.claude_json} non e' un oggetto JSON: non lo modifico")
        cj = cj or {}
        r = _rehome(remote["mcp"], rhome, lhome)
        merged, a, rep = _union(cj.get("mcpServers") or {}, r, prefer_partner)
        if a or rep:
            b = _backup(cfg, cfg.claude_json)
            # rilettura subito prima di scrivere: Claude Code aggiorna spesso questo file
            cj2 = _load(cfg.claude_json)
            cj2 = cj2 if isinstance(cj2, dict) else cj
            cj2["mcpServers"] = merged
            _write_json(cfg.claude_json, cj2)
            out.append(f"server MCP dell'utente: aggiunti {len(a)}, sostituiti {len(rep)} in "
                       f"{cfg.claude_json}" + (f" (copia {b})" if b else ""))
            todo = _to_complete(r, merged, a + rep)
            if todo:
                out.append("da completare a mano (chiavi o token non trasmessi): "
                           + ", ".join(todo))
    if "desktop" in secs and isinstance(remote.get("desktop"), dict):
        dp = desktop_config_path(cfg)
        dc = _load(dp)
        if dc is not None and not isinstance(dc, dict):
            raise CBError(f"{dp} non e' un oggetto JSON: non lo modifico")
        dc = dc or {}
        r = _rehome(remote["desktop"], rhome, lhome)
        merged, a, rep = _union(dc.get("mcpServers") or {}, r, prefer_partner)
        if a or rep:
            b = _backup(cfg, dp)
            dc["mcpServers"] = merged
            _write_json(dp, dc)
            out.append(f"Claude Desktop: server MCP aggiunti {len(a)}, sostituiti {len(rep)} "
                       f"in {dp}" + (f" (copia {b})" if b else "")
                       + "; riavviare Claude Desktop")
            todo = _to_complete(r, merged, a + rep)
            if todo:
                out.append("Claude Desktop, da completare a mano (chiavi o token non "
                           "trasmessi): " + ", ".join(todo))
    if "bridge" in secs and isinstance(remote.get("bridge"), dict):
        changed = []
        for s2, keys in BRIDGE_KEYS.items():
            for k in keys:
                rv = remote["bridge"].get(s2, {}).get(k)
                if rv is not None and cfg.data.get(s2, {}).get(k) != rv:
                    cfg.data.setdefault(s2, {})[k] = rv
                    changed.append(f"{s2}.{k}")
        if changed:
            cfg.save()
            out.append("opzioni di Claude Bridge copiate: " + ", ".join(changed))
    if install and "plugins" in secs:
        exe = shutil.which("claude")
        if not exe:
            out.append("installazione dei plugin saltata: comando `claude` non trovato; "
                       "Claude Code li scarica comunque al prossimo avvio")
        else:
            have = installed_plugins(cfg)
            for pid, on in sorted((remote.get("plugins", {}).get("enabledPlugins") or {}).items()):
                if not on or pid in have or "@" not in pid or \
                        pid.split("@", 1)[1] in ("inline", "skills-dir", "synced"):
                    continue
                try:
                    cp = runner([exe, "plugin", "install", pid, "--scope", "user"],
                                capture_output=True, text=True, timeout=300,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                    ok = cp.returncode == 0
                    msg = (cp.stdout or cp.stderr or "").strip().splitlines()
                    out.append(f"plugin {pid}: " + ("installato" if ok else "non installato")
                               + (f" ({msg[-1][:120]})" if msg else ""))
                except (OSError, subprocess.SubprocessError) as exc:
                    out.append(f"plugin {pid}: non installato ({exc})")
    if not out:
        out.append("nessuna differenza da portare su questo PC")
    log("allineamento della configurazione dal partner: " + "; ".join(out[:6]))
    return out
