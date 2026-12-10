# -*- coding: utf-8 -*-
"""
merge.py — Modo MERGE della skill project-capsule — v. file VERSION.

Fonde da due a tre progetti — o capsule .zip, e quindi anche conversazioni
migrate — in un unico progetto con nome e percorso scelti dall'utente,
facendo loro condividere base documentale, allegati, conoscenza e produzione.

Principi:
    - unione con provenienza: ogni percorso e' tracciato (sorgente, hash);
    - stesso percorso + stesso hash → una sola copia condivisa;
    - stesso percorso + contenuto diverso → CONFLITTO, mai risolto in
      silenzio: strategia `manual` (default, decisioni in un file di
      risoluzioni), `newest` (vince la modifica piu' recente) o `priority`
      (vince la prima sorgente nell'ordine dato);
    - ambiguita' rilevate e riferite: collisioni di solo maiuscole/minuscole
      (pericolose su Windows), file delle capsule inventariati ma non
      incorporati (non fondibili), contenuti identici sotto percorsi diversi
      (duplicati), conflitti sui file di governo (sempre in evidenza);
    - convivenza deterministica: componenti `conversation` e artefatti di
      provenienza (capsule, rapporti RESTORE/MIGRATION/REGENERATION) vanno
      in spazi per sorgente e non confliggono mai fra loro;
    - sorgenti conservate di default; con --delete-sources ogni sorgente
      viene prima sigillata in una capsula in merge-archive/ (reversibile).

Uso:
    python merge.py --source <DIR|ZIP> --source <DIR|ZIP> [--source <DIR|ZIP>]
                    --target <DIR> [--strategy manual|newest|priority]
                    [--resolve merge-resolutions.json] [--plan-out FILE]
                    [--archive-sources] [--delete-sources] [--apply]

Senza --apply: prova a secco, stampa il MERGE_PLAN (e con --plan-out salva
merge-conflicts.json) senza scrivere nulla nella destinazione.
Exit code: 0 successo; 1 conflitti non risolti (in manual senza risoluzioni
complete: nessuna scrittura eseguita); 2 errore d'uso o guardia di sicurezza.
"""

from __future__ import annotations

import argparse
import io
import shutil
import sys
import tempfile
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import capsule_common as cc
import capture
import restore

RESOLUTIONS_SCHEMA = "project-capsule-merge-resolutions/1.0"
CONFLICTS_SCHEMA = "project-capsule-merge-conflicts/1.0"

# Artefatti di provenienza: non si fondono, si conservano per sorgente.
PROVENANCE_NAMES = {"RESTORE_REPORT.md", "MIGRATION_REPORT.md",
                    "REGENERATION_PROMPT.md", "REGENERATION_REPORT.md",
                    "MERGE_REPORT.md"}
PROVENANCE_PREFIXES = ("PROJECT_CAPSULE_",)
CONVERSATION_PREFIX = "components/conversation/"


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Fonde 2-3 progetti o capsule in un progetto unico.")
    ap.add_argument("--source", action="append", required=True,
                    help="Cartella di progetto o capsula .zip (2 o 3 occorrenze; "
                         "l'ordine e' la priorita' per --strategy priority).")
    ap.add_argument("--target", required=True,
                    help="Cartella del progetto unito (nome e percorso scelti "
                         "dall'utente); deve essere inesistente o vuota.")
    ap.add_argument("--strategy", choices=["manual", "newest", "priority"],
                    default="manual", help="Strategia sui conflitti (default: manual).")
    ap.add_argument("--resolve", help="File merge-resolutions.json (per strategy manual).")
    ap.add_argument("--plan-out", help="In dry-run, salva qui merge-conflicts.json.")
    ap.add_argument("--archive-sources", action="store_true",
                    help="Sigilla comunque ogni sorgente in una capsula in merge-archive/.")
    ap.add_argument("--delete-sources", action="store_true",
                    help="Elimina le sorgenti dopo il merge (implica capsula "
                         "d'archivio per ciascuna; reversibile).")
    ap.add_argument("--apply", action="store_true",
                    help="Esegue davvero (default: prova a secco).")
    return ap.parse_args(argv)


