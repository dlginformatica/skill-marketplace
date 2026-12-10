#!/usr/bin/env python3
import argparse, hashlib, json, os, shutil, sqlite3
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


parser = argparse.ArgumentParser(description="Ripristina uno snapshot del database editoriale senza perdere lo stato corrente")
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--snapshot", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--backup-dir", type=Path)
args = parser.parse_args()
if not args.db.is_file() or not args.snapshot.is_file():
    raise SystemExit("Database o snapshot inesistente")
with sqlite3.connect(args.snapshot) as conn:
    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    exists = conn.execute("SELECT 1 FROM publications WHERE id=?", (args.publication_id,)).fetchone()
if integrity != "ok" or not exists:
    raise SystemExit("Snapshot non integro o pubblicazione assente")
backup_dir = args.backup_dir or args.db.parent / "rollback-backups"
backup_dir.mkdir(parents=True, exist_ok=True)
timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
backup = backup_dir / f"{args.publication_id}-pre-rollback-{timestamp}.db"
shutil.copy2(args.db, backup)
temporary = args.db.with_suffix(args.db.suffix + ".rollback.tmp")
shutil.copy2(args.snapshot, temporary)
os.replace(temporary, args.db)
print(json.dumps({
    "status": "restored",
    "publication_id": args.publication_id,
    "snapshot": str(args.snapshot),
    "snapshot_sha256": sha256(args.snapshot),
    "pre_rollback_backup": str(backup),
    "pre_rollback_sha256": sha256(backup),
}, ensure_ascii=False))
