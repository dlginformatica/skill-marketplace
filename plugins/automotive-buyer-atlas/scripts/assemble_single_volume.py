#!/usr/bin/env python3
"""Assembla un volume Markdown unico senza modificare i sorgenti."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editorial_database import initialize, render, sync_publication


REFERENCE_RE = re.compile(r"^\s*\[([^\]]+)\]:\s*(.+?)\s*$")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def demote_and_extract(text: str) -> tuple[str, dict[str, str]]:
    body: list[str] = []
    references: dict[str, str] = {}
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            body.append(line)
            continue
        if not fenced:
            match = REFERENCE_RE.match(line)
            if match:
                references[match.group(1)] = match.group(2)
                continue
            if line.startswith("#"):
                line = "#" + line
        body.append(line)
    return "\n".join(body).strip(), references


def main() -> int:
    parser = argparse.ArgumentParser(description="Assembla volume unico Automotive Buyer Atlas")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--base-dir", type=Path, required=True)
    parser.add_argument("--editorial-db", type=Path)
    parser.add_argument("--editorial-schema", type=Path)
    parser.add_argument("--publication-id")
    parser.add_argument("--index-terms", type=Path)
    args = parser.parse_args()
    config, catalog = load(args.config), load(args.catalog)
    base = args.base_dir.resolve()
    if config.get("mode") != "single-volume":
        print("ERRORE: mode deve essere single-volume", file=sys.stderr)
        return 2
    active = [item["id"] for item in catalog.get("vehicles", []) if item.get("publication_status") == "published" and item.get("lifecycle_status", "active") == "active"]
    if set(config.get("vehicle_order", [])) != set(active):
        print(f"ERRORE: vehicle_order non coincide con catalogo attivo: {active}", file=sys.stderr)
        return 2
    groups = [("common", config.get("common_sections", [])), ("vehicle", config.get("vehicle_sections", [])), ("appendix", config.get("appendices", [])), ("comparison", config.get("comparisons", []))]
    sections = [(kind, item) for kind, items in groups for item in items]
    identifiers = [item.get("id") for _, item in sections]
    if len(identifiers) != len(set(identifiers)) or any(not identifier for identifier in identifiers):
        print("ERRORE: ID sezione mancanti o duplicati", file=sys.stderr)
        return 2
    errors: list[str] = []
    references: dict[str, str] = {}
    parts = [f"<!-- atlas:id=volume-root -->\n# {config.get('title', 'Automotive Buyer Atlas')}\n", "## Indice provvisorio\n"]
    for _, item in sections:
        parts.append(f"- [{item['title']}](#{item['id']})")
    parts.append("")
    input_manifest = []
    for kind, item in sections:
        path = (base / item["path"]).resolve()
        if not path.is_file():
            if item.get("required", True):
                errors.append(f"File mancante: {item['path']}")
            continue
        body, local_references = demote_and_extract(path.read_text(encoding="utf-8"))
        for label, destination in local_references.items():
            if label in references and references[label] != destination:
                errors.append(f"Citazione [{label}] conflittuale")
            else:
                references[label] = destination
        parts.extend([f"<!-- atlas:id={item['id']} -->", f"## {item['title']}", "", body, ""])
        input_manifest.append({"id":item["id"],"kind":kind,"path":item["path"],"sha256":sha256(path),"bytes":path.stat().st_size,"vehicle_ids":item.get("vehicle_ids") or ([item["vehicle_id"]] if item.get("vehicle_id") else [])})
    if errors:
        print("ERRORE: " + "; ".join(errors), file=sys.stderr)
        return 1
    if references:
        parts.extend(["<!-- atlas:id=references -->", "## Riferimenti", ""])
        parts.extend(f"[{label}]: {destination}" for label, destination in sorted(references.items()))
    output = (base / config["output_markdown"]).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.write_text("\n".join(parts).strip() + "\n", encoding="utf-8")
    os.replace(temporary, output)
    manifest_path = (base / config["assembly_manifest"]).resolve()
    manifest = {"schema_version":1,"mode":"single-volume","output":config["output_markdown"],"output_sha256":sha256(output),"active_vehicle_ids":active,"sections":input_manifest,"references":len(references)}
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    if args.editorial_db:
        if not args.editorial_schema or not args.publication_id:
            print("ERRORE: --editorial-schema e --publication-id sono obbligatori con --editorial-db", file=sys.stderr)
            return 2
        initialize(args.editorial_db, args.editorial_schema)
        sync_publication(args.editorial_db, args.publication_id, config.get("title", "Automotive Buyer Atlas"), "single_volume", [output], args.index_terms)
        rendered, editorial_meta = render(args.publication_id, args.editorial_db)
        temporary.write_text(rendered, encoding="utf-8")
        os.replace(temporary, output)
        manifest["editorial_database"] = str(args.editorial_db)
        manifest["editorial"] = editorial_meta
        manifest["output_sha256"] = sha256(output)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"VOLUME_UNICO — {len(input_manifest)} sezioni — {len(active)} veicoli")
    return 0


if __name__ == "__main__":
    sys.exit(main())
