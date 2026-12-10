#!/usr/bin/env python3
"""Verifica copertura e integrità del volume unico assemblato."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit volume unico")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--base-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()
    config, catalog = load(args.config), load(args.catalog)
    base = args.base_dir.resolve()
    output = (base / config["output_markdown"]).resolve()
    manifest_path = (base / config["assembly_manifest"]).resolve()
    errors: list[str] = []
    if not output.is_file(): errors.append("Volume Markdown mancante")
    if not manifest_path.is_file(): errors.append("Manifest assemblaggio mancante")
    manifest = load(manifest_path) if manifest_path.is_file() else {"sections":[]}
    text = output.read_text(encoding="utf-8") if output.is_file() else ""
    active = {item["id"] for item in catalog.get("vehicles", []) if item.get("publication_status") == "published" and item.get("lifecycle_status", "active") == "active"}
    vehicle_coverage = {vehicle_id for item in config.get("vehicle_sections", []) for vehicle_id in [item.get("vehicle_id")] if vehicle_id}
    if vehicle_coverage != active: errors.append(f"Copertura veicoli incompleta: attivi={sorted(active)}; volume={sorted(vehicle_coverage)}")
    required = [item for key in ("common_sections","vehicle_sections","appendices","comparisons") for item in config.get(key, []) if item.get("required", True)]
    markers = re.findall(r"<!-- atlas-section:([^ ]+) kind:[^ ]+ -->", text)
    markers += re.findall(r"<!--\s*atlas:id=([a-z0-9._-]+)\s*-->", text, re.I)
    markers += re.findall(r"#metadata\(\"([^\"]+)\"\)\s*<atlas-[^>]+>", text)
    if len(markers) != len(set(markers)): errors.append("Marker/metadata sezione duplicati")
    marker_ids = set(markers)
    for item in required:
        if item["id"] not in marker_ids: errors.append(f"Sezione obbligatoria assente: {item['id']}")
    section_manifest = {item["id"]: item for item in manifest.get("sections", [])}
    for item in required:
        source = (base / item["path"]).resolve()
        recorded = section_manifest.get(item["id"])
        if not source.is_file(): errors.append(f"Sorgente mancante: {item['path']}")
        elif not recorded or recorded.get("sha256") != digest(source): errors.append(f"Hash sorgente non coerente: {item['id']}")
    if output.is_file() and manifest.get("output_sha256") != digest(output): errors.append("Hash output non coerente")
    status = "VERDE" if not errors else "ROSSO"
    assembled_required = len({item["id"] for item in required} & marker_ids)
    payload = {"overall":status,"active_vehicles":sorted(active),"required_sections":len(required),"assembled_sections":assembled_required,"errors":errors}
    args.json_report.parent.mkdir(parents=True, exist_ok=True)
    args.json_report.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(f"# Gate volume unico\n\n**Esito: {status}**\n\n| Metrica | Valore |\n|---|---:|\n| Veicoli attivi | {len(active)} |\n| Sezioni obbligatorie | {len(required)} |\n| Sezioni assemblate | {len(markers)} |\n\n## Rilievi\n\n" + ("\n".join(f"- {error}" for error in errors) if errors else "Nessuno.") + "\n",encoding="utf-8")
    print(f"{status} — {len(active)} veicoli — {assembled_required} sezioni")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
