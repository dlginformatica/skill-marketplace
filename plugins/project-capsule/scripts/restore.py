# -*- coding: utf-8 -*-
"""
restore.py — Modo RIPRISTINO della skill project-capsule — v. file VERSION.

Legge una capsula .zip prodotta da capture.py (schema 1.0, 2.0 o 2.1) e la riporta
in un progetto di destinazione: valida il manifest, verifica l'integrita'
SHA-256 del payload, reinstalla i file (tutti o un sottoinsieme selezionato),
confronta l'ambiente software locale con quello registrato e produce un
RESTORE_REPORT.md.

Novita' della v2.0:
    - validazione strutturale del manifest prima di ogni azione (exit 3 se
      invalido), con lettura retrocompatibile delle capsule schema 1.0;
    - ripristino selettivo: --select GLOB ... (pattern sui path relativi)
      e --role RUOLO ... (governance, code, document, data, binary, other);
    - backup automatico dei file sovrascritti in
      <target>/.capsule-backup/<timestamp>/ con indice BACKUP_INDEX.json
      (hash pre-sovrascrittura); disattivabile con --no-backup.

Novita' della v2.1 — componenti incorporati (schema project-capsule/2.1):
    - verifica hash dei componenti (skill, allegati, documenti, strumenti)
      sempre; con --apply estrazione in <target>/components/<tipo>/<nome>/
      (saltabile con --no-components);
    - --install-skills <DIR>: installa le skill incorporate nella cartella
      skill indicata; le versioni gia' presenti e diverse vengono aggiornate
      previo backup in .capsule-backup/<timestamp>/skills/<nome>/; le
      identiche vengono saltate.

Sicurezza: di default opera in DRY-RUN (non scrive nulla nella destinazione).
Solo con --apply i file vengono materializzati. I file gia' presenti nella
destinazione non vengono sovrascritti se diversi, salvo --overwrite.

Uso:
    python restore.py --capsule <ZIP> --target <DIR> [--apply] [--overwrite]
                      [--select GLOB ...] [--role RUOLO ...]
                      [--no-components] [--install-skills <DIR>]
                      [--no-backup] [--backup-dir NOME] [--report <PATH>]

Exit code: 0 nessuna discrepanza bloccante; 1 conflitti irrisolti o hash
anomali; 2 errore d'uso; 3 manifest invalido o capsula malformata.
"""

from __future__ import annotations

import argparse
import fnmatch
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import capsule_common as cc


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Ripristina una capsula di progetto (v2).")
    ap.add_argument("--capsule", required=True, help="Percorso del bundle .zip della capsula.")
    ap.add_argument("--target", required=True, help="Cartella di destinazione del ripristino.")
    ap.add_argument("--apply", action="store_true", help="Scrive davvero i file (default: dry-run).")
    ap.add_argument("--overwrite", action="store_true",
                    help="Sovrascrive i file gia' presenti e diversi (con backup, salvo --no-backup).")
    ap.add_argument("--select", nargs="*", default=[],
                    help="Glob sui path relativi: ripristina solo i file che combaciano.")
    ap.add_argument("--role", nargs="*", default=[], choices=list(cc.FILE_ROLES),
                    help="Ripristina solo i file dei ruoli indicati.")
    ap.add_argument("--no-components", action="store_true",
                    help="Non estrarre i componenti incorporati (skill, allegati, "
                         "documenti, strumenti).")
    ap.add_argument("--install-skills",
                    help="Cartella skill del client: installa/aggiorna le skill "
                         "incorporate (con backup delle versioni sostituite).")
    ap.add_argument("--no-backup", action="store_true",
                    help="Non salvare copia dei file sovrascritti.")
    ap.add_argument("--backup-dir", default=".capsule-backup",
                    help="Nome della cartella di backup nella destinazione (default: .capsule-backup).")
    ap.add_argument("--report", help="Percorso del RESTORE_REPORT.md (default: nella destinazione).")
    return ap.parse_args(argv)


