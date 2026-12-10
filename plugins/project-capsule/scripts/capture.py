# -*- coding: utf-8 -*-
"""
capture.py — Modo CATTURA della skill project-capsule — v. file VERSION.

Produce una "capsula di progetto": un bundle .zip autocontenuto che fotografa
regole di governo, ambiente software, inventario della conoscenza e sintesi
delle conversazioni di un progetto, per trasportarlo in un altro progetto,
modello o client.

Novita' della v2.0:
    - configurazione su file (capsule.config.json) con profili predefiniti:
      backup-completo, trasporto-leggero, solo-governo, inventario;
    - glob include/exclude sui path, policy di embed per ruolo di file con
      soglia dimensionale per ruolo, template di naming del bundle;
    - CAPSULE_VIEWER.html incorporato nel bundle: dashboard HTML offline con
      il manifest iniettato inline, apribile con doppio clic;
    - schema manifest project-capsule/2.0 con blocco config_used;
    - hash SHA-256 dello zip emesso in un sidecar .sha256 accanto al bundle;
    - rilevamento encoding/line ending su campione (1 MiB), non piu' lettura
      integrale dei file.

Novita' della v2.1:
    - componenti incorporati: pacchetti skill, allegati di sessione, documenti
      esterni alla radice e strumenti/script locali vengono copiati nel bundle
      sotto components/<tipo>/<nome>/ con hash per file; elenco nel blocco
      components del manifest (schema project-capsule/2.1). I percorsi
      inesistenti producono un avviso e una voce marcata missing_at_capture.

Cosa NON puo' sapere lo script (parte di SESSIONE, fornita da Claude):
    - MCP/connettori attivi, skill caricate, plugin, versione del modello,
      sintesi ragionata delle conversazioni.
    Questi dati arrivano da un file di contesto JSON (--context) che Claude
    compila leggendo la propria sessione. Vedi assets/context-template.json.

Uso:
    python capture.py --project <DIR> --out <DIR>
                      [--config capsule.config.json] [--profile NOME]
                      [--context context.json] [--components comp.json]
                      [--name NOME] [--embed all|governance|none]
                      [--max-embed-mb N] [--exclude DIR ...] [--no-viewer]

Precedenza: flag CLI > file di configurazione > profilo predefinito.
Exit code: 0 successo; 2 errore d'uso o configurazione invalida.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

import capsule_common as cc
import capsule_config as cfgmod

SCRIPT_DIR = Path(__file__).resolve().parent
VIEWER_TEMPLATE = SCRIPT_DIR.parent / "assets" / "viewer-template.html"
VIEWER_PLACEHOLDER = "/*__MANIFEST_JSON__*/null"

# Mappa dei vecchi valori --embed (v1) sui profili v2, per retrocompatibilita'.
LEGACY_EMBED_TO_PROFILE = {
    "all": "backup-completo",
    "governance": "solo-governo",
    "none": "inventario",
}


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Cattura una capsula di progetto (v2).")
    ap.add_argument("--project", required=True, help="Cartella radice del progetto da catturare.")
    ap.add_argument("--out", required=True, help="Cartella di destinazione del bundle .zip.")
    ap.add_argument("--config", help="File capsule.config.json (profili, glob, policy embed).")
    ap.add_argument("--profile", help="Profilo predefinito: backup-completo, "
                                      "trasporto-leggero, solo-governo, inventario.")
    ap.add_argument("--context", help="JSON di contesto di sessione (MCP, skill, plugin, sintesi).")
    ap.add_argument("--components", help="JSON con lista di componenti {type,name,path,note} "
                                         "da incorporare (si somma a quelli della config).")
    ap.add_argument("--name", help="Nome simbolico del progetto (default: nome cartella).")
    ap.add_argument("--embed", choices=["all", "governance", "none"],
                    help="Scorciatoia retrocompatibile v1: equivale a un profilo.")
    ap.add_argument("--max-embed-mb", type=float,
                    help="Soglia per file incorporato (MB), applicata a tutti i ruoli.")
    ap.add_argument("--exclude", nargs="*", default=[],
                    help="Cartelle aggiuntive da escludere (per nome).")
    ap.add_argument("--no-viewer", action="store_true",
                    help="Non incorporare CAPSULE_VIEWER.html nel bundle.")
    ap.add_argument("--classification",
                    choices=list(cfgmod.CLASSIFICATIONS),
                    help="Classificazione di riservatezza della capsula.")
    return ap.parse_args(argv)


def resolve_config(args: argparse.Namespace) -> Dict[str, Any]:
    """Risoluzione: profilo predefinito < file config < flag CLI."""
    profile = args.profile
    if args.embed and not profile:
        profile = LEGACY_EMBED_TO_PROFILE[args.embed]
    cfg = cfgmod.load_config(args.config, profile)

    if args.max_embed_mb is not None:
        for role in cc.FILE_ROLES:
            cfg["embed"][role]["max_mb"] = args.max_embed_mb
    if args.exclude:
        cfg["exclude_dirs"] = sorted(set(cfg.get("exclude_dirs", [])) | set(args.exclude))
    if args.no_viewer:
        cfg["viewer"] = False
    if args.classification:
        cfg["classification"] = args.classification
    if args.name:
        cfg["project_name"] = args.name
    if args.components:
        extra = cc.load_json(Path(args.components))
        if not isinstance(extra, list):
            raise ValueError("--components: il file deve contenere una lista JSON")
        cfg["components"] = list(cfg.get("components", [])) + extra
        errors = cfgmod.validate_config(cfg)
        if errors:
            raise ValueError("componenti invalidi:\n  - " + "\n  - ".join(errors))
    return cfg


def classify_file(name: str) -> str:
    """Assegna un ruolo al file ai fini della capsula."""
    if name in cc.GOVERNANCE_FILENAMES:
        return "governance"
    lower = name.lower()
    if lower.endswith((".py", ".js", ".ts", ".sql", ".sh", ".yaml", ".yml", ".toml", ".ini")):
        return "code"
    if lower.endswith((".md", ".txt", ".rst")):
        return "document"
    if lower.endswith((".csv", ".tsv", ".json", ".xml", ".parquet")):
        return "data"
    if Path(name).suffix.lower() in cc.BINARY_EXTS:
        return "binary"
    return "other"


def scan_project(root: Path, cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Inventario completo dei file selezionati, con metadati, hash e decisione di embed."""
    inventory: List[Dict[str, Any]] = []
    for p in cc.iter_files(root, cfg.get("exclude_dirs")):
        try:
            size = p.stat().st_size
        except OSError:
            continue
        rel = cc.relposix(p, root)
        name = p.name
        if not cfgmod.file_selected(rel, name, cfg):
            continue
        role = classify_file(name)
        encoding, line_ending = cc.detect_text_props(p, role == "binary")
        inventory.append({
            "path": rel,
            "name": name,
            "role": role,
            "bytes": size,
            "sha256": cc.sha256_file(p),
            "encoding": encoding,
            "line_ending": line_ending,
            "embedded": cfgmod.embed_decision(role, size, cfg),
        })
    inventory.sort(key=lambda e: e["path"].lower())
    return inventory


