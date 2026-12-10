#!/usr/bin/env python3
"""Verifica identità e riferimenti del catalogo e dei dataset dipendenti."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def collect_vehicle_ids(value: object) -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        if isinstance(value.get("vehicle_id"), str):
            found.append(value["vehicle_id"])
        for child in value.values():
            found.extend(collect_vehicle_ids(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(collect_vehicle_ids(child))
    return found


def audit(workspace: Path, catalog_path: Path, registry_path: Path) -> dict:
    errors: list[str] = []
    catalog = load(catalog_path)
    vehicles = catalog.get("vehicles", [])
    ids = [vehicle.get("id") for vehicle in vehicles]
    known = {vehicle_id for vehicle_id in ids if isinstance(vehicle_id, str)}
    if len(known) != len(ids):
        errors.append("ID catalogo mancanti o duplicati")
    active = {
        vehicle["id"]
        for vehicle in vehicles
        if vehicle.get("lifecycle_status", "active") == "active" and vehicle.get("publication_status") == "published"
    }
    registry = load(registry_path)
    dependency_results = []
    for dependency in registry.get("dependencies", []):
        relative = dependency["path"]
        path = (workspace / relative).resolve()
        if not path.is_file():
            errors.append(f"Dipendenza mancante: {relative}")
            continue
        payload = load(path)
        referenced = set(collect_vehicle_ids(payload))
        unknown = sorted(referenced - known)
        if unknown:
            errors.append(f"FK orfane in {relative}: {unknown}")
        index = set(payload.get("vehicle_index", []))
        if index:
            unknown_index = sorted(index - known)
            if unknown_index:
                errors.append(f"vehicle_index orfano in {relative}: {unknown_index}")
            missing_active = sorted(active - index)
            if missing_active:
                errors.append(f"Veicoli attivi mancanti da {relative}: {missing_active}")
        if dependency.get("kind") == "simulator_coverage":
            for key in ("publication_vehicle_ids", "financial_simulator_vehicle_ids", "usage_simulator_vehicle_ids"):
                values = set(payload.get(key, []))
                unknown_values = sorted(values - known)
                if unknown_values:
                    errors.append(f"ID sconosciuti in {relative}/{key}: {unknown_values}")
                missing = sorted(active - values)
                if missing:
                    errors.append(f"Veicoli attivi mancanti in {relative}/{key}: {missing}")
        if dependency.get("kind") == "photo_manifest":
            photo_ids = {item.get("key") for item in payload.get("vehicles", [])}
            missing = sorted(active - photo_ids)
            if missing:
                errors.append(f"Veicoli attivi senza scaffold foto: {missing}")
        dependency_results.append({"path": relative, "records": len(referenced), "unknown": unknown})
    return {
        "overall": "VERDE" if not errors else "ROSSO",
        "catalog_revision": catalog.get("revision", catalog.get("version")),
        "vehicle_count": len(known),
        "active_vehicle_count": len(active),
        "dependencies": dependency_results,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit integrità catalogo Automotive Buyer Atlas")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.workspace.resolve(), args.catalog.resolve(), args.registry.resolve())
    atomic_json(args.json_report, result)
    rows = "\n".join(f"| {item['path']} | {item['records']} | {len(item['unknown'])} |" for item in result["dependencies"])
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        f"# Audit integrità catalogo\n\n**Esito: {result['overall']}**\n\n| Dipendenza | Riferimenti | Orfani |\n|---|---:|---:|\n{rows}\n\n## Errori\n\n" +
        ("\n".join(f"- {error}" for error in result["errors"]) if result["errors"] else "Nessuno.") + "\n",
        encoding="utf-8",
    )
    print(f"{result['overall']} — {result['vehicle_count']} veicoli")
    return 0 if result["overall"] == "VERDE" else 1


if __name__ == "__main__":
    sys.exit(main())