def read_capsule(zip_path: Path) -> Tuple[Dict[str, Any], zipfile.ZipFile]:
    """Apre lo zip e ne legge il manifest. Restituisce (manifest, zipfile aperto)."""
    zf = zipfile.ZipFile(zip_path, "r")
    names = set(zf.namelist())
    if "CAPSULE_MANIFEST.json" not in names:
        zf.close()
        raise ValueError("la capsula non contiene CAPSULE_MANIFEST.json")
    try:
        manifest = cc.json.loads(zf.read("CAPSULE_MANIFEST.json").decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        zf.close()
        raise ValueError(f"manifest illeggibile: {e}") from e
    return manifest, zf


def in_selection(entry: Dict[str, Any], select: List[str], roles: List[str]) -> bool:
    """True se la voce d'inventario rientra nella selezione richiesta."""
    if roles and entry.get("role") not in roles:
        return False
    if select:
        rel = entry["path"]
        name = entry.get("name") or Path(rel).name
        if not any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(name, pat)
                   for pat in select):
            return False
    return True


def verify_payload_integrity(manifest: Dict[str, Any], zf: zipfile.ZipFile,
                             select: List[str], roles: List[str]) -> List[Dict[str, Any]]:
    """Confronta l'hash dichiarato nel manifest con quello effettivo del payload."""
    results: List[Dict[str, Any]] = []
    names = set(zf.namelist())
    for entry in manifest["knowledge"]["files"]:
        if not entry.get("embedded"):
            continue
        if not in_selection(entry, select, roles):
            continue
        arc = f"payload/{entry['path']}"
        rec = {"path": entry["path"], "expected": entry["sha256"]}
        if arc not in names:
            rec.update({"status": "MISSING", "actual": None})
        else:
            actual = cc.sha256_bytes(zf.read(arc))
            rec.update({
                "status": "OK" if actual == entry["sha256"] else "HASH_MISMATCH",
                "actual": actual,
            })
        results.append(rec)
    return results


