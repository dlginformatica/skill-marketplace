#!/usr/bin/env python3
import argparse, json
from pathlib import Path
from editorial_database import render

parser = argparse.ArgumentParser(description="Renderizza database editoriale, indici e cross-reference")
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--metadata", type=Path)
parser.add_argument("--without-indexes", action="store_true")
args = parser.parse_args()
text, metadata = render(args.publication_id, args.db, not args.without_indexes)
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(text, encoding="utf-8")
if args.metadata:
    args.metadata.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(metadata, ensure_ascii=False))
