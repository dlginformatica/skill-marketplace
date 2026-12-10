#!/usr/bin/env python3
"""Hard gate per media, aftermarket, 10+10, buyer, confronto e slide."""

from __future__ import annotations

import argparse
import hashlib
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


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit moduli estesi Automotive Buyer Atlas")
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--media", type=Path, required=True)
    parser.add_argument("--aftermarket", type=Path, required=True)
    parser.add_argument("--pros-cons", type=Path, required=True)
    parser.add_argument("--buyer-profile", type=Path, required=True)
    parser.add_argument("--comparison", type=Path, required=True)
    parser.add_argument("--slides", type=Path, required=True)
    parser.add_argument("--photo-manifest", type=Path, required=True)
    parser.add_argument("--catalog-journal", type=Path, required=True)
    parser.add_argument("--base-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()

    catalog = load(args.catalog)
    active = {
        vehicle["id"]
        for vehicle in catalog.get("vehicles", [])
        if vehicle.get("publication_status") == "published" and vehicle.get("lifecycle_status", "active") == "active"
    }
    media = load(args.media)
    aftermarket = load(args.aftermarket)
    pros_cons = load(args.pros_cons)
    buyer = load(args.buyer_profile)
    comparison = load(args.comparison)
    slides = load(args.slides)
    photos = load(args.photo_manifest)
    errors: list[str] = []

    media_by_vehicle = {vehicle_id: [] for vehicle_id in active}
    for item in media.get("items", []):
        if item.get("vehicle_id") in media_by_vehicle:
            media_by_vehicle[item["vehicle_id"]].append(item)
        policy = item.get("download_policy")
        status = item.get("archive_status")
        if policy == "authorized" and status != "downloaded":
            errors.append(f"Media autorizzato non scaricato: {item.get('id')}")
        if status == "downloaded":
            path = (args.base_dir / str(item.get("local_path"))).resolve()
            if not path.is_file() or item.get("sha256") != file_sha256(path):
                errors.append(f"File media mancante/checksum errato: {item.get('id')}")
        if policy == "link_only" and status != "link_only":
            errors.append(f"Media link_only incoerente: {item.get('id')}")
    for vehicle_id, items in media_by_vehicle.items():
        kinds = {item.get("kind") for item in items}
        if not {"manual", "article", "video"}.issubset(kinds):
            errors.append(f"Copertura media incompleta per {vehicle_id}: {sorted(kinds)}")

    aftermarket_ids = {item.get("vehicle_id") for item in aftermarket.get("items", [])}
    for vehicle_id in active - aftermarket_ids:
        errors.append(f"Appendice aftermarket vuota per {vehicle_id}")
    for item in aftermarket.get("items", []):
        if item.get("recommendation_status") == "verified" and (not item.get("source_url") or item.get("evidence_grade") not in {"A", "B", "C"}):
            errors.append(f"Accessorio verificato senza prova sufficiente: {item.get('id')}")

    pros_map = {item.get("vehicle_id"): item for item in pros_cons.get("vehicles", [])}
    for vehicle_id in active:
        item = pros_map.get(vehicle_id, {})
        pros, cons = item.get("pros", []), item.get("cons", [])
        if len(pros) != 10 or len(cons) != 10:
            errors.append(f"{vehicle_id}: richiesti esattamente 10 pro e 10 contro")
        claims = [str(row.get("claim", "")).strip().lower() for row in [*pros, *cons]]
        if len(set(claims)) != len(claims) or any(not claim for claim in claims):
            errors.append(f"{vehicle_id}: pro/contro vuoti o duplicati")
        for row in [*pros, *cons]:
            if not row.get("evidence_ids") or not row.get("source_urls"):
                errors.append(f"{vehicle_id}: pro/contro senza evidenza {row.get('id')}")

    if buyer.get("completed") is not True:
        errors.append("Profilo buyer non completato")
    if sum(buyer.get("plane_weights", {}).values()) <= 0:
        errors.append("Pesi buyer assenti")
    results = comparison.get("results", [])
    if not results or {row.get("vehicle_id") for row in results} != active:
        errors.append("Confronto buyer non copre tutti i veicoli attivi")
    required_levels = {"screening", "matrix", "scenarios", "decision"}
    if not required_levels.issubset(set(comparison.get("levels_completed", []))):
        errors.append("Confronto multilivello incompleto")

    photo_records = {image.get("id") for vehicle in photos.get("vehicles", []) for image in vehicle.get("images", []) if image.get("visual_review", {}).get("status") == "pass"}
    slide_map = {item.get("vehicle_id"): item for item in slides.get("vehicles", [])}
    for vehicle_id in active:
        item = slide_map.get(vehicle_id, {})
        photo_ids = item.get("photo_ids", [])
        price = item.get("average_price", {})
        description_words = len(str(item.get("description") or "").split())
        if len(photo_ids) != 5 or len(set(photo_ids)) != 5 or any(photo_id not in photo_records for photo_id in photo_ids):
            errors.append(f"Slide {vehicle_id}: servono cinque foto verdi distinte")
        if description_words == 0 or description_words > 70:
            errors.append(f"Slide {vehicle_id}: descrizione richiesta tra 1 e 70 parole")
        if price.get("value") is None or not price.get("as_of") or int(price.get("sample_size", 0)) <= 0:
            errors.append(f"Slide {vehicle_id}: prezzo medio non documentato")
        if item.get("pros_cons_ref") != vehicle_id or vehicle_id not in pros_map:
            errors.append(f"Slide {vehicle_id}: collegamento 10 pro/10 contro assente o errato")
        if item.get("ready") is not True:
            errors.append(f"Slide {vehicle_id}: ready non confermato")

    if not args.catalog_journal.is_file():
        errors.append("Journal catalogo mancante")
    else:
        for line_number, line in enumerate(args.catalog_journal.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                errors.append(f"Journal catalogo riga {line_number}: JSON non valido")
                continue
            status = entry.get("status")
            snapshot = args.base_dir / str(entry.get("snapshot_dir", ""))
            if status not in {"committed", "rolled_back"}:
                errors.append(f"Journal {entry.get('transaction_id')}: stato non chiuso {status}")
            if not snapshot.is_dir():
                errors.append(f"Journal {entry.get('transaction_id')}: snapshot mancante")
            if status == "rolled_back" and entry.get("before_sha256") != entry.get("after_sha256"):
                errors.append(f"Journal {entry.get('transaction_id')}: rollback non ha ripristinato gli hash")

    payload = {"overall": "VERDE" if not errors else "ROSSO", "active_vehicle_ids": sorted(active), "errors": errors}
    atomic_json(args.json_report, payload)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        f"# Gate moduli estesi\n\n**Esito: {payload['overall']}**\n\n" +
        ("\n".join(f"- {error}" for error in errors) if errors else "Tutti i moduli sono completi e coerenti.") + "\n",
        encoding="utf-8",
    )
    print(f"{payload['overall']} — {len(errors)} rilievi")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
