#!/usr/bin/env python3
"""Aggiunge, archivia o ripristina un veicolo con snapshot e rollback automatico."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from audit_catalog_integrity import audit


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def unique_append(items: list, value: str) -> None:
    if value not in items:
        items.append(value)


def remove_value(items: list, value: str) -> None:
    while value in items:
        items.remove(value)


def scaffold(payload: dict, kind: str, vehicle: dict) -> None:
    vehicle_id = vehicle["id"]
    if "vehicle_index" in payload:
        unique_append(payload["vehicle_index"], vehicle_id)
    if kind == "vehicle_index_and_records":
        records = payload.setdefault("vehicles", [])
        if not any(item.get("vehicle_id") == vehicle_id for item in records):
            if "pros" in (records[0] if records else {}):
                records.append({"vehicle_id": vehicle_id, "template_only": True, "pros": [], "cons": []})
            else:
                records.append({
                    "vehicle_id": vehicle_id,
                    "title": f"{vehicle.get('brand', '')} {vehicle.get('model', '')}".strip(),
                    "description": null_value(),
                    "average_price": {"value": None, "currency": "EUR", "territory": vehicle.get("market"), "as_of": None, "sample_size": 0, "minimum": None, "maximum": None, "median": None, "source_ids": []},
                    "photo_ids": [], "pros_cons_ref": vehicle_id, "buyer_summary": None, "ready": False,
                })
    elif kind == "simulator_coverage":
        for key in ("publication_vehicle_ids", "financial_simulator_vehicle_ids", "usage_simulator_vehicle_ids"):
            unique_append(payload.setdefault(key, []), vehicle_id)
        remove_value(payload.setdefault("archived_vehicle_ids", []), vehicle_id)
    elif kind == "photo_manifest":
        if not any(item.get("key") == vehicle_id for item in payload.setdefault("vehicles", [])):
            payload["vehicles"].append({
                "key": vehicle_id,
                "brand": vehicle.get("brand"),
                "model": vehicle.get("model"),
                "model_year": vehicle.get("model_year"),
                "market": vehicle.get("market"),
                "has_third_row": False,
                "images": [],
            })


def null_value() -> None:
    return None


def update_dependency(payload: dict, kind: str, operation: str, vehicle: dict) -> None:
    vehicle_id = vehicle["id"]
    if operation in {"add", "restore"}:
        scaffold(payload, kind, vehicle)
    elif operation == "archive" and kind == "simulator_coverage":
        for key in ("publication_vehicle_ids", "financial_simulator_vehicle_ids", "usage_simulator_vehicle_ids"):
            remove_value(payload.setdefault(key, []), vehicle_id)
        unique_append(payload.setdefault("archived_vehicle_ids", []), vehicle_id)


def main() -> int:
    parser = argparse.ArgumentParser(description="Transazione catalogo veicoli")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--operation", choices=["add", "archive", "restore"], required=True)
    parser.add_argument("--vehicle-file", type=Path)
    parser.add_argument("--vehicle-id")
    parser.add_argument("--journal", type=Path, required=True)
    args = parser.parse_args()

    workspace = args.workspace.resolve()
    catalog_path = args.catalog.resolve()
    registry_path = args.registry.resolve()
    registry = load(registry_path)
    dependency_paths = [(workspace / item["path"]).resolve() for item in registry.get("dependencies", [])]
    involved = [catalog_path, *dependency_paths]
    missing = [str(path) for path in involved if not path.is_file()]
    if missing:
        print(f"ERRORE: file mancanti: {missing}", file=sys.stderr)
        return 2

    transaction_id = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}"
    snapshot_dir = workspace / ".catalog-snapshots" / transaction_id
    snapshot_dir.mkdir(parents=True, exist_ok=False)
    before_hashes = {}
    for path in involved:
        relative = path.relative_to(workspace)
        target = snapshot_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        before_hashes[str(relative)] = sha256(path)

    catalog = load(catalog_path)
    vehicles = catalog.setdefault("vehicles", [])
    if args.operation == "add":
        if not args.vehicle_file:
            print("ERRORE: --vehicle-file obbligatorio per add", file=sys.stderr)
            return 2
        raw = load(args.vehicle_file)
        vehicle = raw.get("vehicle", raw)
        if not vehicle.get("id") or any(item.get("id") == vehicle["id"] for item in vehicles):
            print("ERRORE: ID veicolo mancante o già esistente", file=sys.stderr)
            return 2
        vehicle["lifecycle_status"] = "active"
        vehicle.setdefault("publication_status", "published")
        vehicles.append(vehicle)
    else:
        vehicle = next((item for item in vehicles if item.get("id") == args.vehicle_id), None)
        if not vehicle:
            print("ERRORE: vehicle_id non trovato", file=sys.stderr)
            return 2
        vehicle["lifecycle_status"] = "archived" if args.operation == "archive" else "active"
    catalog["revision"] = int(catalog.get("revision", catalog.get("version", 0))) + 1
    atomic_json(catalog_path, catalog)

    for dependency, path in zip(registry.get("dependencies", []), dependency_paths):
        payload = load(path)
        update_dependency(payload, dependency.get("kind", "vehicle_index"), args.operation, vehicle)
        atomic_json(path, payload)

    result = audit(workspace, catalog_path, registry_path)
    committed = result["overall"] == "VERDE"
    if not committed:
        for path in involved:
            relative = path.relative_to(workspace)
            shutil.copy2(snapshot_dir / relative, path)
    after_hashes = {str(path.relative_to(workspace)): sha256(path) for path in involved}
    entry = {
        "transaction_id": transaction_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "operation": args.operation,
        "vehicle_id": vehicle["id"],
        "catalog_revision": catalog.get("revision"),
        "snapshot_dir": str(snapshot_dir.relative_to(workspace)),
        "before_sha256": before_hashes,
        "after_sha256": after_hashes,
        "integrity": result,
        "status": "committed" if committed else "rolled_back",
    }
    args.journal.parent.mkdir(parents=True, exist_ok=True)
    with args.journal.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"{entry['status'].upper()} — {args.operation} {vehicle['id']} — rev {catalog.get('revision')}")
    return 0 if committed else 1


if __name__ == "__main__":
    sys.exit(main())
