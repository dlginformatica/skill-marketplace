# -*- coding: utf-8 -*-
"""
claude_env.py — Modo AMBIENTE della skill project-capsule — v. file VERSION.

Backup e restore integrali dell'ambiente Claude (la parte che vive come
file) da un computer a un altro, agnostici rispetto al sistema operativo,
piu' sincronizzazione fra piu' computer tramite una cartella di trasporto.

Quattro comandi:

    inventory  scopre sull'OS corrente le radici dell'ambiente Claude
               (mappa per OS estendibile) e le radici di progetto dichiarate.
    backup     produce ENV_CAPSULE_<host>_<timestamp>.zip: payload per
               namespace con hash per file e censimento dei sospetti segreti.
    restore    su un altro computer (anche con OS diverso) rimappa i
               namespace sui percorsi locali, applica con backup e verifica
               hash, genera POST_RESTORE_CHECKLIST.md.
    sync       sincronizza le radici dichiarate fra piu' computer attraverso
               una cartella di trasporto (USB, NAS, cartella cloud-sincronizzata):
               mirror con stato, snapshot per macchina, conflitti senza
               perdita, cancellazioni via cestino.

Perimetro dichiarato (BRIEF-v5): l'identita' garantita e' quella dei FILE,
verificata per hash. Login all'account, approvazioni di sicurezza e
installazione delle app non sono file trasportabili: sono i tre passi della
checklist post-restore. Le conversazioni cloud seguono l'account.

Sicurezza: restore e sync operano in DRY-RUN salvo --apply; le
sovrascritture passano dal backup, le cancellazioni dal cestino
.claude-envsync/trash/; un lock sulla cartella di trasporto impedisce
sincronizzazioni simultanee. I file sospetti di contenere segreti sono
inclusi e censiti (decisione committente): la capsula d'ambiente e'
RISERVATA per costruzione.

Exit code: 0 successo; 1 anomalie (hash, conflitti rilevati in sync);
2 errore d'uso; 3 capsula/manifest/stato invalidi.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import platform
import re
import shutil
import socket
import sys
import time
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import capsule_common as cc

ENV_SCHEMA = "claude-env/1.0"
STATE_SCHEMA = "claude-envsync-state/1.0"
SNAP_SCHEMA = "claude-envsync-snapshot/1.0"
MAP_SCHEMA = "claude-env-map/1.0"
LOCK_TTL_SECONDS = 3600

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_MAP = SCRIPT_DIR.parent / "assets" / "env-map.json"
CHECKLIST_TEMPLATE = SCRIPT_DIR.parent / "assets" / "post-restore-checklist.md"

TEXT_SAMPLE = 64 * 1024


# --------------------------------------------------------------------------- #
# Mappa d'ambiente
# --------------------------------------------------------------------------- #
def current_os_key() -> str:
    s = platform.system().lower()
    if s.startswith("win"):
        return "windows"
    if s == "darwin":
        return "darwin"
    return "linux"


def load_map(path: Optional[str]) -> Dict[str, Any]:
    p = Path(path) if path else DEFAULT_MAP
    if not p.is_file():
        raise ValueError(f"mappa d'ambiente non trovata: {p}")
    data = cc.load_json(p)
    if data.get("schema") != MAP_SCHEMA:
        raise ValueError(f"mappa d'ambiente: atteso schema {MAP_SCHEMA}")
    return data


def expand(p: str) -> Path:
    return Path(os.path.expandvars(os.path.expanduser(p)))


def resolve_namespaces(envmap: Dict[str, Any]) -> Dict[str, Path]:
    """Per ogni namespace, il primo percorso candidato esistente sull'OS corrente."""
    osk = current_os_key()
    out: Dict[str, Path] = {}
    for name, spec in (envmap.get("namespaces") or {}).items():
        for cand in spec.get(osk, []):
            path = expand(cand)
            if path.exists():
                out[name] = path
                break
    return out