def plan_writes(manifest: Dict[str, Any], zf: zipfile.ZipFile, target: Path,
                overwrite: bool, select: List[str], roles: List[str]
                ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Decide cosa scrivere. Ritorna (azioni, conflitti).
    Un conflitto e' un file gia' presente in destinazione con hash diverso e
    senza --overwrite.
    """
    actions: List[Dict[str, Any]] = []
    conflicts: List[Dict[str, Any]] = []
    names = set(zf.namelist())
    for entry in manifest["knowledge"]["files"]:
        if not entry.get("embedded"):
            continue
        if not in_selection(entry, select, roles):
            continue
        arc = f"payload/{entry['path']}"
        if arc not in names:
            continue
        dest = target / entry["path"]
        if dest.exists():
            existing = cc.sha256_file(dest)
            if existing == entry["sha256"]:
                actions.append({"path": entry["path"], "action": "SKIP_IDENTICAL"})
                continue
            if not overwrite:
                conflicts.append({"path": entry["path"],
                                  "existing_sha256": existing,
                                  "capsule_sha256": entry["sha256"]})
                actions.append({"path": entry["path"], "action": "CONFLICT_SKIP"})
                continue
            actions.append({"path": entry["path"], "action": "OVERWRITE",
                            "existing_sha256": existing})
        else:
            actions.append({"path": entry["path"], "action": "CREATE"})
    return actions, conflicts


def backup_overwrites(target: Path, actions: List[Dict[str, Any]],
                      backup_dir_name: str, stamp: str) -> Optional[Dict[str, Any]]:
    """
    Salva una copia dei file che stanno per essere sovrascritti in
    <target>/<backup_dir_name>/<stamp>/, preservando i path relativi, e
    scrive BACKUP_INDEX.json con gli hash pre-sovrascrittura.
    Ritorna un riepilogo, o None se non c'era nulla da salvare.
    """
    to_save = [a for a in actions if a["action"] == "OVERWRITE"]
    if not to_save:
        return None
    backup_root = target / backup_dir_name / stamp
    index: List[Dict[str, Any]] = []
    for act in to_save:
        rel = act["path"]
        src = target / rel
        if not src.is_file():
            continue
        dst = backup_root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(src.read_bytes())
        index.append({
            "path": rel,
            "sha256": act.get("existing_sha256") or cc.sha256_file(src),
            "bytes": src.stat().st_size,
        })
    summary = {
        "backup_root": str(backup_root),
        "created_utc": stamp,
        "file_count": len(index),
        "files": index,
    }
    cc.dump_json(summary, backup_root / "BACKUP_INDEX.json")
    return summary


def apply_writes(manifest: Dict[str, Any], zf: zipfile.ZipFile, target: Path,
                 actions: List[Dict[str, Any]]) -> int:
    """Materializza i file secondo il piano. Ritorna il numero di file scritti."""
    written = 0
    for act in actions:
        if act["action"] not in ("CREATE", "OVERWRITE"):
            continue
        rel = act["path"]
        data = zf.read(f"payload/{rel}")
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        written += 1
    return written


def iter_component_files(manifest: Dict[str, Any]):
    """Itera (componente, voce file, arcname) per i componenti incorporati."""
    for comp in manifest.get("components") or []:
        if comp.get("missing_at_capture"):
            continue
        base = f"components/{comp['type']}/{comp['name']}"
        for f in comp.get("files") or []:
            yield comp, f, f"{base}/{f['path']}"


def verify_components(manifest: Dict[str, Any], zf: zipfile.ZipFile) -> List[Dict[str, Any]]:
    """Verifica gli hash dei componenti incorporati senza scrivere nulla."""
    results: List[Dict[str, Any]] = []
    names = set(zf.namelist())
    for comp, f, arc in iter_component_files(manifest):
        rec = {"component": f"{comp['type']}/{comp['name']}",
               "path": f["path"], "expected": f["sha256"]}
        if arc not in names:
            rec["status"] = "MISSING"
        else:
            actual = cc.sha256_bytes(zf.read(arc))
            rec["status"] = "OK" if actual == f["sha256"] else "HASH_MISMATCH"
        results.append(rec)
    return results


def extract_components(manifest: Dict[str, Any], zf: zipfile.ZipFile,
                       target: Path) -> int:
    """Estrae i componenti verificati in <target>/components/. Ritorna i file scritti."""
    written = 0
    names = set(zf.namelist())
    for comp, f, arc in iter_component_files(manifest):
        if arc not in names:
            continue
        data = zf.read(arc)
        if cc.sha256_bytes(data) != f["sha256"]:
            continue  # gia' segnalato dalla verifica; non si scrive contenuto anomalo
        dest = target / "components" / comp["type"] / comp["name"] / f["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        written += 1
    return written


def install_skills(manifest: Dict[str, Any], zf: zipfile.ZipFile,
                   skills_dir: Path, backup_root: Path,
                   no_backup: bool) -> List[Dict[str, Any]]:
    """
    Installa o aggiorna le skill incorporate nella cartella skill indicata.
    Per ogni skill: versione assente -> INSTALL; presente e identica ->
    IDENTICAL_SKIP; presente e diversa -> UPDATE, con backup dei file
    sostituiti in <backup_root>/skills/<nome>/ (salvo no_backup).
    """
    outcomes: List[Dict[str, Any]] = []
    names = set(zf.namelist())
    for comp in manifest.get("components") or []:
        if comp.get("type") != "skill" or comp.get("missing_at_capture"):
            continue
        dest_root = skills_dir / comp["name"]
        existed = dest_root.exists()
        written = 0
        updated_existing = False
        for f in comp.get("files") or []:
            arc = f"components/skill/{comp['name']}/{f['path']}"
            if arc not in names:
                continue
            dest = dest_root / f["path"]
            if dest.exists():
                if cc.sha256_file(dest) == f["sha256"]:
                    continue
                if not no_backup:
                    bdest = backup_root / "skills" / comp["name"] / f["path"]
                    bdest.parent.mkdir(parents=True, exist_ok=True)
                    bdest.write_bytes(dest.read_bytes())
                updated_existing = True
            data = zf.read(arc)
            if cc.sha256_bytes(data) != f["sha256"]:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            written += 1
        if written == 0:
            action = "IDENTICAL_SKIP"
        elif existed and updated_existing:
            action = "UPDATE"
        elif existed:
            action = "COMPLETE"   # cartella presente ma con file mancanti integrati
        else:
            action = "INSTALL"
        outcomes.append({"name": comp["name"], "action": action,
                         "files_written": written, "target": str(dest_root)})
    return outcomes


def compare_environment(manifest: Dict[str, Any]) -> Dict[str, Any]:
    """Confronta l'ambiente registrato con quello locale corrente."""
    recorded = manifest.get("environment", {})
    current = cc.probe_environment()

    def runtime_map(env: Dict[str, Any]) -> Dict[str, str]:
        out = {}
        for k, v in (env.get("runtimes") or {}).items():
            out[k] = v.get("version") if isinstance(v, dict) else str(v)
        return out

    rec_rt = runtime_map(recorded)
    cur_rt = runtime_map(current)
    runtime_diff = []
    for k in sorted(set(rec_rt) | set(cur_rt)):
        r = rec_rt.get(k)
        c = cur_rt.get(k)
        if r != c:
            runtime_diff.append({"runtime": k, "capsule": r, "local": c})

    def lib_map(env: Dict[str, Any]) -> Dict[str, str]:
        return {l["name"].lower(): l.get("version", "") for l in (env.get("libraries") or [])}

    rec_lib = lib_map(recorded)
    cur_lib = lib_map(current)
    missing_libs = sorted([n for n in rec_lib if n not in cur_lib])
    version_diff = sorted([
        {"library": n, "capsule": rec_lib[n], "local": cur_lib[n]}
        for n in rec_lib if n in cur_lib and rec_lib[n] != cur_lib[n]
    ], key=lambda d: d["library"])

    return {
        "os_capsule": recorded.get("os", {}),
        "os_local": current.get("os", {}),
        "runtime_diff": runtime_diff,
        "missing_libraries": missing_libs,
        "version_diff": version_diff,
        "missing_libraries_count": len(missing_libs),
    }


def render_report(manifest: Dict[str, Any], integrity: List[Dict[str, Any]],
                  actions: List[Dict[str, Any]], conflicts: List[Dict[str, Any]],
                  env_cmp: Dict[str, Any], target: Path, applied: bool,
                  writable: bool, select: List[str], roles: List[str],
                  backup_summary: Optional[Dict[str, Any]],
                  comp_integrity: List[Dict[str, Any]],
                  comp_extracted: int, comp_skipped: bool,
                  skill_outcomes: List[Dict[str, Any]]) -> str:
    src = manifest["source"]
    req = manifest.get("required_components", {}) or {}
    L: List[str] = []
    L.append(f"# Rapporto di ripristino — {src['project_name']}")
    L.append("")
    L.append(f"- Schema capsula: `{manifest.get('schema')}`")
    L.append(f"- Capsula creata (UTC): {manifest.get('created_utc')}")
    L.append(f"- Destinazione: `{target}`")
    L.append(f"- Modalita': {'APPLICATA' if applied else 'PROVA A SECCO (dry-run)'}")
    L.append(f"- Modello d'origine: {src.get('model') or 'n/d'}")
    if select or roles:
        L.append("- Selezione attiva:")
        if select:
            L.append(f"  - pattern: {', '.join('`' + s + '`' for s in select)}")
        if roles:
            L.append(f"  - ruoli: {', '.join(roles)}")
    L.append("")

    L.append("## Integrita' del payload")
    L.append("")
    ok = sum(1 for r in integrity if r["status"] == "OK")
    bad = [r for r in integrity if r["status"] != "OK"]
    L.append(f"- File verificati: {len(integrity)} | integri: {ok} | anomali: {len(bad)}")
    if bad:
        L.append("")
        L.append("| File | Stato |")
        L.append("| --- | --- |")
        for r in bad:
            L.append(f"| `{r['path']}` | {r['status']} |")
    L.append("")

    L.append("## Azioni sui file")
    L.append("")
    counts: Dict[str, int] = {}
    for a in actions:
        counts[a["action"]] = counts.get(a["action"], 0) + 1
    if counts:
        for k in sorted(counts):
            L.append(f"- {k}: {counts[k]}")
    else:
        L.append("- Nessun file incorporato rientra nella selezione richiesta.")
    if conflicts:
        L.append("")
        L.append("### Conflitti (file presenti e diversi, non sovrascritti)")
        L.append("")
        L.append("Esegui di nuovo con `--overwrite` per sostituirli (con backup "
                 "automatico), oppure risolvi a mano.")
        L.append("")
        L.append("| File | Hash locale (12) | Hash capsula (12) |")
        L.append("| --- | --- | --- |")
        for c in conflicts:
            L.append(f"| `{c['path']}` | `{c['existing_sha256'][:12]}` | `{c['capsule_sha256'][:12]}` |")
    L.append("")

    L.append("## Backup dei file sovrascritti")
    L.append("")
    if backup_summary:
        L.append(f"- Cartella di backup: `{backup_summary['backup_root']}`")
        L.append(f"- File salvati: {backup_summary['file_count']} "
                 f"(indice: `BACKUP_INDEX.json` con hash pre-sovrascrittura)")
    elif applied and any(a['action'] == 'OVERWRITE' for a in actions):
        L.append("- Backup DISATTIVATO (`--no-backup`): le versioni precedenti "
                 "dei file sovrascritti non sono state conservate.")
    else:
        L.append("- Nessuna sovrascrittura eseguita: backup non necessario.")
    L.append("")

    if manifest.get("components"):
        L.append("## Componenti incorporati")
        L.append("")
        okc = sum(1 for r in comp_integrity if r["status"] == "OK")
        badc = [r for r in comp_integrity if r["status"] != "OK"]
        L.append(f"- File di componente verificati: {len(comp_integrity)} | "
                 f"integri: {okc} | anomali: {len(badc)}")
        if badc:
            L.append("")
            L.append("| Componente | File | Stato |")
            L.append("| --- | --- | --- |")
            for r in badc:
                L.append(f"| {r['component']} | `{r['path']}` | {r['status']} |")
        missing = [c for c in manifest["components"] if c.get("missing_at_capture")]
        if missing:
            L.append("- Voci mancanti gia' alla cattura (non incorporate): " +
                     ", ".join(f"{c['type']}/{c['name']}" for c in missing))
        if comp_skipped:
            L.append("- Estrazione componenti SALTATA (`--no-components`).")
        elif applied:
            L.append(f"- File estratti in `components/`: {comp_extracted}")
        else:
            L.append("- Dry-run: nessuna estrazione eseguita.")
        if skill_outcomes:
            L.append("")
            L.append("### Installazione skill")
            L.append("")
            L.append("| Skill | Esito | File scritti | Destinazione |")
            L.append("| --- | --- | ---: | --- |")
            for o in skill_outcomes:
                L.append(f"| {o['name']} | {o['action']} | {o['files_written']} | "
                         f"`{o['target']}` |")
            L.append("")
            L.append("Esiti: INSTALL = nuova installazione; UPDATE = versione "
                     "precedente aggiornata (copia in backup); COMPLETE = file "
                     "mancanti integrati; IDENTICAL_SKIP = gia' identica.")
        L.append("")

    L.append("## Confronto ambiente software")
    L.append("")
    os_c = env_cmp["os_capsule"]
    os_l = env_cmp["os_local"]
    L.append(f"- OS capsula: {os_c.get('system')} {os_c.get('release')} ({os_c.get('machine')})")
    L.append(f"- OS locale:  {os_l.get('system')} {os_l.get('release')} ({os_l.get('machine')})")
    if env_cmp["runtime_diff"]:
        L.append("")
        L.append("### Differenze di runtime")
        L.append("")
        L.append("| Runtime | Capsula | Locale |")
        L.append("| --- | --- | --- |")
        for d in env_cmp["runtime_diff"]:
            L.append(f"| {d['runtime']} | {d['capsule'] or '—'} | {d['local'] or '—'} |")
    if env_cmp["missing_libraries"]:
        L.append("")
        L.append(f"### Librerie presenti nella capsula ma assenti in locale ({env_cmp['missing_libraries_count']})")
        L.append("")
        preview = env_cmp["missing_libraries"][:50]
        L.append(", ".join(preview) + (" …" if env_cmp["missing_libraries_count"] > 50 else ""))
    if env_cmp["version_diff"]:
        L.append("")
        L.append("### Librerie con versione diversa")
        L.append("")
        L.append("| Libreria | Capsula | Locale |")
        L.append("| --- | --- | --- |")
        for d in env_cmp["version_diff"][:60]:
            L.append(f"| {d['library']} | {d['capsule']} | {d['local']} |")
    L.append("")

    # Componenti richiesti: la verifica di presenza skill/plugin/MCP e' demandata
    # a Claude nella sessione (lo script non vede l'elenco skill della sessione).
    if any(req.get(k) for k in ("skills", "plugins", "mcp_connectors", "folders")):
        L.append("## Componenti richiesti (verifica a cura di Claude nella sessione)")
        L.append("")
        for title, key in (
            ("Skill", "skills"),
            ("Plugin", "plugins"),
            ("MCP/connettori", "mcp_connectors"),
            ("Cartelle e diritti", "folders"),
        ):
            items = req.get(key) or []
            if items:
                L.append(f"### {title}")
                for it in items:
                    L.append(f"- [ ] {it}")
                L.append("")

    L.append("## Diritti sulla destinazione")
    L.append("")
    L.append(f"- Cartella `{target}` scrivibile: {'si' if writable else 'NO'}")
    if not writable:
        L.append("- Azione: assegna a Claude i diritti di scrittura sulla cartella "
                 "(in Cowork: connetti la cartella e approva la scrittura).")
    L.append("")

    return "\n".join(L).rstrip() + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    capsule = Path(args.capsule).resolve()
    target = Path(args.target).resolve()

    if not capsule.is_file():
        print(f"[errore] capsula inesistente: {capsule}", file=sys.stderr)
        return 2
    if any(sep in args.backup_dir for sep in ("/", "\\")) or ".." in args.backup_dir:
        print("[errore] --backup-dir deve essere un nome di cartella semplice", file=sys.stderr)
        return 2

    print(f"[1/7] Apertura capsula: {capsule}", file=sys.stderr)
    try:
        manifest, zf = read_capsule(capsule)
    except (ValueError, zipfile.BadZipFile) as e:
        print(f"[errore] {e}", file=sys.stderr)
        return 3

    try:
        print("[2/7] Validazione manifest", file=sys.stderr)
        errors = cc.validate_manifest(manifest)
        if errors:
            for err in errors:
                print(f"  [manifest] {err}", file=sys.stderr)
            print("[errore] manifest invalido: ripristino interrotto", file=sys.stderr)
            return 3
        if manifest.get("schema") != cc.SCHEMA_ID:
            print(f"  [nota] capsula con schema {manifest.get('schema')}: "
                  f"lettura retrocompatibile", file=sys.stderr)

        print("[3/7] Verifica integrita' payload (SHA-256)", file=sys.stderr)
        integrity = verify_payload_integrity(manifest, zf, args.select, args.role)
        comp_integrity = verify_components(manifest, zf)
        if comp_integrity:
            print(f"      componenti: {len(comp_integrity)} file verificati", file=sys.stderr)

        print("[4/7] Pianificazione scritture", file=sys.stderr)
        actions, conflicts = plan_writes(manifest, zf, target, args.overwrite,
                                         args.select, args.role)

        applied = False
        written = 0
        backup_summary: Optional[Dict[str, Any]] = None
        comp_extracted = 0
        skill_outcomes: List[Dict[str, Any]] = []
        stamp = cc.compact_stamp(cc.now_utc_iso())
        if args.apply:
            if conflicts and not args.overwrite:
                print(f"[avviso] {len(conflicts)} conflitti: scritture in conflitto saltate "
                      f"(usa --overwrite per forzare).", file=sys.stderr)
            if args.overwrite and not args.no_backup:
                backup_summary = backup_overwrites(target, actions,
                                                   args.backup_dir, stamp)
                if backup_summary:
                    print(f"      backup di {backup_summary['file_count']} file in "
                          f"{backup_summary['backup_root']}", file=sys.stderr)
            written = apply_writes(manifest, zf, target, actions)
            applied = True
            if manifest.get("components") and not args.no_components:
                comp_extracted = extract_components(manifest, zf, target)
                print(f"      componenti estratti: {comp_extracted} file in "
                      f"{target / 'components'}", file=sys.stderr)
            if args.install_skills:
                skills_dir = Path(args.install_skills).resolve()
                skills_dir.mkdir(parents=True, exist_ok=True)
                backup_root = target / args.backup_dir / stamp
                skill_outcomes = install_skills(manifest, zf, skills_dir,
                                                backup_root, args.no_backup)
                for o in skill_outcomes:
                    print(f"      skill {o['name']}: {o['action']} "
                          f"({o['files_written']} file)", file=sys.stderr)
            print(f"[5/7] Scritti {written} file in {target}", file=sys.stderr)
        else:
            print("[5/7] Dry-run: nessuna scrittura eseguita", file=sys.stderr)

        # Scrivibilita': se abbiamo appena scritto file con successo, la cartella
        # e' scrivibile per prova diretta; altrimenti si ricorre alla sonda. La
        # prova diretta e' piu' affidabile della sonda su filesystem montati.
        # In dry-run la sonda non crea la destinazione (create=False): usa il
        # primo antenato esistente, cosi' il dry-run non scrive davvero nulla.
        writable = True if written > 0 else cc.check_writable(target,
                                                             create=args.apply)

        print("[6/7] Confronto ambiente", file=sys.stderr)
        env_cmp = compare_environment(manifest)
        print("[7/7] Rapporto", file=sys.stderr)
        report = render_report(manifest, integrity, actions, conflicts, env_cmp,
                               target, applied, writable, args.select, args.role,
                               backup_summary, comp_integrity, comp_extracted,
                               args.no_components, skill_outcomes)
    finally:
        zf.close()

    report_path = Path(args.report).resolve() if args.report else (target / "RESTORE_REPORT.md")
    if args.apply or args.report:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report, encoding="utf-8")
        print(f"[ok] rapporto scritto: {report_path}", file=sys.stderr)
    else:
        # In dry-run senza --report, stampa il rapporto su stdout.
        sys.stdout.write(report)

    bad_integrity = any(r["status"] != "OK" for r in integrity) or \
        any(r["status"] != "OK" for r in comp_integrity)
    unresolved = bool(conflicts) and not args.overwrite
    return 1 if (bad_integrity or unresolved) else 0


if __name__ == "__main__":
    raise SystemExit(main())