# --------------------------------------------------------------------------- #
# Sorgenti
# --------------------------------------------------------------------------- #
def source_label(idx: int, path: Path) -> str:
    base = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in path.stem)
    return f"s{idx}-{base}"


def materialize_source(idx: int, raw: str, tmp_root: Path) -> Tuple[Path, str, List[str]]:
    """
    Rende la sorgente una cartella su disco. Per le capsule .zip estrae
    payload e componenti in un'area temporanea via restore.py e raccoglie le
    ambiguita' (file inventariati ma non incorporati, quindi non fondibili).
    Ritorna (cartella, etichetta, ambiguita').
    """
    p = Path(raw).resolve()
    notes: List[str] = []
    if p.is_dir():
        return p, source_label(idx, p), notes
    if p.is_file() and p.suffix.lower() == ".zip":
        tmp = tmp_root / f"src{idx}"
        tmp.mkdir(parents=True, exist_ok=True)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = restore.main(["--capsule", str(p), "--target", str(tmp), "--apply"])
        if rc not in (0, 1):
            raise ValueError(f"sorgente {p.name}: capsula illeggibile (exit {rc})")
        try:
            with zipfile.ZipFile(p) as zf:
                manifest = cc.json.loads(zf.read("CAPSULE_MANIFEST.json").decode("utf-8"))
            missing = [e["path"] for e in manifest["knowledge"]["files"]
                       if not e.get("embedded")]
            if missing:
                notes.append(f"capsula {p.name}: {len(missing)} file inventariati ma "
                             f"non incorporati, non fondibili (primi: "
                             f"{', '.join(missing[:5])})")
        except Exception:
            pass
        # Il RESTORE_REPORT.md generato dall'estrazione non appartiene alla sorgente.
        rr = tmp / "RESTORE_REPORT.md"
        if rr.is_file():
            try:
                rr.unlink()
            except OSError:
                pass
        return tmp, source_label(idx, p), notes
    raise ValueError(f"sorgente non valida (ne' cartella ne' .zip): {raw}")


def route_path(rel: str, label: str) -> str:
    """
    Instradamento deterministico: conversazioni e artefatti di provenienza
    vanno in spazi per sorgente, tutto il resto resta al proprio percorso.
    """
    name = rel.split("/")[-1]
    if rel.startswith(CONVERSATION_PREFIX):
        rest = rel[len(CONVERSATION_PREFIX):]
        return f"{CONVERSATION_PREFIX}{label}/{rest}"
    if "/" not in rel and (name in PROVENANCE_NAMES or
                           any(name.startswith(pfx) for pfx in PROVENANCE_PREFIXES)):
        return f"merge-archive/provenance/{label}/{name}"
    return rel


def scan_source(root: Path, label: str) -> Dict[str, Dict[str, Any]]:
    """Mappa percorso-instradato → voce {src_label, abs, sha256, bytes, mtime, role}."""
    out: Dict[str, Dict[str, Any]] = {}
    for p in cc.iter_files(root):
        rel = cc.relposix(p, root)
        routed = route_path(rel, label)
        try:
            st = p.stat()
        except OSError:
            continue
        out[routed] = {
            "source": label,
            "abs": str(p),
            "original_rel": rel,
            "sha256": cc.sha256_file(p),
            "bytes": st.st_size,
            "mtime": int(st.st_mtime),
            "governance": p.name in cc.GOVERNANCE_FILENAMES,
        }
    return out