def load_roots(path: Optional[str]) -> List[Dict[str, str]]:
    """roots.json: [{name, path}] — radici di progetto/sync dichiarate dall'utente."""
    if not path:
        return []
    data = cc.load_json(Path(path))
    if not isinstance(data, list):
        raise ValueError("roots.json deve essere una lista di {name, path}")
    out = []
    for i, r in enumerate(data):
        if not isinstance(r, dict) or not r.get("name") or not r.get("path"):
            raise ValueError(f"roots[{i}]: servono name e path")
        name = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in r["name"])
        out.append({"name": name, "path": str(expand(r["path"]))})
    return out


# --------------------------------------------------------------------------- #
# Scansione con esclusioni e censimento segreti
# --------------------------------------------------------------------------- #
def _excluded(rel_parts: Tuple[str, ...], name: str, envmap: Dict[str, Any]) -> bool:
    exdirs = set(envmap.get("exclude_dirs") or [])
    if any(part in exdirs for part in rel_parts[:-1]):
        return True
    for pat in envmap.get("exclude_files") or []:
        if fnmatch.fnmatch(name, pat):
            return True
    return False


def _secret_suspect(path: Path, name: str, envmap: Dict[str, Any]) -> bool:
    for pat in envmap.get("secret_name_patterns") or []:
        if fnmatch.fnmatch(name.lower(), pat.lower()):
            return True
    rx = envmap.get("secret_content_regex")
    if rx:
        try:
            with path.open("rb") as fh:
                sample = fh.read(TEXT_SAMPLE)
            text = sample.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            return False
        if re.search(rx, text):
            return True
    return False


def skill_dir_of(rel_posix: str) -> Optional[str]:
    """Se il percorso relativo attraversa skills/<nome>/..., ritorna <nome>."""
    parts = rel_posix.split("/")
    for i, part in enumerate(parts[:-1]):
        if part == "skills":
            return parts[i + 1]
    return None


def filter_skills(entries: List[Dict[str, Any]],
                  allowed: Optional[List[str]]) -> List[Dict[str, Any]]:
    """Con allowed=None nessun filtro; altrimenti le voci sotto skills/<n>/
    sopravvivono solo se n e' nell'elenco (le altre voci passano sempre)."""
    if allowed is None:
        return entries
    allow = set(allowed)
    out = []
    for e in entries:
        sd = skill_dir_of(e["path"])
        if sd is None or sd in allow:
            out.append(e)
    return out