def sanitize_component_name(name: str) -> str:
    """Nome di componente sicuro per percorsi zip e filesystem."""
    return "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in name.strip())


def scan_components(components: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Scansiona i componenti dichiarati (skill, attachment, document, tool).
    Ogni voce punta a un file o a una cartella; le cartelle vengono percorse
    con le esclusioni standard. I percorsi inesistenti non bloccano la
    cattura: producono un avviso e una voce marcata missing_at_capture.
    Le voci di file portano la chiave interna '_src' (percorso sorgente),
    rimossa dal manifest in build_manifest.
    """
    records: List[Dict[str, Any]] = []
    for comp in components or []:
        ctype = comp.get("type")
        name = sanitize_component_name(str(comp.get("name") or ""))
        origin = Path(str(comp.get("path") or "")).expanduser()
        rec: Dict[str, Any] = {
            "type": ctype, "name": name,
            "origin_path": str(origin), "note": comp.get("note"),
            "missing_at_capture": False,
            "file_count": 0, "total_bytes": 0, "files": [],
        }
        if origin.is_file():
            pairs = [(origin, origin.name)]
        elif origin.is_dir():
            pairs = [(p, cc.relposix(p, origin)) for p in cc.iter_files(origin)]
        else:
            rec["missing_at_capture"] = True
            print(f"[avviso] componente '{name}' ({ctype}): percorso inesistente, "
                  f"non incorporato: {origin}", file=sys.stderr)
            records.append(rec)
            continue
        for src, rel in sorted(pairs, key=lambda t: t[1].lower()):
            try:
                size = src.stat().st_size
            except OSError:
                continue
            rec["files"].append({"path": rel, "bytes": size,
                                 "sha256": cc.sha256_file(src), "_src": str(src)})
        rec["file_count"] = len(rec["files"])
        rec["total_bytes"] = sum(f["bytes"] for f in rec["files"])
        records.append(rec)
    return records


def load_context(path: Optional[str]) -> Dict[str, Any]:
    """Carica il contesto di sessione fornito da Claude, o uno scheletro vuoto."""
    skeleton: Dict[str, Any] = {
        "client": None,
        "model": None,
        "rules_version": None,
        "classification": None,
        "session_mcp_connectors": [],
        "session_skills_loaded": [],
        "session_plugins": [],
        "derogations": [],
        "conversation_synthesis": {
            "decisions": [],
            "blockers_resolved": [],
            "milestones": [],
            "next_steps": [],
            "open_questions": [],
        },
        "required_components": {
            "skills": [],
            "plugins": [],
            "mcp_connectors": [],
            "folders": [],
        },
        "notes": None,
    }
    if not path:
        return skeleton

    def strip_docs(obj: Any) -> Any:
        """Rimuove ricorsivamente le chiavi di documentazione ('_...')."""
        if isinstance(obj, dict):
            return {k: strip_docs(v) for k, v in obj.items() if not k.startswith("_")}
        if isinstance(obj, list):
            return [strip_docs(x) for x in obj]
        return obj

    data = strip_docs(cc.load_json(Path(path)))
    skeleton.update({k: v for k, v in data.items() if v is not None})
    return skeleton


def build_manifest(project_root: Path, name: str, inventory: List[Dict[str, Any]],
                   environment: Dict[str, Any], context: Dict[str, Any],
                   cfg: Dict[str, Any],
                   comp_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    governance = [e for e in inventory if e["role"] == "governance"]
    total_bytes = sum(e["bytes"] for e in inventory)
    classification = context.get("classification") or cfg.get("classification", "USO INTERNO")
    manifest: Dict[str, Any] = {
        "schema": cc.SCHEMA_ID,
        "capsule_version": cc.CAPSULE_VERSION,
        "created_utc": cc.now_utc_iso(),
        "created_local": cc.now_local_iso(),
        "source": {
            "project_name": name,
            "project_root": str(project_root),
            "client": context.get("client"),
            "model": context.get("model"),
            "host": environment["os"].get("node"),
        },
        "config_used": {
            "profile": cfg.get("profile"),
            "naming_template": cfg.get("naming_template"),
            "include": cfg.get("include", []),
            "exclude": cfg.get("exclude", []),
            "exclude_dirs": cfg.get("exclude_dirs", []),
            "embed": cfg.get("embed", {}),
            "viewer": cfg.get("viewer", True),
        },
        "governance": {
            "rules_version": context.get("rules_version"),
            "classification": classification,
            "derogations": context.get("derogations", []),
            "files": [
                {k: e[k] for k in ("path", "sha256", "bytes", "encoding", "line_ending")}
                for e in governance
            ],
        },
        "environment": {
            "os": environment["os"],
            "runtimes": environment["runtimes"],
            "compilers": environment["compilers"],
            "libraries": environment["libraries"],
            "session_mcp_connectors": context.get("session_mcp_connectors", []),
            "session_skills_loaded": context.get("session_skills_loaded", []),
            "session_plugins": context.get("session_plugins", []),
            "probed_utc": environment["probed_utc"],
        },
        "knowledge": {
            "file_count": len(inventory),
            "total_bytes": total_bytes,
            "files": inventory,
            "conversation_synthesis": context.get("conversation_synthesis", {}),
        },
        "components": [
            {
                "type": c["type"], "name": c["name"],
                "origin_path": c["origin_path"], "note": c.get("note"),
                "missing_at_capture": c["missing_at_capture"],
                "file_count": c["file_count"], "total_bytes": c["total_bytes"],
                "files": [{"path": f["path"], "bytes": f["bytes"],
                           "sha256": f["sha256"]} for f in c["files"]],
            }
            for c in comp_records
        ],
        "required_components": context.get("required_components", {}),
        "notes": context.get("notes"),
    }
    return manifest


def render_capsule_md(manifest: Dict[str, Any]) -> str:
    """Genera la resa umana CAPSULE.md (forma leggibile del manifest)."""
    src = manifest["source"]
    gov = manifest["governance"]
    env = manifest["environment"]
    kn = manifest["knowledge"]
    cfg = manifest.get("config_used", {})
    syn = kn.get("conversation_synthesis", {}) or {}
    req = manifest.get("required_components", {}) or {}

    L: List[str] = []
    L.append(f"# Capsula di progetto — {src['project_name']}")
    L.append("")
    L.append(f"- Schema: `{manifest['schema']}` (capsula v{manifest['capsule_version']})")
    L.append(f"- Creata (UTC): {manifest['created_utc']}")
    L.append(f"- Creata (locale): {manifest['created_local']}")
    L.append(f"- Radice progetto: `{src['project_root']}`")
    L.append(f"- Client: {src.get('client') or 'n/d'}")
    L.append(f"- Modello: {src.get('model') or 'n/d'}")
    L.append(f"- Host: {src.get('host') or 'n/d'}")
    L.append(f"- Classificazione: {gov.get('classification')}")
    L.append(f"- Versione regole: {gov.get('rules_version') or 'n/d'}")
    L.append(f"- Profilo di cattura: {cfg.get('profile') or 'n/d'}")
    if cfg.get("viewer"):
        L.append("- Interfaccia: `CAPSULE_VIEWER.html` incluso nel bundle "
                 "(aprire nel browser per l'ispezione interattiva)")
    L.append("")

    L.append("## Governo del progetto")
    L.append("")
    if gov["files"]:
        L.append("| File | Byte | Encoding | Line ending | SHA-256 (12) |")
        L.append("| --- | ---: | --- | --- | --- |")
        for f in gov["files"]:
            L.append(f"| `{f['path']}` | {f['bytes']} | {f['encoding']} | {f['line_ending']} | `{f['sha256'][:12]}` |")
    else:
        L.append("Nessun file di governo riconosciuto nella radice scansionata.")
    if gov.get("derogations"):
        L.append("")
        L.append("Deroghe registrate:")
        for d in gov["derogations"]:
            L.append(f"- {d}")
    L.append("")

    L.append("## Ambiente software")
    L.append("")
    os_i = env["os"]
    L.append(f"- OS: {os_i.get('system')} {os_i.get('release')} ({os_i.get('machine')})")
    rts = env.get("runtimes", {})
    if rts:
        L.append("- Runtime:")
        for k, v in rts.items():
            ver = v.get("version") if isinstance(v, dict) else v
            L.append(f"  - {k}: {ver}")
    if env.get("compilers"):
        L.append("- Compilatori/toolchain:")
        for c in env["compilers"]:
            L.append(f"  - {c['name']}: {c['version']}")
    L.append(f"- Librerie inventariate: {len(env.get('libraries', []))}")
    if env.get("session_mcp_connectors"):
        L.append(f"- MCP/connettori (sessione): {', '.join(env['session_mcp_connectors'])}")
    if env.get("session_skills_loaded"):
        L.append(f"- Skill caricate (sessione): {', '.join(env['session_skills_loaded'])}")
    if env.get("session_plugins"):
        L.append(f"- Plugin (sessione): {', '.join(env['session_plugins'])}")
    L.append("")

    L.append("## Conoscenza")
    L.append("")
    L.append(f"- File totali: {kn['file_count']}")
    L.append(f"- Byte totali: {kn['total_bytes']}")
    embedded = [f for f in kn["files"] if f.get("embedded")]
    L.append(f"- File incorporati nel payload: {len(embedded)}")
    L.append("")

    comps = manifest.get("components") or []
    if comps:
        L.append("## Componenti incorporati")
        L.append("")
        L.append("| Tipo | Nome | File | Byte | Origine | Stato |")
        L.append("| --- | --- | ---: | ---: | --- | --- |")
        for c in comps:
            stato = "MANCANTE ALLA CATTURA" if c.get("missing_at_capture") else "incorporato"
            L.append(f"| {c['type']} | {c['name']} | {c['file_count']} | "
                     f"{c['total_bytes']} | `{c['origin_path']}` | {stato} |")
        if any(c.get("note") for c in comps):
            L.append("")
            for c in comps:
                if c.get("note"):
                    L.append(f"- {c['name']}: {c['note']}")
        L.append("")

    if any(syn.get(k) for k in ("decisions", "blockers_resolved", "milestones", "next_steps", "open_questions")):
        L.append("## Sintesi delle conversazioni")
        L.append("")
        for title, key in (
            ("Decisioni", "decisions"),
            ("Blocker risolti", "blockers_resolved"),
            ("Milestone", "milestones"),
            ("Prossimi passi", "next_steps"),
            ("Domande aperte", "open_questions"),
        ):
            items = syn.get(key) or []
            if items:
                L.append(f"### {title}")
                for it in items:
                    L.append(f"- {it}")
                L.append("")

    if any(req.get(k) for k in ("skills", "plugins", "mcp_connectors", "folders")):
        L.append("## Componenti richiesti al ripristino")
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
                    L.append(f"- {it}")
                L.append("")

    if manifest.get("notes"):
        L.append("## Note")
        L.append("")
        L.append(str(manifest["notes"]))
        L.append("")

    return "\n".join(L).rstrip() + "\n"


def render_restore_guide(manifest: Dict[str, Any]) -> str:
    name = manifest["source"]["project_name"]
    L = [
        f"# Guida al ripristino — {name}",
        "",
        "Questa capsula e' autocontenuta. Per ispezionarla senza strumenti, apri",
        "`CAPSULE_VIEWER.html` nel browser (se incluso): inventario, ambiente,",
        "sintesi e checklist sono navigabili offline.",
        "",
        "Per ripristinarla in un nuovo progetto:",
        "",
        "1. Apri una sessione Cowork sul progetto/cartella di destinazione e assicurati",
        "   che Claude abbia accesso in scrittura a quella cartella.",
        "2. Chiedi a Claude di usare la skill `project-capsule` in modo ripristino,",
        "   indicando il percorso di questo file .zip e la cartella di destinazione.",
        "3. In alternativa, da terminale:",
        "",
        "   ```",
        "   python restore.py --capsule PROJECT_CAPSULE_<...>.zip --target <DIR> --apply",
        "   ```",
        "",
        "   Senza `--apply` lo script esegue una prova a secco (dry-run): verifica gli",
        "   hash, confronta l'ambiente e produce RESTORE_REPORT.md senza scrivere nulla.",
        "",
        "Componenti incorporati: se la capsula contiene skill, allegati, documenti",
        "o strumenti (cartella components/ del bundle), con `--apply` vengono",
        "estratti in `<destinazione>/components/<tipo>/<nome>/` previa verifica",
        "degli hash. Con `--install-skills <DIR>` le skill vengono anche installate",
        "(o aggiornate, con backup delle versioni sostituite) nella cartella skill",
        "indicata. Server MCP e plugin non sono trasportabili come file: vanno",
        "reinstallati nel client seguendo l'elenco 'componenti richiesti'.",
        "",
        "Opzioni utili del ripristino v2:",
        "",
        "- `--select \"GLOB\" ...`  ripristina solo i file che combaciano coi pattern;",
        "- `--role governance ...` ripristina solo i ruoli indicati;",
        "- `--overwrite`           sostituisce i file gia' presenti e diversi; quelli",
        "  sovrascritti vengono prima salvati in `.capsule-backup/<timestamp>/` con",
        "  indice `BACKUP_INDEX.json` (disattivabile con `--no-backup`).",
        "",
        "Il ripristino verifica l'integrita' SHA-256 del payload, valida il manifest,",
        "confronta l'ambiente software locale con quello registrato e segnala skill,",
        "plugin, connettori e diritti di cartella mancanti.",
        "",
        "Nota: skill, plugin e connettori MCP non vengono installati automaticamente;",
        "la capsula elenca cosa serve, e Claude verifica cosa e' presente nella nuova",
        "sessione, chiedendo se necessario di assegnare i diritti sulle cartelle.",
        "",
    ]
    return "\n".join(L)


def render_viewer(manifest: Dict[str, Any]) -> Optional[str]:
    """Inietta il manifest nel template del viewer. None se il template manca."""
    if not VIEWER_TEMPLATE.is_file():
        return None
    template = VIEWER_TEMPLATE.read_text(encoding="utf-8")
    if VIEWER_PLACEHOLDER not in template:
        return None
    # Lo zip include gia' i contenuti: nel viewer l'inventario basta senza payload.
    blob = cc.json.dumps(manifest, ensure_ascii=False)
    blob = blob.replace("</", "<\\/")  # evita chiusure premature di <script>
    return template.replace(VIEWER_PLACEHOLDER, blob)


def write_bundle(out_dir: Path, manifest: Dict[str, Any], capsule_md: str,
                 restore_guide: str, viewer_html: Optional[str],
                 project_root: Path, inventory: List[Dict[str, Any]],
                 cfg: Dict[str, Any],
                 comp_records: List[Dict[str, Any]]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = cc.compact_stamp(manifest["created_utc"])
    zip_name = cfgmod.render_bundle_name(cfg, manifest["source"]["project_name"], stamp)
    zip_path = out_dir / zip_name

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("CAPSULE_MANIFEST.json",
                    cc.json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        zf.writestr("CAPSULE.md", capsule_md)
        zf.writestr("RESTORE_GUIDE.md", restore_guide)
        if viewer_html is not None:
            zf.writestr("CAPSULE_VIEWER.html", viewer_html)
        for entry in inventory:
            if not entry.get("embedded"):
                continue
            src = project_root / entry["path"]
            if src.is_file():
                zf.write(src, arcname=f"payload/{entry['path']}")
        for comp in comp_records:
            if comp.get("missing_at_capture"):
                continue
            base = f"components/{comp['type']}/{comp['name']}"
            for f in comp["files"]:
                zf.write(f["_src"], arcname=f"{base}/{f['path']}")
    return zip_path


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    project_root = Path(args.project).resolve()
    out_dir = Path(args.out).resolve()

    if not project_root.is_dir():
        print(f"[errore] cartella progetto inesistente: {project_root}", file=sys.stderr)
        return 2

    try:
        cfg = resolve_config(args)
    except ValueError as e:
        print(f"[errore] {e}", file=sys.stderr)
        return 2

    name = cfg.get("project_name") or project_root.name

    print(f"[1/7] Configurazione: profilo '{cfg['profile']}'", file=sys.stderr)

    print(f"[2/7] Scansione progetto: {project_root}", file=sys.stderr)
    inventory = scan_project(project_root, cfg)
    print(f"      file selezionati: {len(inventory)} | incorporati: "
          f"{sum(1 for e in inventory if e['embedded'])}", file=sys.stderr)

    print("[3/7] Scansione componenti", file=sys.stderr)
    comp_records = scan_components(cfg.get("components") or [])
    if comp_records:
        emb = sum(1 for c in comp_records if not c["missing_at_capture"])
        print(f"      componenti dichiarati: {len(comp_records)} | incorporati: {emb} | "
              f"file: {sum(c['file_count'] for c in comp_records)}", file=sys.stderr)

    print("[4/7] Probe ambiente software", file=sys.stderr)
    probe_cfg = cfg.get("probe", {})
    environment = cc.probe_environment(
        include_python_libs=probe_cfg.get("python_libs", True),
        include_node_globals=probe_cfg.get("node_globals", True),
    )

    print("[5/7] Caricamento contesto di sessione", file=sys.stderr)
    context = load_context(args.context)

    print("[6/7] Costruzione manifest, rese leggibili e viewer", file=sys.stderr)
    manifest = build_manifest(project_root, name, inventory, environment, context,
                              cfg, comp_records)
    manifest_serial = cc.json.dumps(manifest, ensure_ascii=False, sort_keys=True)
    manifest["integrity"] = {
        "manifest_sha256": cc.sha256_text(manifest_serial),
        "file_count": manifest["knowledge"]["file_count"],
        "total_bytes": manifest["knowledge"]["total_bytes"],
    }
    capsule_md = render_capsule_md(manifest)
    restore_guide = render_restore_guide(manifest)
    viewer_html = render_viewer(manifest) if cfg.get("viewer", True) else None
    if cfg.get("viewer", True) and viewer_html is None:
        print("[avviso] template viewer non trovato o malformato: "
              "bundle senza CAPSULE_VIEWER.html", file=sys.stderr)

    print("[7/7] Sigillatura bundle .zip", file=sys.stderr)
    zip_path = write_bundle(out_dir, manifest, capsule_md, restore_guide,
                            viewer_html, project_root, inventory, cfg,
                            comp_records)

    zip_sha = cc.sha256_file(zip_path)
    sidecar = zip_path.with_name(zip_path.name + ".sha256")
    sidecar.write_text(f"{zip_sha}  {zip_path.name}\n", encoding="utf-8")

    print(f"[ok] capsula creata: {zip_path}", file=sys.stderr)
    print(f"[ok] SHA-256 bundle: {zip_sha} (sidecar: {sidecar.name})", file=sys.stderr)
    print(str(zip_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