# --------------------------------------------------------------------------- #
# Classificazione dell'unione
# --------------------------------------------------------------------------- #
def classify(maps: List[Dict[str, Dict[str, Any]]]) -> Dict[str, Any]:
    all_paths = sorted({rel for m in maps for rel in m})
    merged: List[Dict[str, Any]] = []      # voci da scrivere senza conflitto
    conflicts: List[Dict[str, Any]] = []
    lower_seen: Dict[str, List[str]] = {}
    hash_index: Dict[str, List[Tuple[str, str]]] = {}  # sha → [(path, source)]

    for rel in all_paths:
        variants = [m[rel] for m in maps if rel in m]
        lower_seen.setdefault(rel.lower(), []).append(rel)
        for v in variants:
            hash_index.setdefault(v["sha256"], []).append((rel, v["source"]))
        hashes = {v["sha256"] for v in variants}
        if len(variants) == 1 or len(hashes) == 1:
            chosen = variants[0]
            merged.append({"path": rel, "sources": [v["source"] for v in variants],
                           "sha256": chosen["sha256"], "bytes": chosen["bytes"],
                           "abs": chosen["abs"],
                           "governance": chosen["governance"]})
        else:
            conflicts.append({
                "path": rel,
                "governance": any(v["governance"] for v in variants),
                "variants": [{"source": v["source"], "sha256": v["sha256"],
                              "bytes": v["bytes"], "mtime": v["mtime"],
                              "abs": v["abs"]} for v in variants],
            })

    case_collisions = sorted([paths for paths in lower_seen.values() if len(paths) > 1])
    duplicates = sorted([
        {"sha256": h, "occurrences": [{"path": p, "source": s} for p, s in locs]}
        for h, locs in hash_index.items()
        if len({p for p, _ in locs}) > 1
    ], key=lambda d: d["sha256"])
    return {"merged": merged, "conflicts": conflicts,
            "case_collisions": case_collisions, "duplicates": duplicates}


# --------------------------------------------------------------------------- #
# Risoluzioni
# --------------------------------------------------------------------------- #
def load_resolutions(path: Optional[str]) -> Dict[str, Dict[str, Any]]:
    if not path:
        return {}
    data = cc.load_json(Path(path))
    if not isinstance(data, dict) or data.get("schema") != RESOLUTIONS_SCHEMA:
        raise ValueError(f"file di risoluzioni: atteso schema {RESOLUTIONS_SCHEMA}")
    out: Dict[str, Dict[str, Any]] = {}
    for i, r in enumerate(data.get("resolutions") or []):
        if not isinstance(r, dict) or not r.get("path"):
            raise ValueError(f"resolutions[{i}]: voce malformata")
        action = r.get("action")
        if action not in ("take", "keep-all", "skip"):
            raise ValueError(f"resolutions[{i}].action: {action!r} non ammessa "
                             "(take | keep-all | skip)")
        if action == "take" and not r.get("source"):
            raise ValueError(f"resolutions[{i}]: 'take' richiede 'source' (etichetta)")
        out[r["path"]] = r
    return out


def variant_dest(rel: str, source: str) -> str:
    """Nome della variante conservata con keep-all: etichetta prima dell'estensione."""
    p = Path(rel)
    return str(p.with_name(f"{p.stem}.__{source}{p.suffix}")).replace("\\", "/")


