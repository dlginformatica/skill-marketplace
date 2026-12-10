#!/usr/bin/env python3
import argparse, hashlib, json, sqlite3, subprocess, uuid
from datetime import datetime, timezone
from pathlib import Path

parser = argparse.ArgumentParser(description="Estrae la page-map Typst da metadata atlas-* e la salva nel database")
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--typst-entry", type=Path, required=True)
parser.add_argument("--pdf", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--status", choices=["draft", "stable"], default="stable")
args = parser.parse_args()
expression = 'query(metadata).map(it => (label: str(it.label), value: str(it.value), page: it.location().page()))'
command = ["typst", "eval", expression, "--in", str(args.typst_entry), "--format", "json", "--root", str(args.typst_entry.parent)]
payload = json.loads(subprocess.check_output(command, text=True))
entries = {}
for item in payload:
    label = item.get("label", "")
    if label.startswith("<atlas-") and label.endswith(">"):
        entries[item["value"]] = int(item["page"])
    elif label.startswith("atlas-"):
        entries[item["value"]] = int(item["page"])
if not entries:
    raise SystemExit("Nessun metadata atlas-* trovato nel documento Typst")
source_hash = hashlib.sha256(args.typst_entry.read_bytes()).hexdigest()
created = datetime.now(timezone.utc).isoformat()
build_id = f"build-{uuid.uuid4().hex[:12]}"
conn = sqlite3.connect(args.db)
conn.execute("PRAGMA foreign_keys = ON")
revision_row = conn.execute("SELECT revision FROM publications WHERE id=?", (args.publication_id,)).fetchone()
if not revision_row:
    raise SystemExit("Pubblicazione inesistente")
conn.execute("INSERT INTO builds(id,publication_id,publication_revision,source_sha256,typst_entry,pdf_path,pass_number,status,created_at) VALUES(?,?,?,?,?,?,?,?,?)", (build_id,args.publication_id,revision_row[0],source_hash,str(args.typst_entry),str(args.pdf),2,args.status,created))
valid_ids = {row[0] for row in conn.execute("SELECT id FROM nodes WHERE publication_id=? AND status='active'", (args.publication_id,))}
unknown = sorted(set(entries) - valid_ids)
if unknown:
    raise SystemExit(f"Metadata con ID sconosciuti: {unknown}")
for node_id, page in entries.items():
    conn.execute("INSERT INTO page_map(build_id,node_id,page_number) VALUES(?,?,?)", (build_id,node_id,page))
conn.commit(); conn.close()
output = {"build_id": build_id, "publication_id": args.publication_id, "entries": entries, "status": args.status, "created_at": created}
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"build_id": build_id, "entries": len(entries), "status": args.status}))