def scan_root(root: Path, envmap: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Inventario di un albero (o file singolo) con hash e censimento segreti."""
    entries: List[Dict[str, Any]] = []

    def add(p: Path, rel: str) -> None:
        try:
            st = p.stat()
        except OSError:
            return
        entries.append({
            "path": rel,
            "bytes": st.st_size,
            "mtime": int(st.st_mtime),
            "sha256": cc.sha256_file(p),
            "secret_suspect": _secret_suspect(p, p.name, envmap),
        })

    if root.is_file():
        add(root, root.name)
        return entries
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root).parts
        exdirs = set(envmap.get("exclude_dirs") or [])
        dirnames[:] = [d for d in dirnames if d not in exdirs]
        for fn in filenames:
            p = Path(dirpath) / fn
            rel = (Path(*rel_dir) / fn).as_posix() if rel_dir else fn
            if _excluded(tuple(rel.split("/")), fn, envmap):
                continue
            add(p, rel)
    entries.sort(key=lambda e: e["path"].lower())
    return entries


# --------------------------------------------------------------------------- #
# INVENTORY
# --------------------------------------------------------------------------- #
def cmd_inventory(args: argparse.Namespace) -> int:
    envmap = load_map(args.map)
    namespaces = resolve_namespaces(envmap)
    roots = load_roots(args.roots_file)
    print(f"# Inventario ambiente Claude — {socket.gethostname()} ({current_os_key()})")
    print()
    if not namespaces:
        print("Nessun namespace della mappa trovato su questo computer.")
    for name, path in namespaces.items():
        entries = scan_root(path, envmap)
        secret = sum(1 for e in entries if e["secret_suspect"])
        total = sum(e["bytes"] for e in entries)
        print(f"- {name}: `{path}` — {len(entries)} file, {total} byte, "
              f"{secret} sospetti segreti")
        # Percorso reale della skill ricavato dalle voci inventariate
        # (via skill_dir_of), senza assumere skills/ alla radice.
        skill_dirs: Dict[str, str] = {}
        for e in entries:
            sk = skill_dir_of(e["path"])
            if sk and sk not in skill_dirs:
                parts = e["path"].split("/")
                idx = parts.index("skills")
                skill_dirs[sk] = "/".join(parts[:idx + 2])
        for sk in sorted(skill_dirs):
            print(f"  - skill: {sk}")
            print(f"SKILL={sk}|{path / skill_dirs[sk]}")
    for r in roots:
        p = Path(r["path"])
        if not p.exists():
            print(f"- progetto {r['name']}: `{p}` — INESISTENTE")
            continue
        entries = scan_root(p, envmap)
        print(f"- progetto {r['name']}: `{p}` — {len(entries)} file, "
              f"{sum(e['bytes'] for e in entries)} byte")
    return 0


# --------------------------------------------------------------------------- #
# BACKUP
# --------------------------------------------------------------------------- #
def cmd_backup(args: argparse.Namespace) -> int:
    envmap = load_map(args.map)
    namespaces = resolve_namespaces(envmap)
    roots = load_roots(args.roots_file)
    if not namespaces and not roots:
        print("[errore] nulla da catturare: nessun namespace trovato e nessuna "
              "radice dichiarata (--roots-file).", file=sys.stderr)
        return 2
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    host = args.name or socket.gethostname()
    created = cc.now_utc_iso()
    sections: List[Dict[str, Any]] = []
    payload: List[Tuple[Path, str]] = []  # (sorgente, arcname)

    allowed = args.skills if getattr(args, "skills", None) is not None else None
    for name, root in namespaces.items():
        entries = filter_skills(scan_root(root, envmap), allowed)
        sections.append({"kind": "env", "name": name, "origin": str(root),
                         "file_count": len(entries),
                         "total_bytes": sum(e["bytes"] for e in entries),
                         "files": entries})
        for e in entries:
            src = (root / e["path"]) if root.is_dir() else root
            payload.append((src, f"env/{name}/{e['path']}"))
    for r in roots:
        root = Path(r["path"])
        if not root.exists():
            print(f"[avviso] radice di progetto inesistente, saltata: {root}",
                  file=sys.stderr)
            continue
        entries = scan_root(root, envmap)
        sections.append({"kind": "project", "name": r["name"], "origin": str(root),
                         "file_count": len(entries),
                         "total_bytes": sum(e["bytes"] for e in entries),
                         "files": entries})
        for e in entries:
            payload.append((root / e["path"] if root.is_dir() else root,
                            f"projects/{r['name']}/{e['path']}"))

    manifest = {
        "schema": ENV_SCHEMA,
        "created_utc": created,
        "classification": "RISERVATO",
        "source": {"host": host, "os": current_os_key(),
                   "platform": platform.platform()},
        "secret_policy": "inclusi e censiti (decisione committente 2026-06-10)",
        "sections": sections,
        "totals": {
            "file_count": sum(s["file_count"] for s in sections),
            "total_bytes": sum(s["total_bytes"] for s in sections),
            "secret_suspects": sum(1 for s in sections for e in s["files"]
                                   if e["secret_suspect"]),
        },
    }

    stamp = cc.compact_stamp(created)
    safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in host)
    zip_path = out_dir / f"ENV_CAPSULE_{safe}_{stamp}.zip"
    print(f"[1/2] Scrittura capsula d'ambiente ({manifest['totals']['file_count']} "
          f"file)", file=sys.stderr)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("env-manifest.json",
                    cc.json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        for src, arc in payload:
            if src.is_file():
                zf.write(src, arcname=arc)
    zip_sha = cc.sha256_file(zip_path)
    zip_path.with_name(zip_path.name + ".sha256").write_text(
        f"{zip_sha}  {zip_path.name}\n", encoding="utf-8")
    print(f"[2/2] SHA-256: {zip_sha}", file=sys.stderr)
    print(f"[ok] capsula d'ambiente (RISERVATO): {zip_path}", file=sys.stderr)
    if manifest["totals"]["secret_suspects"]:
        print(f"[avviso] {manifest['totals']['secret_suspects']} file censiti come "
              f"sospetti segreti: custodire la capsula di conseguenza.",
              file=sys.stderr)
    print(str(zip_path))
    return 0


# --------------------------------------------------------------------------- #
# RESTORE
# --------------------------------------------------------------------------- #
def validate_env_manifest(m: Any) -> List[str]:
    errors: List[str] = []
    if not isinstance(m, dict) or m.get("schema") != ENV_SCHEMA:
        return [f"schema non supportato: atteso {ENV_SCHEMA}"]
    if not isinstance(m.get("sections"), list):
        errors.append("sections mancante")
        return errors
    for i, s in enumerate(m["sections"]):
        if s.get("kind") not in ("env", "project") or not s.get("name"):
            errors.append(f"sections[{i}]: kind/name invalidi")
        for j, e in enumerate(s.get("files") or []):
            p = e.get("path")
            if not p or p.startswith("/") or ".." in Path(p).parts:
                errors.append(f"sections[{i}].files[{j}].path non sicuro: {p!r}")
            if not e.get("sha256") or len(e["sha256"]) != 64:
                errors.append(f"sections[{i}].files[{j}].sha256 malformato")
    return errors


def cmd_restore(args: argparse.Namespace) -> int:
    capsule = Path(args.env_capsule).resolve()
    if not capsule.is_file():
        print(f"[errore] capsula inesistente: {capsule}", file=sys.stderr)
        return 2
    envmap = load_map(args.map)
    try:
        zf = zipfile.ZipFile(capsule)
        manifest = cc.json.loads(zf.read("env-manifest.json").decode("utf-8"))
    except (zipfile.BadZipFile, KeyError, ValueError) as e:
        print(f"[errore] capsula illeggibile: {e}", file=sys.stderr)
        return 3
    errors = validate_env_manifest(manifest)
    if errors:
        for e in errors:
            print(f"  [manifest] {e}", file=sys.stderr)
        return 3

    osk = current_os_key()
    local_ns = resolve_namespaces(envmap)
    wanted = set(args.namespace or [])

    # Piano di rimappatura
    plan: List[Dict[str, Any]] = []
    blockers: List[str] = []
    for s in manifest["sections"]:
        if wanted and s["name"] not in wanted:
            continue
        if s["kind"] == "env":
            dest = local_ns.get(s["name"])
            if dest is None:
                # primo candidato della mappa per questo OS, anche se non esiste
                cands = (envmap["namespaces"].get(s["name"]) or {}).get(osk) or []
                if not cands:
                    blockers.append(f"namespace {s['name']}: nessun percorso noto "
                                    f"per {osk} nella mappa")
                    continue
                dest = expand(cands[0])
            plan.append({"section": s, "dest": dest})
        else:
            if not args.projects_dir:
                blockers.append(f"progetto {s['name']}: serve --projects-dir per "
                                "decidere dove ricrearlo")
                continue
            plan.append({"section": s,
                         "dest": Path(args.projects_dir).resolve() / s["name"]})

    print(f"# Piano di restore ambiente — destinazione {socket.gethostname()} ({osk})")
    print()
    print(f"- Capsula: `{capsule.name}` da {manifest['source']['host']} "
          f"({manifest['source']['os']})")
    for p in plan:
        s = p["section"]
        print(f"- {s['kind']}/{s['name']}: {s['file_count']} file → `{p['dest']}`")
    for b in blockers:
        print(f"- BLOCCO: {b}")
    if blockers:
        print("\n[errore] piano incompleto: risolvere i blocchi sopra.", file=sys.stderr)
        return 2
    if not args.apply:
        print("\nDry-run: nessuna scrittura. Rieseguire con --apply per procedere.")
        return 0

    stamp = cc.compact_stamp(cc.now_utc_iso())
    written = skipped = conflict_backup = 0
    bad: List[str] = []
    for p in plan:
        s, dest_root = p["section"], p["dest"]
        ns_prefix = ("env/" + s["name"]) if s["kind"] == "env" else ("projects/" + s["name"])
        single_file = dest_root.suffix != "" and s["file_count"] == 1 and \
            s["files"][0]["path"] == dest_root.name
        for e in s["files"]:
            arc = f"{ns_prefix}/{e['path']}"
            try:
                data = zf.read(arc)
            except KeyError:
                bad.append(arc + " (assente)")
                continue
            if cc.sha256_bytes(data) != e["sha256"]:
                bad.append(arc + " (hash)")
                continue
            dest = dest_root if single_file else dest_root / e["path"]
            if dest.exists():
                if cc.sha256_file(dest) == e["sha256"]:
                    skipped += 1
                    continue
                if not args.overwrite:
                    bad.append(f"{arc} (conflitto: esiste diverso; usare --overwrite)")
                    continue
                bdest = dest_root.parent / ".capsule-backup" / stamp / s["name"] / e["path"]
                bdest.parent.mkdir(parents=True, exist_ok=True)
                bdest.write_bytes(dest.read_bytes())
                conflict_backup += 1
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            written += 1
    zf.close()

    # Checklist post-restore
    checklist = CHECKLIST_TEMPLATE.read_text(encoding="utf-8") if \
        CHECKLIST_TEMPLATE.is_file() else "# Checklist post-restore\n"
    for k, v in (("{{HOST_TARGET}}", socket.gethostname()),
                 ("{{HOST_SOURCE}}", manifest["source"]["host"]),
                 ("{{OS_SOURCE}}", manifest["source"]["os"]),
                 ("{{CAPSULE}}", capsule.name),
                 ("{{DATE}}", cc.now_local_iso())):
        checklist = checklist.replace(k, v)
    chk_dir = Path(args.projects_dir).resolve() if args.projects_dir else capsule.parent
    chk_path = chk_dir / "POST_RESTORE_CHECKLIST.md"
    chk_path.parent.mkdir(parents=True, exist_ok=True)
    chk_path.write_text(checklist, encoding="utf-8")

    print(f"[ok] scritti {written} file | identici saltati {skipped} | "
          f"backup pre-sovrascrittura {conflict_backup}", file=sys.stderr)
    print(f"[ok] checklist: {chk_path}", file=sys.stderr)
    if bad:
        print(f"[avviso] {len(bad)} anomalie:", file=sys.stderr)
        for b in bad[:20]:
            print(f"  - {b}", file=sys.stderr)
        return 1
    return 0


# --------------------------------------------------------------------------- #
# SYNC — stato, lock, algoritmo a tre vie
# --------------------------------------------------------------------------- #
def _atomic_write(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + f".tmp-{os.getpid()}")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _load_json_or(path: Path, default: Any) -> Any:
    if path.is_file():
        return cc.load_json(path)
    return default


def acquire_lock(lock: Path, machine: str) -> bool:
    now = int(time.time())
    if lock.is_file():
        try:
            cur = cc.load_json(lock)
            if now - int(cur.get("at", 0)) < LOCK_TTL_SECONDS and \
               cur.get("machine") != machine:
                print(f"[errore] trasporto bloccato da {cur.get('machine')} "
                      f"(lock attivo): riprovare piu' tardi.", file=sys.stderr)
                return False
        except ValueError:
            pass
    _atomic_write(lock, cc.json.dumps({"machine": machine, "at": now}).encode())
    return True


def conflict_name(rel: str, writer: str) -> str:
    p = Path(rel)
    return str(p.with_name(f"{p.stem}.__conflict-{writer}{p.suffix}")).replace("\\", "/")


def cmd_sync(args: argparse.Namespace) -> int:
    envmap = load_map(args.map)
    roots = load_roots(args.roots_file)
    if not roots:
        print("[errore] sync richiede --roots-file con le radici da sincronizzare.",
              file=sys.stderr)
        return 2
    machine = "".join(ch if ch.isalnum() or ch in "-_." else "-" for ch in args.machine)
    transport = Path(args.transport).resolve()
    base = transport / "claude-envsync" / (args.set or "default")
    mirror_dir = base / "mirror"
    state_path = base / "state.json"
    snap_path = base / "machines" / f"{machine}.json"
    lock_path = base / "lock"

    base.mkdir(parents=True, exist_ok=True)
    if args.apply and not acquire_lock(lock_path, machine):
        return 2

    state = _load_json_or(state_path, {"schema": STATE_SCHEMA, "rev": 0, "files": {}})
    snap = _load_json_or(snap_path, {"schema": SNAP_SCHEMA, "files": {}})
    sfiles: Dict[str, Any] = state["files"]
    bfiles: Dict[str, Any] = snap["files"]

    actions: List[Dict[str, str]] = []
    conflicts: List[str] = []

    def plan(act: str, key: str, detail: str = "") -> None:
        actions.append({"action": act, "path": key, "detail": detail})

    now = cc.now_utc_iso()
    try:
        for r in roots:
            root = Path(r["path"])
            root.mkdir(parents=True, exist_ok=True)
            local = {f"{r['name']}/{e['path']}": e
                     for e in scan_root(root, envmap)}
            keys = set(local) | {k for k in set(sfiles) | set(bfiles)
                                 if k.startswith(r["name"] + "/")}
            for key in sorted(keys):
                rel_in_root = key[len(r["name"]) + 1:]
                lpath = root / rel_in_root
                mpath = mirror_dir / key
                l = local.get(key)
                m = sfiles.get(key)            # stato del mirror
                b = bfiles.get(key)            # snapshot di questa macchina
                lsha = l["sha256"] if l else None
                msha = (m or {}).get("sha256") if (m and not m.get("deleted")) else None
                bsha = (b or {}).get("sha256")
                m_deleted = bool(m and m.get("deleted"))

                local_changed = lsha != bsha
                remote_changed = (msha != bsha) or (m_deleted and bsha is not None)

                if not local_changed and not remote_changed:
                    continue
                if local_changed and not remote_changed:
                    if lsha is None:
                        plan("PUSH-DELETE", key)
                        if args.apply:
                            sfiles[key] = {"deleted": True, "by": machine, "at": now}
                            if mpath.is_file():
                                mpath.unlink()
                            bfiles.pop(key, None)
                    else:
                        plan("PUSH", key)
                        if args.apply:
                            _atomic_write(mpath, lpath.read_bytes())
                            sfiles[key] = {"sha256": lsha, "bytes": l["bytes"],
                                           "mtime": l["mtime"], "by": machine,
                                           "at": now}
                            bfiles[key] = {"sha256": lsha}
                elif remote_changed and not local_changed:
                    if m_deleted or msha is None:
                        plan("PULL-DELETE", key, "nel cestino locale")
                        if args.apply and lpath.is_file():
                            trash = root / ".claude-envsync" / "trash" / \
                                cc.compact_stamp(now) / rel_in_root
                            trash.parent.mkdir(parents=True, exist_ok=True)
                            shutil.move(str(lpath), str(trash))
                        if args.apply:
                            bfiles.pop(key, None)
                    else:
                        plan("PULL", key)
                        if args.apply:
                            data = mpath.read_bytes()
                            if cc.sha256_bytes(data) != msha:
                                conflicts.append(f"{key}: mirror corrotto (hash)")
                                continue
                            lpath.parent.mkdir(parents=True, exist_ok=True)
                            lpath.write_bytes(data)
                            bfiles[key] = {"sha256": msha}
                else:
                    # entrambi cambiati
                    if lsha == msha:
                        if args.apply:
                            bfiles[key] = {"sha256": lsha} if lsha else bfiles.pop(key, None)
                        continue
                    if lsha is None or msha is None or m_deleted:
                        # cancellazione contro modifica: vince la modifica, nulla si perde
                        plan("CONFLICT-RESURRECT", key,
                             "modifica contro cancellazione: il contenuto sopravvive")
                        conflicts.append(key)
                        if args.apply:
                            if lsha is None and msha:
                                data = mpath.read_bytes()
                                lpath.parent.mkdir(parents=True, exist_ok=True)
                                lpath.write_bytes(data)
                                bfiles[key] = {"sha256": msha}
                            elif lsha and (m_deleted or msha is None):
                                _atomic_write(mpath, lpath.read_bytes())
                                sfiles[key] = {"sha256": lsha, "bytes": l["bytes"],
                                               "mtime": l["mtime"], "by": machine,
                                               "at": now}
                                bfiles[key] = {"sha256": lsha}
                        continue
                    # modifica contro modifica: mai perdere nulla
                    writer = (m or {}).get("by", "remoto")
                    newest_local = (l["mtime"] if l else 0) >= int((m or {}).get("mtime", 0))
                    plan("CONFLICT", key,
                         f"due versioni: canonica {'locale' if newest_local else 'remota'}, "
                         f"l'altra accanto come .__conflict-*")
                    conflicts.append(key)
                    if args.apply:
                        alt_writer = writer if newest_local else machine
                        alt_key = conflict_name(key, alt_writer)
                        alt_rel = alt_key[len(r["name"]) + 1:]
                        if newest_local:
                            # remota → file di conflitto; locale → canonica
                            data = mpath.read_bytes()
                            (root / alt_rel).parent.mkdir(parents=True, exist_ok=True)
                            (root / alt_rel).write_bytes(data)
                            _atomic_write(mirror_dir / alt_key, data)
                            sfiles[alt_key] = {"sha256": cc.sha256_bytes(data),
                                               "bytes": len(data), "mtime": int(time.time()),
                                               "by": writer, "at": now}
                            _atomic_write(mpath, lpath.read_bytes())
                            sfiles[key] = {"sha256": lsha, "bytes": l["bytes"],
                                           "mtime": l["mtime"], "by": machine, "at": now}
                            bfiles[key] = {"sha256": lsha}
                            bfiles[alt_key] = {"sha256": sfiles[alt_key]["sha256"]}
                        else:
                            # locale → file di conflitto; remota → canonica
                            data_local = lpath.read_bytes()
                            (root / alt_rel).parent.mkdir(parents=True, exist_ok=True)
                            (root / alt_rel).write_bytes(data_local)
                            _atomic_write(mirror_dir / alt_key, data_local)
                            sfiles[alt_key] = {"sha256": cc.sha256_bytes(data_local),
                                               "bytes": len(data_local),
                                               "mtime": int(time.time()),
                                               "by": machine, "at": now}
                            data = mpath.read_bytes()
                            lpath.write_bytes(data)
                            bfiles[key] = {"sha256": msha}
                            bfiles[alt_key] = {"sha256": sfiles[alt_key]["sha256"]}

        if args.apply:
            state["rev"] = int(state.get("rev", 0)) + 1
            state["last_sync"] = {"machine": machine, "at": now}
            _atomic_write(state_path, (cc.json.dumps(state, ensure_ascii=False,
                                                     indent=2) + "\n").encode())
            _atomic_write(snap_path, (cc.json.dumps(snap, ensure_ascii=False,
                                                    indent=2) + "\n").encode())
    finally:
        if args.apply and lock_path.is_file():
            try:
                cur = cc.load_json(lock_path)
                if cur.get("machine") == machine:
                    lock_path.unlink()
            except (ValueError, OSError):
                pass

    # Rapporto
    counts: Dict[str, int] = {}
    for a in actions:
        counts[a["action"]] = counts.get(a["action"], 0) + 1
    print(f"# Sync — macchina '{machine}' ↔ trasporto `{base}` "
          f"({'APPLICATO' if args.apply else 'PROVA A SECCO'})")
    print()
    if not actions:
        print("Tutto allineato: nessuna azione necessaria.")
    for k in sorted(counts):
        print(f"- {k}: {counts[k]}")
    for a in actions[:200]:
        print(f"  - {a['action']}: `{a['path']}`" +
              (f" — {a['detail']}" if a["detail"] else ""))
    if conflicts:
        print(f"\nConflitti gestiti senza perdita: {len(conflicts)} "
              f"(versioni alternative come .__conflict-*)")
    if not args.apply and actions:
        print("\nDry-run: nessuna modifica. Rieseguire con --apply per procedere.")
    return 1 if conflicts and args.apply else 0


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Ambiente Claude: inventario, backup/restore integrali, sync multi-computer.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("inventory", help="Scopre le radici dell'ambiente su questo computer.")
    p.add_argument("--map", help="Mappa d'ambiente alternativa (default: assets/env-map.json).")
    p.add_argument("--roots-file", help="roots.json con le radici di progetto dichiarate.")

    p = sub.add_parser("backup", help="Produce la capsula d'ambiente ENV_CAPSULE_*.zip.")
    p.add_argument("--out", required=True, help="Cartella di destinazione della capsula.")
    p.add_argument("--map", help="Mappa d'ambiente alternativa.")
    p.add_argument("--roots-file", help="roots.json con le radici di progetto da includere.")
    p.add_argument("--name", help="Nome macchina (default: hostname).")
    p.add_argument("--skills", nargs="*",
                   help="Se indicato, dentro le cartelle skills/ dei namespace "
                        "vengono incluse SOLO le skill elencate (per nome di "
                        "cartella); il resto dell'ambiente non e' toccato.")

    p = sub.add_parser("restore", help="Ricrea l'ambiente da una capsula su questo computer.")
    p.add_argument("--env-capsule", required=True, help="ENV_CAPSULE_*.zip d'origine.")
    p.add_argument("--map", help="Mappa d'ambiente alternativa.")
    p.add_argument("--projects-dir", help="Cartella base dove ricreare i progetti.")
    p.add_argument("--namespace", nargs="*", help="Limita a sezioni specifiche (per nome).")
    p.add_argument("--overwrite", action="store_true",
                   help="Sovrascrive i file locali diversi (con backup).")
    p.add_argument("--apply", action="store_true", help="Esegue (default: dry-run).")

    p = sub.add_parser("sync", help="Sincronizza le radici dichiarate via cartella di trasporto.")
    p.add_argument("--transport", required=True, help="Cartella di trasporto condivisa.")
    p.add_argument("--machine", required=True, help="Nome univoco di questo computer.")
    p.add_argument("--set", help="Nome del set di sync (default: default).")
    p.add_argument("--roots-file", required=True, help="roots.json con le radici da sincronizzare.")
    p.add_argument("--map", help="Mappa d'ambiente alternativa (per le esclusioni).")
    p.add_argument("--apply", action="store_true", help="Esegue (default: dry-run).")
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "inventory":
            return cmd_inventory(args)
        if args.cmd == "backup":
            return cmd_backup(args)
        if args.cmd == "restore":
            return cmd_restore(args)
        if args.cmd == "sync":
            return cmd_sync(args)
    except ValueError as e:
        print(f"[errore] {e}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
