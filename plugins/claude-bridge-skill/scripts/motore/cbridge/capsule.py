"""Interoperabilita' con la skill project-capsule (dalla 4.0), schema `project-capsule/2.1`.

`cbridge capsule export <progetto>` produce una capsula leggibile e ripristinabile dalla
skill project-capsule (restore.py, preflight.py, viewer), con:
  - payload/<percorso>              i file della cartella del progetto (byte originali);
  - components/conversation/<id>/   le conversazioni di Claude Code (forma canonica di
                                    Claude Bridge: percorsi sostituiti da segnaposto);
  - components/conversation/memoria/ la memoria del progetto;
  - components/skill/<nome>/        le skill sincronizzate con il progetto;
  - CAPSULE_MANIFEST.json, CAPSULE.md, RESTORE_GUIDE.md, CAPSULE_VIEWER.html;
  - sidecar <capsula>.zip.sha256 (formato `HASH  NOMEFILE`).

`cbridge capsule import <capsula.zip> --dest <cartella>` verifica ogni impronta e crea
un progetto di Claude Bridge: i file del payload vanno nella cartella, le conversazioni
e la memoria esportate da Claude Bridge tornano nella storia di Claude Code, le skill
(solo con --installa-skill) nella cartella delle skill, senza mai sovrascrivere una
skill diversa gia' presente. Le capsule prodotte dalla skill (senza conversazioni in
forma Claude Bridge) si importano per la parte payload; i loro componenti restano in
<cartella>/components/ come li estrae la skill stessa.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import html
import json
import socket
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any, Dict, List, Optional, Tuple

from . import __version__
from .common import CBError, sha256_bytes, sha256_file
from .config import Config, safe_name
from .local import LocalProject

SCHEMA = "project-capsule/2.1"
CB_NOTE = "cbridge-key:"     # nota dei componenti: chiave Claude Bridge d'origine

GOV_NAMES = {"claude.md", "agents.md", "brief.md", "plan.md", "status.md", "changelog.md",
             "readme.md", "manifest.md", "review.md"}
CODE_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".c", ".h", ".cpp", ".cs", ".go",
            ".rs", ".rb", ".php", ".sh", ".ps1", ".bat", ".cmd", ".sql", ".html", ".css",
            ".kt", ".swift", ".r", ".m", ".vue", ".svelte", ".toml", ".ini", ".cfg"}
DOC_EXT = {".md", ".txt", ".rst", ".docx", ".doc", ".pdf", ".odt", ".rtf", ".pptx", ".epub",
           ".adoc", ".org", ".tex"}
DATA_EXT = {".json", ".jsonl", ".csv", ".tsv", ".xlsx", ".xls", ".yaml", ".yml", ".xml",
            ".parquet", ".sqlite", ".db"}


def role_of(rel: str, head: bytes) -> str:
    name = PurePosixPath(rel).name.lower()
    ext = PurePosixPath(rel).suffix.lower()
    if name in GOV_NAMES:
        return "governance"
    if ext in CODE_EXT:
        return "code"
    if ext in DOC_EXT:
        return "document"
    if ext in DATA_EXT:
        return "data"
    if b"\x00" in head[:8192]:
        return "binary"
    return "other"


def text_traits(head: bytes) -> Tuple[str, str]:
    if b"\x00" in head[:8192]:
        return "binary", "n/a"
    if head.startswith(b"\xef\xbb\xbf"):
        enc = "utf-8-sig"
    else:
        try:
            head.decode("utf-8")
            enc = "utf-8" if any(b > 127 for b in head) else "ascii"
        except UnicodeDecodeError as exc:
            # un carattere spezzato a fine blocco non e' un errore di codifica
            enc = "utf-8" if exc.start >= len(head) - 3 else "unknown"
    crlf = head.count(b"\r\n")
    lf = head.count(b"\n") - crlf
    cr = head.count(b"\r") - crlf
    kinds = [k for k, n in (("CRLF", crlf), ("LF", lf), ("CR", cr)) if n]
    le = "none" if not kinds else kinds[0] if len(kinds) == 1 else "mixed"
    return enc, le


def _manifest_hash(man: Dict[str, Any]) -> str:
    body = {k: v for k, v in man.items() if k != "integrity"}
    return hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True)
                          .encode("utf-8")).hexdigest()


def _now() -> Tuple[str, str]:
    u = _dt.datetime.now(_dt.timezone.utc)
    return u.strftime("%Y-%m-%dT%H:%M:%SZ"), u.astimezone().isoformat(timespec="seconds")


def export(cfg: Config, project: str, out: Optional[str] = None,
           conversations: bool = True, skills: bool = True) -> Dict[str, Any]:
    lp = LocalProject(cfg, project)
    man_items = lp.manifest()
    utc, local = _now()
    stamp = utc.replace("-", "").replace(":", "").replace("T", "_").rstrip("Z")
    fname = f"PROJECT_CAPSULE_{safe_name(project)}_{stamp}Z.zip"
    dest = Path(out).expanduser() if out else cfg.home / "capsules" / fname
    if dest.is_dir():
        dest = dest / fname
    dest.parent.mkdir(parents=True, exist_ok=True)
    files: List[Dict[str, Any]] = []
    comps: Dict[Tuple[str, str], Dict[str, Any]] = {}
    gov: List[Dict[str, Any]] = []
    tmp = dest.with_name(dest.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        for key in sorted(man_items):
            space = key.split("/", 1)[0]
            if space == "f":
                rel = key[2:]
                path, _mode = lp.resolve(key)
                if path is None or not path.is_file():
                    continue
                data = path.read_bytes()
                enc, le = text_traits(data[:1048576])
                ent = {"path": rel, "name": PurePosixPath(rel).name,
                       "role": role_of(rel, data[:8192]), "bytes": len(data),
                       "sha256": sha256_bytes(data), "encoding": enc, "line_ending": le,
                       "embedded": True}
                files.append(ent)
                if ent["role"] == "governance":
                    gov.append({k: ent[k] for k in ("path", "sha256", "bytes", "encoding",
                                                    "line_ending")})
                z.writestr("payload/" + rel, data)
                continue
            if space in ("h", "t", "fh") and conversations:
                parts = key.split("/")
                from .local import session_of_key
                sid = session_of_key(key)
                cname = sid or ("memoria" if len(parts) > 1 and parts[1] == "memory"
                                else "altro")
                ctype = "conversation"
                # percorso nel componente = chiave completa (h/…, t/…, fh/…): una sessione
                # raccoglie elementi di spazi diversi
                rel, prefix = key, ""
            elif space == "s" and skills:
                parts = key.split("/")
                ctype, cname, rel, prefix = "skill", parts[1], "/".join(parts[2:]), \
                    f"s/{parts[1]}/"
            else:
                continue
            fh, _s, sha, _m = lp.open_read(key)
            with fh:
                data = fh.read()
            c = comps.setdefault((ctype, cname), {
                "type": ctype, "name": safe_name(cname), "origin_path": "",
                "note": CB_NOTE + prefix, "missing_at_capture": False, "file_count": 0,
                "total_bytes": 0, "files": []})
            c["files"].append({"path": rel, "bytes": len(data), "sha256": sha})
            c["file_count"] += 1
            c["total_bytes"] += len(data)
            z.writestr(f"components/{ctype}/{c['name']}/{rel}", data)
        if skills:
            for (t, n), c in comps.items():
                if t == "skill":
                    c["origin_path"] = str(cfg.claude_dir / "skills" / n)
        if conversations:
            for (t, n), c in comps.items():
                if t == "conversation":
                    c["origin_path"] = str(lp.history_dir)
        total = sum(f["bytes"] for f in files)
        man: Dict[str, Any] = {
            "schema": SCHEMA, "capsule_version": "2.1", "created_utc": utc,
            "created_local": local,
            "source": {"project_name": project, "project_root": str(lp.root),
                       "client": f"Claude Bridge {__version__}", "model": None,
                       "host": socket.gethostname()},
            "config_used": {"profile": "backup-completo", "naming_template":
                            "PROJECT_CAPSULE_{name}_{utc}.zip", "include": lp.includes,
                            "exclude": lp.excludes, "exclude_dirs": [],
                            "embed": {r: {"embed": True, "max_mb": 0} for r in
                                      ("governance", "code", "document", "data", "binary",
                                       "other")},
                            "viewer": True},
            "governance": {"rules_version": None, "classification": "USO INTERNO",
                           "derogations": [], "files": gov},
            "environment": {"os": None, "runtimes": [], "compilers": [], "libraries": [],
                            "session_mcp_connectors": [], "session_skills_loaded":
                            sorted(n for (t, n) in comps if t == "skill"),
                            "session_plugins": [], "probed_utc": utc},
            "knowledge": {"file_count": len(files), "total_bytes": total, "files": files,
                          "conversation_synthesis": {"decisions": [], "blockers_resolved": [],
                                                     "milestones": [], "next_steps": [],
                                                     "open_questions": []}},
            "components": [comps[k] for k in sorted(comps)],
            "required_components": {"skills": sorted(n for (t, n) in comps if t == "skill"),
                                    "plugins": [], "mcp_connectors": [], "folders": []},
            "notes": ("Capsula prodotta da Claude Bridge (cbridge capsule export). Le "
                      "conversazioni sono in forma canonica di Claude Bridge: i percorsi "
                      "assoluti sono segnaposto @@CB.*@@, risolti da `cbridge capsule "
                      "import`."),
        }
        man["integrity"] = {"manifest_sha256": _manifest_hash(man),
                            "file_count": len(files), "total_bytes": total}
        mjson = json.dumps(man, ensure_ascii=False, indent=2)
        z.writestr("CAPSULE_MANIFEST.json", mjson)
        z.writestr("CAPSULE.md", _capsule_md(man))
        z.writestr("RESTORE_GUIDE.md", _restore_md(man))
        z.writestr("CAPSULE_VIEWER.html", _viewer(man))
    tmp.replace(dest)
    h = sha256_file(dest)
    dest.with_name(dest.name + ".sha256").write_text(f"{h}  {dest.name}\n", encoding="utf-8")
    return {"path": str(dest), "sha256": h, "files": len(files),
            "components": len(comps), "bytes": dest.stat().st_size}


def _capsule_md(m: Dict[str, Any]) -> str:
    k = m["knowledge"]
    roles: Dict[str, int] = {}
    for f in k["files"]:
        roles[f["role"]] = roles.get(f["role"], 0) + 1
    out = [f"# Capsula del progetto {m['source']['project_name']}", "",
           f"- schema: {m['schema']}; creata {m['created_local']} da {m['source']['client']}",
           f"- file: {k['file_count']} ({k['total_bytes']} byte); ruoli: " +
           ", ".join(f"{r} {n}" for r, n in sorted(roles.items())),
           f"- componenti: {len(m['components'])}", "", "## Componenti", ""]
    for c in m["components"]:
        out.append(f"- {c['type']} `{c['name']}`: {c['file_count']} file, "
                   f"{c['total_bytes']} byte")
    out += ["", f"Impronta del manifest: `{m['integrity']['manifest_sha256']}`", ""]
    return "\r\n".join(out)


def _restore_md(m: Dict[str, Any]) -> str:
    n = m["source"]["project_name"]
    return "\r\n".join([
        f"# Ripristino della capsula {n}", "",
        "Con Claude Bridge (consigliato, ripristina anche conversazioni e memoria):", "",
        "    cbridge capsule import <capsula.zip> --dest <cartella> [--installa-skill]", "",
        "Con la skill project-capsule: restore.py sulla capsula (payload e componenti "
        "estratti in <cartella>/components/).", "",
        "Verifica dell'integrita': `sha256sum -c <capsula>.zip.sha256`.", ""])


def _viewer(m: Dict[str, Any]) -> str:
    rows = "".join(f"<tr><td>{html.escape(f['path'])}</td><td>{f['role']}</td>"
                   f"<td style='text-align:right'>{f['bytes']}</td></tr>"
                   for f in m["knowledge"]["files"][:5000])
    comps = "".join(f"<li>{html.escape(c['type'])}: {html.escape(c['name'])} "
                    f"({c['file_count']} file)</li>" for c in m["components"])
    return ("<!DOCTYPE html><html lang='it'><head><meta charset='utf-8'><title>Capsula "
            f"{html.escape(m['source']['project_name'])}</title><style>body{{font-family:"
            "system-ui,sans-serif;margin:24px;color:#222}}table{border-collapse:collapse}"
            "td,th{border-bottom:1px solid #ddd;padding:3px 8px;font-size:13px}</style>"
            f"</head><body><h1>Capsula {html.escape(m['source']['project_name'])}</h1>"
            f"<p>{html.escape(m['schema'])} &middot; {html.escape(m['created_local'])} "
            f"&middot; {m['knowledge']['file_count']} file</p><h2>Componenti</h2><ul>{comps}"
            "</ul><h2>File</h2><table><tr><th>Percorso</th><th>Ruolo</th><th>Byte</th></tr>"
            f"{rows}</table></body></html>")


def _safe_rel(rel: str) -> bool:
    p = PurePosixPath(rel)
    return bool(rel) and not p.is_absolute() and ".." not in p.parts and ":" not in rel \
        and "\\" not in rel


def read_manifest(path: str) -> Dict[str, Any]:
    with zipfile.ZipFile(Path(path).expanduser()) as z:
        try:
            man = json.loads(z.read("CAPSULE_MANIFEST.json").decode("utf-8"))
        except KeyError:
            raise CBError(f"{path} non e' una capsula project-capsule") from None
    if not str(man.get("schema", "")).startswith("project-capsule/"):
        raise CBError(f"schema non riconosciuto: {man.get('schema')}")
    integ = man.get("integrity") or {}
    if integ.get("manifest_sha256") and integ["manifest_sha256"] != _manifest_hash(man):
        raise CBError("manifest della capsula alterato (impronta diversa)")
    return man


def import_capsule(cfg: Config, path: str, dest: str, name: Optional[str] = None,
                   install_skills: bool = False) -> Dict[str, Any]:
    man = read_manifest(path)
    project = safe_name(name or man["source"]["project_name"])
    if project in cfg.data["projects"]:
        raise CBError(f"il progetto '{project}' esiste gia' su questo PC: usare --name")
    side = Path(path).expanduser().with_name(Path(path).name + ".sha256")
    if side.is_file():
        want = side.read_text(encoding="utf-8").split()[0]
        if want != sha256_file(Path(path).expanduser()):
            raise CBError("la capsula non corrisponde al suo file .sha256")
    root = Path(dest).expanduser()
    res = {"project": project, "path": str(root), "files": 0, "history": 0, "skills": [],
           "skills_skipped": [], "components_left": [], "conflicts": 0}
    with zipfile.ZipFile(Path(path).expanduser()) as z:
        names = set(z.namelist())
        # verifica completa prima di scrivere
        for f in man["knowledge"]["files"]:
            if not _safe_rel(f["path"]):
                raise CBError(f"percorso non sicuro nella capsula: {f['path']}")
            if f.get("embedded") and sha256_bytes(z.read("payload/" + f["path"])) != f["sha256"]:
                raise CBError(f"capsula danneggiata: {f['path']}")
        for c in man.get("components") or []:
            for f in c.get("files", []):
                arc = f"components/{c['type']}/{c['name']}/{f['path']}"
                if not _safe_rel(f["path"]) or arc not in names:
                    raise CBError(f"componente non valido: {arc}")
                if sha256_bytes(z.read(arc)) != f["sha256"]:
                    raise CBError(f"capsula danneggiata: {arc}")
        root.mkdir(parents=True, exist_ok=True)
        cfg.add_project(project, str(root))
        cfg.save()
        lp = LocalProject(cfg, project)
        for f in man["knowledge"]["files"]:
            if not f.get("embedded"):
                continue
            target = root.joinpath(*f["path"].split("/"))
            data = z.read("payload/" + f["path"])
            if target.exists():
                if sha256_file(target) == f["sha256"]:
                    continue
                from .local import conflict_key
                target = root.joinpath(*conflict_key("f/" + f["path"], "capsula")[2:]
                                       .split("/"))
                res["conflicts"] += 1
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            res["files"] += 1
        for c in man.get("components") or []:
            note = str(c.get("note") or "")
            base = f"components/{c['type']}/{c['name']}/"
            if c["type"] == "conversation" and note.startswith(CB_NOTE):
                prefix = note[len(CB_NOTE):]
                for f in c["files"]:
                    key = prefix + f["path"]
                    if lp.current(key) is None:
                        lp.write_bytes(key, z.read(base + f["path"]), None, None)
                        res["history"] += 1
            elif c["type"] == "skill" and install_skills:
                sdir = cfg.claude_dir / "skills" / c["name"]
                same = sdir.is_dir() and all(
                    (sdir / f["path"]).is_file() and
                    sha256_file(sdir / f["path"]) == f["sha256"] for f in c["files"])
                if sdir.exists() and not same:
                    res["skills_skipped"].append(c["name"])
                    continue
                for f in c["files"]:
                    t = sdir.joinpath(*f["path"].split("/"))
                    t.parent.mkdir(parents=True, exist_ok=True)
                    t.write_bytes(z.read(base + f["path"]))
                res["skills"].append(c["name"])
            else:
                out = root / "components" / c["type"] / c["name"]
                for f in c["files"]:
                    t = out.joinpath(*f["path"].split("/"))
                    t.parent.mkdir(parents=True, exist_ok=True)
                    t.write_bytes(z.read(base + f["path"]))
                res["components_left"].append(f"{c['type']}/{c['name']}")
    return res
