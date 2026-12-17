"""Esportazione di un progetto Claude verso altri harness (dalla 4.0).

`cbridge harness export <progetto> --verso <harness> [--out D] [--nel-progetto]
[--anteprima] [--json]` traduce cio' che serve a lavorare sul progetto con un altro
agente di programmazione:

  istruzioni     CLAUDE.md del progetto, memoria del progetto, CLAUDE.md utente (--utente)
  skill          skill del progetto (.claude/skills), dell'utente sincronizzate con il
                 progetto o indicate con --skill, skill dei plugin
  comandi        comandi /… del progetto (.claude/commands) e dei plugin
  agenti         sottoagenti (.claude/agents) e dei plugin
  server MCP     .mcp.json del progetto, voce del progetto in ~/.claude.json, server
                 dell'utente; chiavi e token sostituiti da segnaposto ${NOME}
  plugin         scomposti nei loro componenti (skill, comandi, agenti, MCP, hook) e,
                 dove l'harness ha un formato di estensione, ricomposti in quel formato
  hook           solo dove l'harness li supporta; altrimenti elencati come perdita
  conversazioni  riassunto Markdown delle ultime sessioni (le sessioni non sono
                 trasferibili fra harness: formato e motore diversi)

Harness di destinazione (8): codex, gemini, copilot, kimi, opencode, cursor, devin,
agents (standard aperto Agent Skills). Ogni esportazione produce RAPPORTO-HARNESS.md
con il bilancio: IDENTICO, ADATTATO (con che cosa cambia), PERSO (causa e rimedio).
Le collocazioni non confermate dalla documentazione ufficiale consultata il 17/12/2026
sono marcate [DA VERIFICARE] nel rapporto: si verifichino prima dell'uso.

Nulla viene scritto nella cartella del progetto senza --nel-progetto; anche allora un
file esistente diverso non viene sovrascritto (si scrive accanto `<nome>.cbridge-nuovo`).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .common import CBError, sha256_bytes
from .config import Config

IDENTICO, ADATTATO, PERSO = "IDENTICO", "ADATTATO", "PERSO"

TARGETS: Dict[str, Dict[str, Any]] = {
    "codex": {
        "title": "OpenAI Codex (CLI/IDE)",
        "instructions": ["AGENTS.md"],
        "skills": ".agents/skills",
        "skill_keys": {"name", "description", "license", "metadata"},
        "commands": "skill",
        "agents": "instructions",
        "mcp": ("codex_toml", ".codex/config.toml"),
        "plugins": "expand",
        "hooks": False,
        "unverified": ["server MCP in .codex/config.toml ([mcp_servers.<nome>])"],
        "doc": "developers.openai.com/codex (AGENTS.md, skills in .agents/skills)",
    },
    "gemini": {
        "title": "Gemini CLI",
        "instructions": ["GEMINI.md"],
        "skills": ".gemini/skills",
        "skill_keys": {"name", "description", "license", "metadata"},
        "commands": "gemini_toml",
        "agents": "dir:.gemini/agents",
        "mcp": ("json_mcpServers", ".gemini/settings.json"),
        "plugins": "gemini_extension",
        "hooks": True,
        "unverified": [],
        "doc": "geminicli.com/docs (GEMINI.md, skills, estensioni gemini-extension.json)",
    },
    "copilot": {
        "title": "GitHub Copilot (VS Code, CLI, agente)",
        "instructions": [".github/copilot-instructions.md", "AGENTS.md"],
        "skills": ".github/skills",
        "skill_keys": {"name", "description", "license", "user-invocable",
                       "disable-model-invocation", "metadata"},
        "commands": "dir:.github/prompts:.prompt.md",
        "agents": "dir:.github/agents:.agent.md",
        "mcp": ("json_servers", ".vscode/mcp.json"),
        "plugins": "expand",
        "hooks": False,
        "unverified": ["comandi come .github/prompts/*.prompt.md",
                       "agenti come .github/agents/*.agent.md",
                       "server MCP in .vscode/mcp.json (chiave servers)"],
        "doc": "docs.github.com/copilot (istruzioni, agent skills)",
    },
    "kimi": {
        "title": "Kimi Code (Moonshot)",
        "instructions": ["AGENTS.md"],
        "skills": ".kimi-code/skills",
        "skill_keys": {"name", "description", "license", "metadata"},
        "commands": "skill",
        "agents": "instructions",
        "mcp": ("json_mcpServers", ".kimi-code/mcp.json"),
        "plugins": "kimi_plugin",
        "hooks": False,
        "unverified": ["istruzioni di progetto in AGENTS.md",
                       "server MCP: file .kimi-code/mcp.json da riportare in config.toml",
                       "installazione dei plugin in $KIMI_CODE_HOME/plugins/managed/"],
        "doc": "documentazione di Kimi Code (KIMI_CODE_HOME, kimi.plugin.json)",
    },
    "opencode": {
        "title": "OpenCode",
        "instructions": ["AGENTS.md"],
        "skills": ".opencode/skills",
        "skill_keys": {"name", "description", "license", "metadata"},
        "commands": "dir:.opencode/command:.md",
        "agents": "dir:.opencode/agent:.md",
        "mcp": ("opencode_json", "opencode.json"),
        "plugins": "expand",
        "hooks": False,
        "unverified": ["comandi in .opencode/command/", "agenti in .opencode/agent/",
                       "server MCP in opencode.json (chiave mcp, type local)"],
        "doc": "opencode.ai/docs (skills; legge anche .claude/skills e .agents/skills)",
    },
    "cursor": {
        "title": "Cursor",
        "instructions": [".cursor/rules/claude-md.mdc", "AGENTS.md"],
        "skills": "cursor_rules",
        "skill_keys": {"description"},
        "commands": "dir:.cursor/commands:.md",
        "agents": "instructions",
        "mcp": ("json_mcpServers", ".cursor/mcp.json"),
        "plugins": "expand",
        "hooks": False,
        "unverified": ["skill tradotte in regole .cursor/rules/*.mdc (cartella skill nativa "
                       "non verificata)", "comandi in .cursor/commands/",
                       "server MCP in .cursor/mcp.json"],
        "doc": "documentazione di Cursor (regole .mdc, AGENTS.md)",
    },
    "devin": {
        "title": "Devin Desktop / CLI (gia' Windsurf)",
        "instructions": ["AGENTS.md"],
        "skills": ".devin/skills",
        "skill_keys": {"name", "description", "license", "metadata"},
        "commands": "skill",
        "agents": "instructions",
        "mcp": ("json_mcpServers", ".devin/mcp_config.json"),
        "plugins": "expand",
        "hooks": False,
        "unverified": [],
        "doc": "docs.devin.ai (AGENTS.md, .devin/skills, .devin/mcp_config.json)",
    },
    "agents": {
        "title": "Standard aperto Agent Skills (qualunque harness compatibile)",
        "instructions": ["AGENTS.md"],
        "skills": ".agents/skills",
        "skill_keys": {"name", "description", "license", "allowed-tools", "metadata",
                       "compatibility"},
        "commands": "skill",
        "agents": "instructions",
        "mcp": ("json_mcpServers", "mcp.json"),
        "plugins": "expand",
        "hooks": False,
        "unverified": ["mcp.json neutro: ogni harness ha un suo file di configurazione"],
        "doc": "agentskills.io (formato SKILL.md)",
    },
}


# ---------------------------------------------------------------------- #
# Lettura del progetto Claude
# ---------------------------------------------------------------------- #
_FM = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.S)


def split_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    m = _FM.match(text)
    if not m:
        return {}, text
    meta: Dict[str, str] = {}
    key = None
    for line in m.group(1).splitlines():
        if re.match(r"^[A-Za-z0-9_-]+:", line):
            key, _, val = line.partition(":")
            key = key.strip()
            meta[key] = val.strip()
        elif key and line.startswith((" ", "\t")):
            meta[key] = (meta[key] + "\n" + line).strip()
    return meta, text[m.end():]


def _yaml_val(v: str) -> str:
    v = v.strip()
    if not v or "\n" in v:
        return v if v.startswith(("|", ">")) else json.dumps(v, ensure_ascii=False)
    if re.search(r"[:#\[\]{}]|^[-?!&*'\"%@`]", v) and not (v.startswith('"') and
                                                           v.endswith('"')):
        return json.dumps(v.strip("'"), ensure_ascii=False)
    return v


def join_frontmatter(meta: Dict[str, str], body: str) -> str:
    if not meta:
        return body
    lines = ["---"] + [f"{k}: {_yaml_val(v)}" for k, v in meta.items()] + ["---", ""]
    return "\n".join(lines) + body.lstrip("\n")


def _unquote(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        try:
            return json.loads(v) if v[0] == '"' else v[1:-1]
        except ValueError:
            return v[1:-1]
    return v


class Item:
    def __init__(self, kind: str, name: str, origin: str, files: Dict[str, bytes],
                 extra: Optional[Dict[str, Any]] = None) -> None:
        self.kind, self.name, self.origin, self.files = kind, name, origin, files
        self.extra = extra or {}


def _read_tree(d: Path) -> Dict[str, bytes]:
    out = {}
    for f in sorted(d.rglob("*")):
        if f.is_file() and not f.is_symlink():
            out[f.relative_to(d).as_posix()] = f.read_bytes()
    return out


def _plugin_dirs(cfg: Config) -> List[Tuple[str, Path]]:
    from .envcheck import _load, plugins_dir
    data = _load(plugins_dir(cfg) / "installed_plugins.json")
    out = []
    plugins = data.get("plugins") if isinstance(data, dict) else None
    if isinstance(plugins, dict):
        for pid, v in plugins.items():
            for rec in (v if isinstance(v, list) else [v]):
                if isinstance(rec, dict) and rec.get("installPath"):
                    p = Path(str(rec["installPath"])).expanduser()
                    if p.is_dir():
                        out.append((str(pid), p))
                        break
    return out


def collect(cfg: Config, project: str, skills: Optional[List[str]] = None,
            user_md: bool = False, plugins: Optional[List[str]] = None,
            sessions: int = 5) -> Dict[str, Any]:
    from .local import LocalProject
    lp = LocalProject(cfg, project)
    root = lp.root
    src: Dict[str, Any] = {"project": project, "root": str(root), "items": []}
    items: List[Item] = src["items"]
    instr = []
    if (root / "CLAUDE.md").is_file():
        instr.append(("CLAUDE.md del progetto", (root / "CLAUDE.md").read_text(
            encoding="utf-8", errors="replace")))
    mem = lp.history_dir / "memory"
    if mem.is_dir():
        for f in sorted(mem.glob("*.md")):
            instr.append((f"memoria: {f.name}", f.read_text(encoding="utf-8", errors="replace")))
    if user_md and (cfg.claude_dir / "CLAUDE.md").is_file():
        instr.append(("CLAUDE.md dell'utente", (cfg.claude_dir / "CLAUDE.md").read_text(
            encoding="utf-8", errors="replace")))
    src["instructions"] = instr
    # skill
    seen = set()
    for base, label in ((root / ".claude" / "skills", "progetto"),
                        (cfg.claude_dir / "skills", "utente")):
        if not base.is_dir():
            continue
        wanted = None
        if label == "utente":
            comp = lp.comps.get("skills") or []
            wanted = set(skills or []) | (set(comp) if isinstance(comp, list) else set())
            if comp == "all":
                wanted = None if not skills else set(skills)
            elif not wanted:
                continue
        for d in sorted(x for x in base.iterdir() if x.is_dir() and (x / "SKILL.md").is_file()):
            if wanted is not None and d.name not in wanted:
                continue
            if d.name in seen:
                continue
            seen.add(d.name)
            items.append(Item("skill", d.name, f"skill del {label}", _read_tree(d)))
    for kind, sub in (("command", "commands"), ("agent", "agents")):
        d = root / ".claude" / sub
        if d.is_dir():
            for f in sorted(d.rglob("*.md")):
                items.append(Item(kind, f.relative_to(d).with_suffix("").as_posix()
                                  .replace("/", ":"), f"{sub} del progetto",
                                  {"file.md": f.read_bytes()}))
    # server MCP
    mcp: Dict[str, Any] = {}
    pm = root / ".mcp.json"
    try:
        if pm.is_file():
            mcp.update((json.loads(pm.read_text(encoding="utf-8")) or {}).get("mcpServers", {}))
    except ValueError:
        pass
    try:
        cj = json.loads(cfg.claude_json.read_text(encoding="utf-8"))
        for k, v in (cj.get("projects") or {}).items():
            if Path(k).expanduser() == root or str(k).lower() == str(root).lower():
                mcp.update(v.get("mcpServers") or {})
        for k, v in (cj.get("mcpServers") or {}).items():
            mcp.setdefault(k, v)
    except (OSError, ValueError, AttributeError):
        pass
    for n, v in sorted(mcp.items()):
        items.append(Item("mcp", n, "server MCP", {}, {"def": v}))
    # plugin
    for pid, pdir in _plugin_dirs(cfg):
        short = pid.split("@", 1)[0]
        if plugins is not None and short not in plugins and pid not in plugins:
            continue
        manifest = {}
        for mf in (pdir / ".claude-plugin" / "plugin.json", pdir / "plugin.json"):
            if mf.is_file():
                try:
                    manifest = json.loads(mf.read_text(encoding="utf-8"))
                except ValueError:
                    manifest = {}
                break
        items.append(Item("plugin", short, f"plugin {pid}", {}, {"dir": pdir, "manifest":
                                                                 manifest}))
    # hook delle impostazioni
    for sp, label in ((root / ".claude" / "settings.json", "progetto"),
                      (cfg.claude_dir / "settings.json", "utente")):
        try:
            hooks = (json.loads(sp.read_text(encoding="utf-8")) or {}).get("hooks") \
                if sp.is_file() else None
        except ValueError:
            hooks = None
        if hooks:
            items.append(Item("hooks", f"hook ({label})", f"settings.json del {label}", {},
                              {"hooks": hooks}))
    # conversazioni: riassunto delle ultime sessioni
    from .chatsearch import message_text
    convs = []
    hd = lp.history_dir
    if hd.is_dir() and sessions > 0:
        files = sorted(hd.glob("*.jsonl"), key=lambda p: -p.stat().st_mtime)[:sessions]
        for f in files:
            asks = []
            with open(f, "r", encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    try:
                        o = json.loads(line)
                    except ValueError:
                        continue
                    role, text = message_text(o)
                    if role == "user" and text.strip() and not text.startswith("<"):
                        asks.append(text.strip().replace("\n", " ")[:300])
            convs.append({"id": f.stem, "asks": asks[-12:]})
    src["conversations"] = convs
    src["sessions_total"] = len(list(hd.glob("*.jsonl"))) if hd.is_dir() else 0
    return src


# ---------------------------------------------------------------------- #
# Traduzione
# ---------------------------------------------------------------------- #
class Export:
    def __init__(self, target: str) -> None:
        if target not in TARGETS:
            raise CBError(f"harness sconosciuto '{target}': {', '.join(TARGETS)}")
        self.target = target
        self.t = TARGETS[target]
        self.files: Dict[str, bytes] = {}
        self.rows: List[Dict[str, str]] = []
        self.secrets: List[str] = []

    def put(self, rel: str, data: Any) -> None:
        if isinstance(data, str):
            data = data.encode("utf-8")
        if rel in self.files and self.files[rel] != data and rel.endswith(".md"):
            self.files[rel] += b"\n\n" + data
        else:
            self.files[rel] = data

    def row(self, esito: str, kind: str, name: str, how: str, fix: str = "") -> None:
        self.rows.append({"esito": esito, "tipo": kind, "elemento": name, "come": how,
                          "rimedio": fix})


def _skill_md(ex: Export, meta: Dict[str, str], body: str) -> Tuple[str, List[str]]:
    keep = {k: v for k, v in meta.items() if k in ex.t["skill_keys"]}
    dropped = [k for k in meta if k not in ex.t["skill_keys"]]
    return join_frontmatter(keep, body), dropped


def _command_to_skill_md(name: str, meta: Dict[str, str], body: str) -> str:
    desc = _unquote(meta.get("description", "")) or f"Comando /{name} convertito da Claude Code"
    hint = _unquote(meta.get("argument-hint", ""))
    body2 = body.replace("$ARGUMENTS", "gli argomenti indicati dall'utente")
    body2 = re.sub(r"\$(\d)", r"l'argomento \1", body2)
    head = (f"Questa skill era il comando /{name} di Claude Code" +
            (f" (argomenti: {hint})" if hint else "") + ". Usala quando l'utente la richiama "
            "per nome o chiede cio' che descrive.\n\n")
    return join_frontmatter({"name": re.sub(r"[^a-z0-9-]", "-", name.lower()).strip("-"),
                             "description": desc}, head + body2)


def _mcp_clean(ex: Export, name: str, d: Any) -> Any:
    from .envcheck import looks_secret

    def walk(o: Any, path: str) -> Any:
        if isinstance(o, dict):
            return {k: walk(v, f"{path}.{k}") for k, v in o.items()}
        if isinstance(o, list):
            return [walk(v, f"{path}[{i}]") for i, v in enumerate(o)]
        if isinstance(o, str) and (looks_secret(o) or re.search(
                r"(token|secret|password|api[_-]?key|authorization)", path, re.I)):
            var = re.sub(r"[^A-Z0-9]+", "_", f"{name}_{path.rsplit('.', 1)[-1]}".upper()) \
                .strip("_")
            ex.secrets.append(f"{name}: {path.lstrip('.')} -> ${{{var}}}")
            return "${" + var + "}"
        return o
    return walk(d, "")


def _write_mcp(ex: Export, servers: Dict[str, Any]) -> None:
    if not servers:
        return
    kind, rel = ex.t["mcp"]
    if kind == "json_mcpServers":
        ex.put(rel, json.dumps({"mcpServers": servers}, ensure_ascii=False, indent=2) + "\n")
    elif kind == "json_servers":
        conv = {}
        for n, d in servers.items():
            dd = dict(d)
            dd.setdefault("type", "http" if dd.get("url") else "stdio")
            conv[n] = dd
        ex.put(rel, json.dumps({"servers": conv}, ensure_ascii=False, indent=2) + "\n")
    elif kind == "opencode_json":
        conv = {}
        for n, d in servers.items():
            if d.get("url"):
                conv[n] = {"type": "remote", "url": d["url"], "enabled": True,
                           **({"headers": d["headers"]} if d.get("headers") else {})}
            else:
                conv[n] = {"type": "local", "command": [d.get("command", "")] +
                           list(d.get("args") or []), "enabled": True,
                           **({"environment": d["env"]} if d.get("env") else {})}
        ex.put(rel, json.dumps({"$schema": "https://opencode.ai/config.json", "mcp": conv},
                               ensure_ascii=False, indent=2) + "\n")
    elif kind == "codex_toml":
        lines = ["# Server MCP tradotti da Claude Bridge (cbridge harness export)", ""]
        for n, d in servers.items():
            key = n if re.match(r"^[A-Za-z0-9_-]+$", n) else json.dumps(n)
            lines.append(f"[mcp_servers.{key}]")
            if d.get("url"):
                lines.append(f"url = {json.dumps(d['url'])}")
            else:
                lines.append(f"command = {json.dumps(d.get('command', ''))}")
                if d.get("args"):
                    lines.append("args = [" + ", ".join(json.dumps(str(a)) for a in d["args"])
                                 + "]")
            if d.get("env"):
                lines.append(f"[mcp_servers.{key}.env]")
                for k, v in d["env"].items():
                    lines.append(f"{k} = {json.dumps(str(v))}")
            lines.append("")
        ex.put(rel, "\n".join(lines))


def _instructions(ex: Export, src: Dict[str, Any]) -> None:
    parts = []
    for label, text in src["instructions"]:
        parts.append(f"<!-- da {label} -->\n{text.strip()}\n")
    if not parts:
        # niente da tradurre non e' una perdita: nota esclusa dall'indice di fedelta'
        ex.row(IDENTICO, "nota", "istruzioni",
               "il progetto non ha CLAUDE.md ne' memoria: nessuna istruzione da tradurre")
        return
    body = ("# Istruzioni del progetto " + src["project"] + "\n\n"
            "Tradotte da Claude Bridge dal progetto Claude Code (CLAUDE.md e memoria).\n\n" +
            "\n".join(parts))
    body = body.replace("CLAUDE.md", "il file di istruzioni")
    for rel in ex.t["instructions"]:
        if rel.endswith(".mdc"):
            ex.put(rel, join_frontmatter({"description": "Istruzioni del progetto (da "
                                          "CLAUDE.md)", "alwaysApply": "true"}, body))
        else:
            ex.put(rel, body)
    for label, _t in src["instructions"]:
        ex.row(ADATTATO if label.startswith("memoria") else IDENTICO, "istruzioni", label,
               "in " + " e ".join(ex.t["instructions"]) +
               (" (la memoria diventa parte delle istruzioni fisse)"
                if label.startswith("memoria") else " (testo identico, riunito)"),
               "aggiornare a mano: la memoria non si aggiorna piu' da sola"
               if label.startswith("memoria") else "")


def _skill(ex: Export, it: Item, base: Optional[str] = None) -> None:
    md = it.files.get("SKILL.md", b"").decode("utf-8", "replace")
    meta, body = split_frontmatter(md)
    if ex.t["skills"] == "cursor_rules":
        desc = _unquote(meta.get("description", "")) or it.name
        rule = join_frontmatter({"description": desc, "alwaysApply": "false"},
                                f"# Skill {it.name}\n\n" + body)
        ex.put(f".cursor/rules/skill-{it.name}.mdc", rule)
        for rel, data in it.files.items():
            if rel != "SKILL.md":
                ex.put(f".cursor/rules/skill-{it.name}/{rel}", data)
        ex.row(ADATTATO, "skill", it.name, "regola .mdc con descrizione (attivata quando "
               "pertinente) + file di supporto accanto",
               "verificare la cartella skill nativa di Cursor [DA VERIFICARE]")
        return
    root = base or ex.t["skills"]
    new, dropped = _skill_md(ex, meta, body)
    ex.put(f"{root}/{it.name}/SKILL.md", new)
    for rel, data in it.files.items():
        if rel != "SKILL.md":
            ex.put(f"{root}/{it.name}/{rel}", data)
    if dropped:
        ex.row(ADATTATO, "skill", it.name, f"in {root}/{it.name}/; tolte le chiavi non "
               f"supportate: {', '.join(dropped)}",
               "le restrizioni di strumenti/modello vanno impostate nell'harness")
    else:
        ex.row(IDENTICO, "skill", it.name, f"in {root}/{it.name}/ (formato SKILL.md comune)")


def _command(ex: Export, it: Item, prefix: str = "") -> None:
    md = it.files["file.md"].decode("utf-8", "replace")
    meta, body = split_frontmatter(md)
    name = (prefix + it.name).replace(":", "-")
    how = ex.t["commands"]
    if how == "skill":
        root = ex.t["skills"] if ex.t["skills"] != "cursor_rules" else ".agents/skills"
        ex.put(f"{root}/cmd-{name}/SKILL.md", _command_to_skill_md(name, meta, body))
        ex.row(ADATTATO, "comando", "/" + it.name, f"diventa la skill cmd-{name} (richiamabile "
               "per nome; $ARGUMENTS diventa testo)", "richiamarla per nome nella richiesta")
    elif how == "gemini_toml":
        desc = _unquote(meta.get("description", "")) or f"Comando /{it.name}"
        prompt = body.replace("$ARGUMENTS", "{{args}}")
        toml = (f"description = {json.dumps(desc, ensure_ascii=False)}\n"
                f"prompt = '''\n{prompt.strip()}\n'''\n")
        ex.put(f".gemini/commands/{name.replace('-', '/') if ':' in it.name else name}.toml",
               toml)
        ex.row(ADATTATO, "comando", "/" + it.name, "file .toml di Gemini CLI ($ARGUMENTS -> "
               "{{args}}); chiavi allowed-tools/model non riportate",
               "verificare gli strumenti consentiti nelle impostazioni di Gemini")
    elif how.startswith("dir:"):
        _, d, *suf = how.split(":")
        ext = suf[0] if suf else ".md"
        keep = {k: v for k, v in meta.items() if k in ("description", "argument-hint", "model")}
        ex.put(f"{d}/{name}{ext}", join_frontmatter(keep, body))
        ex.row(ADATTATO, "comando", "/" + it.name, f"in {d}/{name}{ext}",
               "[DA VERIFICARE] collocazione e sintassi degli argomenti")


def _agent(ex: Export, it: Item, prefix: str = "") -> None:
    md = it.files["file.md"].decode("utf-8", "replace")
    meta, body = split_frontmatter(md)
    name = (prefix + it.name).replace(":", "-")
    how = ex.t["agents"]
    if how == "instructions":
        desc = _unquote(meta.get("description", ""))
        txt = (f"\n## Ruolo specializzato: {name}\n\n" + (f"Quando: {desc}\n\n" if desc else "")
               + body.strip() + "\n")
        for rel in ex.t["instructions"]:
            if not rel.endswith(".mdc"):
                ex.put(rel, txt)
        ex.row(ADATTATO, "agente", it.name, "descritto nelle istruzioni come ruolo (l'harness "
               "non ha sottoagenti equivalenti)", "chiedere esplicitamente di assumere il ruolo")
    else:
        _, d, *suf = how.split(":")
        ext = suf[0] if suf else ".md"
        keep = {k: v for k, v in meta.items() if k in ("name", "description", "model", "tools")}
        ex.put(f"{d}/{name}{ext}", join_frontmatter(keep, body))
        ex.row(ADATTATO, "agente", it.name, f"in {d}/{name}{ext} (nomi degli strumenti da "
               "rivedere)", "[DA VERIFICARE] nomi degli strumenti nell'harness")


def _plugin(ex: Export, it: Item, servers: Dict[str, Any]) -> None:
    pdir: Path = it.extra["dir"]
    man = it.extra.get("manifest") or {}
    sub_skills = [d for d in sorted((pdir / "skills").iterdir()) if (d / "SKILL.md").is_file()] \
        if (pdir / "skills").is_dir() else []
    cmds = sorted((pdir / "commands").rglob("*.md")) if (pdir / "commands").is_dir() else []
    agents = sorted((pdir / "agents").rglob("*.md")) if (pdir / "agents").is_dir() else []
    pm = {}
    if (pdir / ".mcp.json").is_file():
        try:
            pm = json.loads((pdir / ".mcp.json").read_text(encoding="utf-8")).get(
                "mcpServers", {})
        except ValueError:
            pm = {}
    hooks = (pdir / "hooks" / "hooks.json").is_file()
    mode = ex.t["plugins"]
    if mode == "gemini_extension":
        base = f".gemini/extensions/{it.name}"
        ext = {"name": it.name, "version": str(man.get("version") or "1.0.0"),
               "description": str(man.get("description") or "")}
        if pm:
            ext["mcpServers"] = {n: _mcp_clean(ex, n, json.loads(json.dumps(d).replace(
                "${CLAUDE_PLUGIN_ROOT}", "${extensionPath}"))) for n, d in pm.items()}
        ex.put(f"{base}/gemini-extension.json", json.dumps(ext, ensure_ascii=False, indent=2))
        for d in sub_skills:
            for rel, data in _read_tree(d).items():
                ex.put(f"{base}/skills/{d.name}/{rel}", data)
        for f in cmds:
            meta, body = split_frontmatter(f.read_text(encoding="utf-8", errors="replace"))
            desc = _unquote(meta.get("description", "")) or f.stem
            ex.put(f"{base}/commands/{f.relative_to(pdir / 'commands').with_suffix('.toml').as_posix()}",
                   f"description = {json.dumps(desc, ensure_ascii=False)}\nprompt = '''\n"
                   f"{body.replace('$ARGUMENTS', '{{args}}').strip()}\n'''\n")
        for f in agents:
            ex.put(f"{base}/agents/{f.name}", f.read_bytes())
        if hooks:
            ex.put(f"{base}/hooks/hooks.json", (pdir / "hooks" / "hooks.json").read_bytes())
        ex.row(ADATTATO, "plugin", it.name, f"estensione Gemini in {base}/ ({len(sub_skills)} "
               f"skill, {len(cmds)} comandi, {len(agents)} agenti, {len(pm)} MCP"
               + (", hook" if hooks else "") + ")",
               "copiare in ~/.gemini/extensions/ o installare con `gemini extensions install`;"
               " nomi degli eventi di hook da verificare")
        return
    if mode == "kimi_plugin":
        base = f"kimi-plugins/{it.name}"
        km = {"name": it.name, "version": str(man.get("version") or "1.0.0"),
              "description": str(man.get("description") or "")}
        if sub_skills:
            km["skills"] = "./skills"
        if pm:
            km["mcpServers"] = {n: _mcp_clean(ex, n, d) for n, d in pm.items()}
        ex.put(f"{base}/kimi.plugin.json", json.dumps(km, ensure_ascii=False, indent=2))
        for d in sub_skills:
            for rel, data in _read_tree(d).items():
                ex.put(f"{base}/skills/{d.name}/{rel}", data)
        for f in cmds:
            meta, body = split_frontmatter(f.read_text(encoding="utf-8", errors="replace"))
            ex.put(f"{base}/skills/cmd-{f.stem}/SKILL.md", _command_to_skill_md(f.stem, meta,
                                                                                body))
        ex.row(ADATTATO, "plugin", it.name, f"plugin Kimi in {base}/ (kimi.plugin.json; "
               f"{len(sub_skills)} skill, {len(cmds)} comandi come skill, {len(pm)} MCP)",
               "installare in $KIMI_CODE_HOME/plugins/managed/ [DA VERIFICARE]")
        if agents or hooks:
            ex.row(PERSO, "plugin", f"{it.name}: agenti/hook",
                   f"{len(agents)} agenti e {'hook' if hooks else 'nessun hook'} senza "
                   "equivalente verificato", "riscriverli come istruzioni o skill")
        return
    # expand: componenti sciolti
    for d in sub_skills:
        _skill(ex, Item("skill", f"{it.name}-{d.name}", f"plugin {it.name}", _read_tree(d)))
    for f in cmds:
        _command(ex, Item("command", f.stem, f"plugin {it.name}", {"file.md": f.read_bytes()}),
                 prefix=f"{it.name}-")
    for f in agents:
        _agent(ex, Item("agent", f.stem, f"plugin {it.name}", {"file.md": f.read_bytes()}),
               prefix=f"{it.name}-")
    for n, d in pm.items():
        servers[f"{it.name}-{n}"] = _mcp_clean(ex, n, json.loads(json.dumps(d).replace(
            "${CLAUDE_PLUGIN_ROOT}", str(pdir).replace("\\", "/"))))
    ex.row(ADATTATO, "plugin", it.name, f"scomposto: {len(sub_skills)} skill, {len(cmds)} "
           f"comandi, {len(agents)} agenti, {len(pm)} MCP (percorsi del plugin resi assoluti)",
           "aggiornamenti del plugin non seguono: riesportare dopo un aggiornamento")
    if hooks:
        ex.row(PERSO, "plugin", f"{it.name}: hook", "l'harness non ha hook equivalenti "
               "verificati", "riprodurre a mano il comportamento (script o regole)")


def translate(src: Dict[str, Any], target: str) -> Export:
    ex = Export(target)
    _instructions(ex, src)
    servers: Dict[str, Any] = {}
    for it in src["items"]:
        if it.kind == "skill":
            _skill(ex, it)
        elif it.kind == "command":
            _command(ex, it)
        elif it.kind == "agent":
            _agent(ex, it)
        elif it.kind == "mcp":
            servers[it.name] = _mcp_clean(ex, it.name, it.extra["def"])
            ex.row(ADATTATO if ex.t["mcp"][0] != "json_mcpServers" else IDENTICO, "mcp", it.name,
                   f"in {ex.t['mcp'][1]}" + (" (formato convertito)"
                                             if ex.t["mcp"][0] != "json_mcpServers" else ""),
                   "completare le chiavi segnaposto" if any(s.startswith(it.name + ":")
                                                            for s in ex.secrets) else "")
        elif it.kind == "plugin":
            _plugin(ex, it, servers)
        elif it.kind == "hooks":
            ex.row(PERSO, "hook", it.name, "gli hook di Claude Code (eventi PreToolUse, "
                   "PostToolUse, ...) non hanno equivalente verificato in questo harness",
                   "riprodurli come script richiamati dalle istruzioni o con i meccanismi "
                   "dell'harness")
    _write_mcp(ex, servers)
    if src["conversations"]:
        lines = [f"# Riassunto delle conversazioni di Claude Code ({src['project']})", "",
                 f"Sessioni in totale: {src['sessions_total']}; qui le ultime "
                 f"{len(src['conversations'])}, con le richieste dell'utente.", ""]
        for c in src["conversations"]:
            lines += [f"## Sessione {c['id']}", ""] + [f"- {a}" for a in c["asks"]] + [""]
        ex.put("docs/conversazioni-claude.md", "\n".join(lines))
        ex.row(ADATTATO, "conversazioni", f"{src['sessions_total']} sessioni",
               "riassunto delle richieste delle ultime sessioni in docs/conversazioni-claude.md",
               "le sessioni restano riprendibili solo in Claude Code (claude --resume)")
        ex.row(PERSO, "conversazioni", "trascrizioni complete e stato delle sessioni",
               "formato e motore diversi: una sessione non si riprende in un altro harness",
               "tenere il progetto anche in Claude Code; il riassunto da' il contesto")
    for u in ex.t["unverified"]:
        ex.row(ADATTATO, "nota", "[DA VERIFICARE]", u, "controllare la documentazione "
               "dell'harness prima dell'uso")
    if ex.secrets:
        ex.row(ADATTATO, "segreti", f"{len(ex.secrets)} valori",
               "chiavi e token sostituiti da ${NOME}", "impostare le variabili d'ambiente o "
               "scrivere i valori a mano")
    ex.put("RAPPORTO-HARNESS.md", report_md(ex, src))
    return ex


def fidelity(rows: List[Dict[str, str]]) -> float:
    pesi = {IDENTICO: 1.0, ADATTATO: 0.6, PERSO: 0.0}
    rs = [r for r in rows if r["tipo"] not in ("nota", "segreti")]
    if not rs:
        return 1.0
    return round(sum(pesi.get(r["esito"], 0) for r in rs) / len(rs), 3)


def report_md(ex: Export, src: Dict[str, Any]) -> str:
    c: Dict[str, int] = {}
    for r in ex.rows:
        c[r["esito"]] = c.get(r["esito"], 0) + 1
    lines = [f"# Esportazione di {src['project']} verso {ex.t['title']}", "",
             f"Indice di fedelta': {fidelity(ex.rows):.0%} (identico 1, adattato 0,6, perso 0)."
             f" Esiti: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())), "",
             f"Riferimento: {ex.t['doc']}.", "",
             "| Esito | Tipo | Elemento | Come | Rimedio |", "|---|---|---|---|---|"]
    for r in ex.rows:
        lines.append("| " + " | ".join(r[k].replace("|", "/") for k in
                                       ("esito", "tipo", "elemento", "come", "rimedio")) + " |")
    if ex.secrets:
        lines += ["", "## Valori da completare", ""] + [f"- {s}" for s in ex.secrets]
    lines += ["", "## File prodotti", ""] + [f"- {k}" for k in sorted(ex.files)
                                              if k != "RAPPORTO-HARNESS.md"]
    return "\r\n".join(lines) + "\r\n"


def write(ex: Export, out: Path) -> Dict[str, Any]:
    written, kept = [], []
    for rel, data in sorted(ex.files.items()):
        t = out.joinpath(*rel.split("/"))
        if t.exists() and t.is_file():
            if sha256_bytes(t.read_bytes()) == sha256_bytes(data):
                continue
            if rel != "RAPPORTO-HARNESS.md":
                t = t.with_name(t.name + ".cbridge-nuovo")
                kept.append(rel)
        t.parent.mkdir(parents=True, exist_ok=True)
        t.write_bytes(data)
        written.append(str(t))
    return {"out": str(out), "written": len(written), "kept_existing": kept}


def export(cfg: Config, project: str, target: str, out: Optional[str] = None,
           in_project: bool = False, dry_run: bool = False, **kw: Any) -> Dict[str, Any]:
    src = collect(cfg, project, **kw)
    ex = translate(src, target)
    dest = Path(src["root"]) if in_project else \
        Path(out).expanduser() if out else cfg.home / "harness" / target / project
    res: Dict[str, Any] = {"target": target, "title": ex.t["title"], "rows": ex.rows,
                           "fidelity": fidelity(ex.rows), "files": sorted(ex.files),
                           "secrets": ex.secrets, "out": str(dest)}
    if not dry_run:
        res.update(write(ex, dest))
    return res


def lines(res: Dict[str, Any]) -> List[str]:
    out = [f"Esportazione verso {res['title']}: fedelta' {res['fidelity']:.0%}, "
           f"{len(res['files'])} file" + ("" if "written" not in res else
                                           f" in {res['out']}")]
    for r in res["rows"]:
        out.append(f"  {r['esito']:<9} {r['tipo']:<13} {r['elemento']}: {r['come']}"
                   + (f"  [rimedio: {r['rimedio']}]" if r["rimedio"] else ""))
    if res.get("kept_existing"):
        out.append("  file gia' presenti e diversi, non sovrascritti (scritto *.cbridge-nuovo): "
                   + ", ".join(res["kept_existing"]))
    return out
