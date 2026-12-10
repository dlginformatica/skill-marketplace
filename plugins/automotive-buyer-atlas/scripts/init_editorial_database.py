#!/usr/bin/env python3
import argparse, json
from pathlib import Path
from editorial_database import initialize, sync_publication

parser = argparse.ArgumentParser(description="Inizializza e popola il database editoriale")
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--schema", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--title", required=True)
parser.add_argument("--output-mode", choices=["single_volume", "separate_volumes", "both"], default="single_volume")
parser.add_argument("--publication-type", default="Buyer Atlas")
parser.add_argument("--volume-title")
parser.add_argument("--revision-label", default="Rev.")
parser.add_argument("--source", type=Path, action="append", required=True)
parser.add_argument("--index-terms", type=Path)
args = parser.parse_args()
initialize(args.db, args.schema)
print(json.dumps(sync_publication(args.db, args.publication_id, args.title, args.output_mode, args.source, args.index_terms, args.publication_type, args.volume_title, args.revision_label), ensure_ascii=False, indent=2))