def resolve_conflicts(conflicts: List[Dict[str, Any]], strategy: str,
                      resolutions: Dict[str, Dict[str, Any]],
                      order: List[str]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
    """
    Applica strategia/risoluzioni. Ritorna (scritture, esiti, scoperti).
    Ogni scrittura: {path, abs, sha256, bytes, sources, resolution}.
    """
    writes: List[Dict[str, Any]] = []
    outcomes: List[Dict[str, Any]] = []
    uncovered: List[str] = []
    for c in conflicts:
        rel = c["path"]
        if strategy == "manual":
            r = resolutions.get(rel)
            if r is None:
                uncovered.append(rel)
                continue
            if r["action"] == "skip":
                outcomes.append({"path": rel, "resolution": "skip"})
                continue
            if r["action"] == "keep-all":
                for v in c["variants"]:
                    dest = variant_dest(rel, v["source"])
                    writes.append({"path": dest, "abs": v["abs"], "sha256": v["sha256"],
                                   "bytes": v["bytes"], "sources": [v["source"]],
                                   "resolution": "keep-all"})
                outcomes.append({"path": rel, "resolution": "keep-all",
                                 "kept": len(c["variants"])})
                continue
            # take
            src = r["source"]
            match = [v for v in c["variants"] if v["source"] == src]
            if not match:
                raise ValueError(f"risoluzione per {rel}: sorgente {src!r} non presente "
                                 f"fra le varianti ({[v['source'] for v in c['variants']]})")
            v = match[0]
            writes.append({"path": rel, "abs": v["abs"], "sha256": v["sha256"],
                           "bytes": v["bytes"], "sources": [v["source"]],
                           "resolution": f"take:{src}"})
            outcomes.append({"path": rel, "resolution": f"take:{src}"})
        elif strategy == "newest":
            v = max(c["variants"], key=lambda x: x["mtime"])
            writes.append({"path": rel, "abs": v["abs"], "sha256": v["sha256"],
                           "bytes": v["bytes"], "sources": [v["source"]],
                           "resolution": f"newest:{v['source']}"})
            outcomes.append({"path": rel, "resolution": f"newest:{v['source']}"})
        else:  # priority
            by_order = sorted(c["variants"], key=lambda x: order.index(x["source"]))
            v = by_order[0]
            writes.append({"path": rel, "abs": v["abs"], "sha256": v["sha256"],
                           "bytes": v["bytes"], "sources": [v["source"]],
                           "resolution": f"priority:{v['source']}"})
            outcomes.append({"path": rel, "resolution": f"priority:{v['source']}"})
    return writes, outcomes, uncovered


# --------------------------------------------------------------------------- #
# Rese
# --------------------------------------------------------------------------- #
def conflicts_payload(cls: Dict[str, Any], labels: List[str],
                      notes: List[str]) -> Dict[str, Any]:
    return {
        "schema": CONFLICTS_SCHEMA,
        "generated_utc": cc.now_utc_iso(),
        "sources": labels,
        "conflict_count": len(cls["conflicts"]),
        "conflicts": [
            {k: c[k] for k in ("path", "governance")} |
            {"variants": [{kk: v[kk] for kk in ("source", "sha256", "bytes", "mtime")}
                          for v in c["variants"]]}
            for c in cls["conflicts"]
        ],
        "ambiguities": {
            "case_collisions": cls["case_collisions"],
            "not_mergeable": notes,
            "duplicate_content": cls["duplicates"][:200],
        },
    }


def render_report(target: Path, labels: List[str], cls: Dict[str, Any],
                  outcomes: List[Dict[str, Any]], written: int,
                  archived: List[str], deleted: List[str],
                  notes: List[str], applied: bool) -> str:
    L = [f"# Rapporto di merge — {target.name}", ""]
    L.append(f"- Eseguito: {cc.now_local_iso()}")
    L.append(f"- Destinazione: `{target}`")
    L.append(f"- Sorgenti ({len(labels)}): " + ", ".join(f"`{s}`" for s in labels))
    L.append(f"- Modalita': {'APPLICATO' if applied else 'PROVA A SECCO'}")
    L.append("")
    L.append("## Unione")
    L.append("")
    L.append(f"- Voci senza conflitto: {len(cls['merged'])}")
    shared = [m for m in cls["merged"] if len(m["sources"]) > 1]
    L.append(f"  - di cui condivise identiche fra piu' sorgenti: {len(shared)}")
    L.append(f"- Conflitti: {len(cls['conflicts'])}")
    gov = [c for c in cls["conflicts"] if c["governance"]]
    if gov:
        L.append(f"  - SUI FILE DI GOVERNO: {len(gov)} — la sintesi del governo "
                 f"unificato spetta a Claude in sessione")
    L.append(f"- File scritti: {written}" if applied else "- Nessuna scrittura (dry-run)")
    L.append("")
    if outcomes:
        L.append("## Esiti dei conflitti")
        L.append("")
        L.append("| Percorso | Esito |")
        L.append("| --- | --- |")
        for o in outcomes:
            L.append(f"| `{o['path']}` | {o['resolution']} |")
        L.append("")
    L.append("## Ambiguita'")
    L.append("")
    if cls["case_collisions"]:
        L.append("### Collisioni di sole maiuscole/minuscole (pericolose su Windows)")
        for group in cls["case_collisions"]:
            L.append(f"- {' / '.join('`' + p + '`' for p in group)}")
        L.append("")
    if notes:
        L.append("### Non fondibili")
        for n in notes:
            L.append(f"- {n}")
        L.append("")
    if cls["duplicates"]:
        L.append(f"### Contenuti identici sotto percorsi diversi ({len(cls['duplicates'])})")
        for d in cls["duplicates"][:30]:
            occ = ", ".join(f"`{o['path']}` ({o['source']})" for o in d["occurrences"][:4])
            L.append(f"- `{d['sha256'][:12]}`: {occ}")
        L.append("")
    if not (cls["case_collisions"] or notes or cls["duplicates"]):
        L.append("Nessuna ambiguita' rilevata.")
        L.append("")
    if archived:
        L.append("## Sorgenti archiviate (merge-archive/)")
        L.append("")
        for a in archived:
            L.append(f"- `{a}`")
        L.append("")
    if deleted:
        L.append("## Sorgenti eliminate (dopo archiviazione in capsula)")
        L.append("")
        for d in deleted:
            L.append(f"- `{d}`")
        L.append("")
    L.append("## Compiti rimessi alla sessione")
    L.append("")
    L.append("- Sintesi del governo unificato (BRIEF/CLAUDE.md unici) a partire "
             "dalle varianti per sorgente.")
    L.append("- Consolidamento della conoscenza dalle conversazioni in "
             "`components/conversation/<sorgente>/`.")
    L.append("- Valutazione dei duplicati segnalati e delle collisioni di case.")
    L.append("")
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Scritture e archivio
# --------------------------------------------------------------------------- #
def copy_writes(target: Path, entries: List[Dict[str, Any]]) -> int:
    written = 0
    for e in entries:
        dest = target / e["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(e["abs"], dest)
        if cc.sha256_file(dest) != e["sha256"]:
            raise RuntimeError(f"verifica hash fallita dopo copia: {e['path']}")
        written += 1
    return written


def archive_source(src_dir: Path, label: str, archive_dir: Path) -> Path:
    """Sigilla la sorgente in una capsula dentro merge-archive/."""
    archive_dir.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = capture.main(["--project", str(src_dir), "--out", str(archive_dir),
                           "--profile", "backup-completo", "--name", label])
    if rc != 0:
        raise RuntimeError(f"archiviazione di {src_dir} fallita (exit {rc})")
    zip_path = Path(buf.getvalue().strip().splitlines()[-1])
    if not zip_path.is_file():
        raise RuntimeError(f"capsula d'archivio non trovata per {src_dir}")
    return zip_path


def _is_within(child: Path, parent: Path) -> bool:
    """True se child e' uguale o contenuto in parent (portabile Windows/POSIX)."""
    try:
        return child.is_relative_to(parent)
    except (AttributeError, ValueError):
        # Fallback per Python < 3.9 (simmetria con is_relative_to)
        try:
            child.relative_to(parent)
            return True
        except ValueError:
            return False


def safety_checks(sources: List[Path], target: Path) -> Optional[str]:
    t = target.resolve()
    for s in sources:
        s = s.resolve()
        if s == t:
            return f"la destinazione coincide con la sorgente {s}"
        if _is_within(t, s):
            return f"la destinazione e' dentro la sorgente {s}"
        if _is_within(s, t):
            return f"la sorgente {s} e' dentro la destinazione"
    return None


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if not (2 <= len(args.source) <= 3):
        print("[errore] servono 2 o 3 sorgenti (--source).", file=sys.stderr)
        return 2
    target = Path(args.target).resolve()
    if target.exists() and any(target.iterdir()):
        print(f"[errore] la destinazione esiste e non e' vuota: {target}", file=sys.stderr)
        return 2

    raw_sources = [Path(s).resolve() for s in args.source]
    for s in raw_sources:
        if not s.exists():
            print(f"[errore] sorgente inesistente: {s}", file=sys.stderr)
            return 2
    guard = safety_checks([p for p in raw_sources if p.is_dir()], target)
    if guard:
        print(f"[errore] guardia di sicurezza: {guard}", file=sys.stderr)
        return 2

    try:
        resolutions = load_resolutions(args.resolve)
    except ValueError as e:
        print(f"[errore] {e}", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="pc-merge-") as tmp:
        tmp_root = Path(tmp)
        print(f"[1/5] Preparazione sorgenti ({len(raw_sources)})", file=sys.stderr)
        dirs: List[Path] = []
        labels: List[str] = []
        notes: List[str] = []
        try:
            for i, raw in enumerate(args.source, start=1):
                d, label, n = materialize_source(i, raw, tmp_root)
                dirs.append(d)
                labels.append(label)
                notes.extend(n)
                print(f"      {label}: {raw}", file=sys.stderr)
        except ValueError as e:
            print(f"[errore] {e}", file=sys.stderr)
            return 2

        print("[2/5] Scansione e classificazione", file=sys.stderr)
        maps = [scan_source(d, lab) for d, lab in zip(dirs, labels)]
        cls = classify(maps)
        print(f"      voci: {len(cls['merged'])} senza conflitto | "
              f"{len(cls['conflicts'])} conflitti | "
              f"{len(cls['case_collisions'])} collisioni di case", file=sys.stderr)

        if not args.apply:
            payload = conflicts_payload(cls, labels, notes)
            if args.plan_out:
                cc.dump_json(payload, Path(args.plan_out))
                print(f"[ok] conflitti salvati: {args.plan_out}", file=sys.stderr)
            report = render_report(target, labels, cls, [], 0, [], [], notes, False)
            sys.stdout.write(report)
            if cls["conflicts"] and args.strategy == "manual" and not resolutions:
                print("[nota] conflitti presenti: costruire merge-resolutions.json "
                      "e rieseguire con --apply.", file=sys.stderr)
            return 0

        print("[3/5] Risoluzione conflitti", file=sys.stderr)
        try:
            writes_c, outcomes, uncovered = resolve_conflicts(
                cls["conflicts"], args.strategy, resolutions, labels)
        except ValueError as e:
            print(f"[errore] {e}", file=sys.stderr)
            return 2
        if uncovered:
            print(f"[errore] {len(uncovered)} conflitti senza risoluzione "
                  f"(strategy manual): nessuna scrittura eseguita.", file=sys.stderr)
            for rel in uncovered[:20]:
                print(f"  - {rel}", file=sys.stderr)
            return 1

        print("[4/5] Scrittura del progetto unito", file=sys.stderr)
        target.mkdir(parents=True, exist_ok=True)
        plain = [{"path": m["path"], "abs": m["abs"], "sha256": m["sha256"],
                  "bytes": m["bytes"], "sources": m["sources"],
                  "resolution": "union"} for m in cls["merged"]]
        written = copy_writes(target, plain + writes_c)
        print(f"      scritti {written} file (hash verificati)", file=sys.stderr)

        archived: List[str] = []
        deleted: List[str] = []
        need_archive = args.delete_sources or args.archive_sources
        if need_archive:
            print("[5/5] Archiviazione sorgenti in capsule", file=sys.stderr)
            archive_dir = target / "merge-archive"
            for raw, d, lab in zip(raw_sources, dirs, labels):
                src_for_capsule = raw if raw.is_dir() else d
                z = archive_source(src_for_capsule, lab, archive_dir)
                archived.append(z.name)
                print(f"      {lab} → {z.name}", file=sys.stderr)
            if args.delete_sources:
                for raw in raw_sources:
                    if raw.is_dir():
                        shutil.rmtree(raw)
                    else:
                        raw.unlink()
                        side = raw.with_name(raw.name + ".sha256")
                        if side.is_file():
                            side.unlink()
                    deleted.append(str(raw))
                    print(f"      eliminata: {raw}", file=sys.stderr)
        else:
            print("[5/5] Sorgenti conservate (default)", file=sys.stderr)

        provenance = {
            "schema": "project-capsule-merge-provenance/1.0",
            "generated_utc": cc.now_utc_iso(),
            "sources": labels,
            "files": [{"path": e["path"], "sha256": e["sha256"],
                       "sources": e["sources"], "resolution": e["resolution"]}
                      for e in plain + writes_c],
        }
        cc.dump_json(provenance, target / "merge-provenance.json")
        cc.dump_json(conflicts_payload(cls, labels, notes),
                     target / "merge-conflicts.json")
        report = render_report(target, labels, cls, outcomes, written,
                               archived, deleted, notes, True)
        (target / "MERGE_REPORT.md").write_text(report, encoding="utf-8")
        print(f"[ok] merge completato: {target}", file=sys.stderr)
        print(str(target))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
