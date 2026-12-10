#!/usr/bin/env python3
"""Crea un workspace Automotive Buyer Atlas da configurazione e template della skill."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap di un nuovo Automotive Buyer Atlas")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--make", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--market", default="Italia")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    output = args.output.resolve()
    if output.exists() and any(output.iterdir()) and not args.force:
        print(f"ERRORE: output non vuoto: {output}", file=sys.stderr)
        return 2
    output.mkdir(parents=True, exist_ok=True)

    config = json.loads(args.config.read_text(encoding="utf-8"))
    config["project"] = {
        **config.get("project", {}),
        "name": f"{args.make} {args.model} Buyer Atlas",
        "market": args.market,
    }
    vehicles = config.get("vehicles", [])
    if not vehicles:
        print("ERRORE: la configurazione non contiene vehicles.", file=sys.stderr)
        return 2
    vehicles[0]["make"] = args.make
    vehicles[0]["model"] = args.model
    vehicles[0]["market"] = args.market
    vehicle_id = f"{slugify(args.make)}-{slugify(args.model)}-my26"
    if "id" in vehicles[0]:
        vehicles[0]["id"] = vehicle_id

    directories = [
        "research/raw",
        "research/curated",
        "data",
        "monograph",
        "photos",
        "media",
        "aftermarket",
        "editorial",
        "comparison",
        "slides",
        "web",
        "quality",
        "handoff",
        "archive",
    ]
    for relative in directories:
        (output / relative).mkdir(parents=True, exist_ok=True)

    config_path = output / "config.json"
    config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    copies = {
        "standard_usage_scenario.json": "data/standard_usage_scenario.json",
        "monograph_outline.md": "monograph/outline.md",
        "vehicle_catalog.example.json": "data/vehicle_catalog.json",
        "commercial_feed_config.example.json": "data/commercial_feed_config.json",
        "simulator_coverage.example.json": "quality/simulator_coverage.json",
        "photo_gate_config.example.json": "quality/photo_gate_config.json",
        "photo_manifest.example.json": "photos/photo_manifest.json",
        "content_requirements.example.json": "quality/content_requirements.json",
        "evidence_registry.example.json": "quality/critical_evidence.json",
        "software_results.example.json": "quality/software_results.json",
        "pdf_gate_config.example.json": "quality/pdf_gate_config.json",
        "handoff_template.md": "handoff/MASTER_HANDOFF.md",
        "saved_scenario.example.json": "data/saved_scenario.schema-example.json",
        "media_manifest.example.json": "media/media_manifest.json",
        "aftermarket_catalog.example.json": "aftermarket/aftermarket_catalog.json",
        "pros_cons.example.json": "editorial/pros_cons.json",
        "buyer_profile.example.json": "comparison/buyer_profile.json",
        "comparison_matrix.example.json": "comparison/comparison_matrix.json",
        "vehicle_slide_content.example.json": "slides/vehicle_slide_content.json",
        "vehicle_slide_content.example.md": "slides/slide_content.md",
        "catalog_dependency_registry.example.json": "data/catalog_dependency_registry.json",
        "compliance_requirements.example.json": "quality/compliance_requirements.json",
        "compliance_gate_statuses.example.json": "quality/compliance_gate_statuses.json",
        "publication_review_request.example.json": "quality/publication_review_request.json",
        "single_volume_config.example.json": "volume/single_volume_config.json",
        "content_depth_config.example.json": "quality/content_depth_config.json",
        "semantic_review.example.json": "quality/semantic_review.json",
        "content_revision_ledger.example.json": "quality/content_revision_ledger.json",
        "research_gap_registry.example.json": "quality/research_gap_registry.json",
        "editorial_design_contract.example.json": "quality/editorial_design_contract.json",
        "editorial_design_gate_config.example.json": "quality/editorial_design_gate_config.json",
        "editorial_design_assessment.example.json": "quality/editorial_design_assessment.json",
        "editorial_schema.sql": "editorial/editorial_schema.sql",
        "editorial_database_config.example.json": "editorial/editorial_database_config.json",
        "analytical_index_terms.example.json": "editorial/analytical_index_terms.json",
        "editorial_seed.example.md": "editorial/source.md",
        "simulator_report.example.json": "quality/simulator_report.example.json",
        "web/simulatorReport.ts": "web/src/lib/simulatorReport.ts",
        "web/simulatorReportExport.ts": "web/src/lib/simulatorReportExport.ts",
        "web/simulatorReport.test.ts": "web/src/lib/simulatorReport.test.ts",
    }
    for source_name, destination in copies.items():
        source = skill_root / "templates" / source_name
        target = output / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

    market_code = "IT" if args.market.lower() in {"italia", "italy", "it"} else slugify(args.market)[:2].upper()

    catalog_path = output / "data/vehicle_catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    catalog_vehicle = catalog["vehicles"][0]
    catalog_vehicle.update({"id": vehicle_id, "brand": args.make, "model": args.model, "market": market_code, "lifecycle_status": "active"})
    catalog["revision"] = int(catalog.get("revision", catalog.get("version", 0)))
    catalog_vehicle["usage"]["profile"]["id"] = vehicle_id
    catalog_vehicle["finance"]["presets"][0].update({
        "id": f"{vehicle_id}-listino",
        "label": f"{args.make} {args.model} · listino {args.market}",
    })
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    coverage_path = output / "quality/simulator_coverage.json"
    coverage = json.loads(coverage_path.read_text(encoding="utf-8"))
    for key in ("publication_vehicle_ids", "financial_simulator_vehicle_ids", "usage_simulator_vehicle_ids"):
        coverage[key] = [vehicle_id]
    coverage_path.write_text(json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    photo_path = output / "photos/photo_manifest.json"
    photo_manifest = json.loads(photo_path.read_text(encoding="utf-8"))
    photo_vehicle = photo_manifest["vehicles"][0]
    photo_vehicle.update({"key": vehicle_id, "brand": args.make, "model": args.model, "market": market_code})
    photo_vehicle["images"][0]["id"] = f"{vehicle_id}-front-001"
    photo_vehicle["images"][0]["local_path"] = f"photos/{vehicle_id}-front-001.jpg"
    photo_path.write_text(json.dumps(photo_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    media_path = output / "media/media_manifest.json"
    media = json.loads(media_path.read_text(encoding="utf-8"))
    media["vehicle_index"] = [vehicle_id]
    for index, item in enumerate(media.get("items", []), 1):
        item["vehicle_id"] = vehicle_id
        item["id"] = f"{vehicle_id}-{item.get('kind', 'media')}-{index:03d}"
    media_path.write_text(json.dumps(media, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    aftermarket_path = output / "aftermarket/aftermarket_catalog.json"
    aftermarket = json.loads(aftermarket_path.read_text(encoding="utf-8"))
    aftermarket["vehicle_index"] = [vehicle_id]
    for index, item in enumerate(aftermarket.get("items", []), 1):
        item["vehicle_id"] = vehicle_id
        item["id"] = f"{vehicle_id}-accessorio-{index:03d}"
    aftermarket_path.write_text(json.dumps(aftermarket, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    pros_path = output / "editorial/pros_cons.json"
    pros_cons = json.loads(pros_path.read_text(encoding="utf-8"))
    pros_cons["vehicle_index"] = [vehicle_id]
    pros_cons["vehicles"][0]["vehicle_id"] = vehicle_id
    pros_path.write_text(json.dumps(pros_cons, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    comparison_path = output / "comparison/comparison_matrix.json"
    comparison = json.loads(comparison_path.read_text(encoding="utf-8"))
    comparison["vehicle_ids"] = [vehicle_id]
    comparison_path.write_text(json.dumps(comparison, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    slides_path = output / "slides/vehicle_slide_content.json"
    slides = json.loads(slides_path.read_text(encoding="utf-8"))
    slides["vehicle_index"] = [vehicle_id]
    slides["vehicles"][0].update({"vehicle_id": vehicle_id, "title": f"{args.make} {args.model}"})
    slides["vehicles"][0]["pros_cons_ref"] = vehicle_id
    slides_path.write_text(json.dumps(slides, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (output / "quality/catalog_journal.jsonl").touch()

    single_volume_path = output / "volume/single_volume_config.json"
    single_volume = json.loads(single_volume_path.read_text(encoding="utf-8"))
    single_volume["vehicle_order"] = [vehicle_id]
    single_volume["vehicle_sections"] = [{"id":f"{vehicle_id}-monografia","title":f"{args.make} {args.model}","path":f"volume/vehicles/{vehicle_id}.md","vehicle_id":vehicle_id,"required":True}]
    for group in ("appendices", "comparisons"):
        for item in single_volume[group]:
            item["vehicle_ids"] = [vehicle_id]
    single_volume_path.write_text(json.dumps(single_volume, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    volume_skeletons = {
        "volume/common/metodo.md": "# Metodo\n\nTODO: sostituire con metodologia verificata.\n",
        f"volume/vehicles/{vehicle_id}.md": f"# {args.make} {args.model}\n\nTODO: sostituire con monografia verificata.\n",
        "volume/appendices/dealer-officine.md": "# Concessionari e officine\n\nTODO.\n",
        "volume/appendices/aftermarket.md": "# Aftermarket\n\nTODO.\n",
        "volume/appendices/media.md": "# Media\n\nTODO.\n",
        "volume/comparisons/buyer.md": "# Confronto buyer\n\nTODO.\n",
        "volume/comparisons/tco.md": "# Confronto TCO\n\nTODO.\n",
    }
    for relative, content in volume_skeletons.items():
        path = output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    compliance_requirements = json.loads((output / "quality/compliance_requirements.json").read_text(encoding="utf-8"))
    assessment = {
        "schema_version": 1,
        "publication_id": f"{vehicle_id}-buyer-atlas",
        "revision_id": "R00",
        "assessed_at": None,
        "assessor": None,
        "observations": [
            {
                "requirement_id": requirement["id"],
                "applicable": True,
                "not_applicable_reason": None,
                "dimensions": {dimension: None for dimension in requirement.get("dimensions", [])},
                "evidence": [],
                "rationale": "",
                "findings": [],
                "revision_action": "",
            }
            for requirement in compliance_requirements.get("requirements", [])
        ],
    }
    (output / "quality/compliance_assessment.json").write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    editorial_config_path = output / "editorial/editorial_database_config.json"
    editorial_config = json.loads(editorial_config_path.read_text(encoding="utf-8"))
    publication_id = f"{vehicle_id}-buyer-atlas"
    editorial_config.update({
        "publication_id": publication_id,
        "publication_title": f"{args.make} {args.model} Buyer Atlas",
        "publication_type": "Buyer Atlas",
        "volume_title": None,
        "revision_label": "Rev.",
        "output_mode": "single_volume" if config.get("publication", {}).get("output_mode") == "single-volume" else "separate_volumes",
    })
    editorial_config_path.write_text(json.dumps(editorial_config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    terms_path = output / "editorial/analytical_index_terms.json"
    terms = json.loads(terms_path.read_text(encoding="utf-8"))
    terms["publication_id"] = publication_id
    terms_path.write_text(json.dumps(terms, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from editorial_database import initialize, sync_publication
    editorial_db = output / "editorial/editorial.db"
    initialize(editorial_db, output / "editorial/editorial_schema.sql")
    sync_publication(editorial_db, publication_id, editorial_config["publication_title"], editorial_config["output_mode"], [output / "editorial/source.md"], terms_path, editorial_config["publication_type"], editorial_config["volume_title"], editorial_config["revision_label"])

    design_contract_path = output / "quality/editorial_design_contract.json"
    design_contract = json.loads(design_contract_path.read_text(encoding="utf-8"))
    design_contract["publication_id"] = publication_id
    design_contract_path.write_text(json.dumps(design_contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    design_assessment_path = output / "quality/editorial_design_assessment.json"
    design_assessment = json.loads(design_assessment_path.read_text(encoding="utf-8"))
    design_assessment.update({"publication_id": publication_id, "revision_id": "R00", "reviewed_at": None, "reviewer": None, "visual_review_completed": False, "contract_sha256": sha256(design_contract_path), "samples": [], "external_reports": [], "dimensions": []})
    design_assessment_path.write_text(json.dumps(design_assessment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    files = sorted(path for path in output.rglob("*") if path.is_file())
    manifest = {
        "schema_version": 1,
        "make": args.make,
        "model": args.model,
        "market": args.market,
        "file_count": len(files),
        "files": [
            {"path": str(path.relative_to(output)), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in files
        ],
    }
    manifest_path = output / "BOOTSTRAP_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"CREATO — {output} — {len(files)} file + manifest")
    return 0


if __name__ == "__main__":
    sys.exit(main())
