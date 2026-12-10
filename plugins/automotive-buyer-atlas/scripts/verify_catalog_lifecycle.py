#!/usr/bin/env python3
"""Verifica il round-trip add/archive/restore dal journal del catalogo."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from audit_catalog_integrity import audit


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def normalize(payload: dict, is_catalog: bool) -> dict:
    clone = json.loads(json.dumps(payload))
    if is_catalog:
        clone.pop("revision", None)
        clone.pop("version", None)
    return clone


def main() -> int:
    parser = argparse.ArgumentParser(description="Verifica ciclo catalogo senza perdita dati")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--journal", type=Path, required=True)
    parser.add_argument("--vehicle-id", required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    workspace = args.workspace.resolve()
    entries = [json.loads(line) for line in args.journal.read_text(encoding="utf-8").splitlines() if line.strip()]
    relevant = [entry for entry in entries if entry.get("vehicle_id") == args.vehicle_id]
    errors: list[str] = []
    sequence = [entry.get("operation") for entry in relevant]
    if sequence[-3:] != ["add", "archive", "restore"]:
        errors.append(f"Sequenza inattesa: {sequence}")
    if any(entry.get("status") != "committed" for entry in relevant[-3:]):
        errors.append("Una transazione non è committed")
    integrity = audit(workspace, args.catalog.resolve(), args.registry.resolve())
    if integrity["overall"] != "VERDE":
        errors.extend(integrity["errors"])

    catalog = load(args.catalog)
    vehicle = next((item for item in catalog.get("vehicles", []) if item.get("id") == args.vehicle_id), None)
    if not vehicle or vehicle.get("lifecycle_status") != "active":
        errors.append("Il veicolo non è attivo dopo restore")

    archive_entry = next((entry for entry in reversed(relevant) if entry.get("operation") == "archive"), None)
    if archive_entry:
        snapshot = workspace / archive_entry["snapshot_dir"]
        registry = load(args.registry)
        paths = [args.catalog.resolve(), *((workspace / item["path"]).resolve() for item in registry.get("dependencies", []))]
        for current in paths:
            relative = current.relative_to(workspace)
            before_archive = snapshot / relative
            if not before_archive.is_file():
                errors.append(f"Snapshot mancante: {relative}")
                continue
            if normalize(load(current), current == args.catalog.resolve()) != normalize(load(before_archive), current == args.catalog.resolve()):
                errors.append(f"Round-trip diverso dal pre-archive: {relative}")
    else:
        errors.append("Transazione archive assente")

    status = "VERDE" if not errors else "ROSSO"
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        f"# Verifica ciclo catalogo\n\n**Esito: {status}**\n\n"
        f"| Operazione | Stato | Revisione |\n|---|---:|---:|\n" +
        "\n".join(f"| {entry.get('operation')} | {entry.get('status')} | {entry.get('catalog_revision')} |" for entry in relevant[-3:]) +
        "\n\n## Rilievi\n\n" + ("\n".join(f"- {error}" for error in errors) if errors else "Nessuno; snapshot e dati dipendenti coincidono col pre-archive.") + "\n",
        encoding="utf-8",
    )
    print(f"{status} — {sequence[-3:]}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
