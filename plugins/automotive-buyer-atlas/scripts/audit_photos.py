#!/usr/bin/env python3
"""Valida quantità, copertura, qualità e provenienza delle fotografie."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image


VISUAL_FLAGS = (
    "subject_clear",
    "correct_view",
    "model_match",
    "model_year_market_compatible",
    "crop_ok",
    "watermark_ok",
)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dhash(path: Path) -> int:
    with Image.open(path) as image:
        gray = image.convert("L").resize((9, 8))
        pixels = list(gray.get_flattened_data())
    value = 0
    for row in range(8):
        for column in range(8):
            left = pixels[row * 9 + column]
            right = pixels[row * 9 + column + 1]
            value = (value << 1) | int(left > right)
    return value


def hamming(left: int, right: int) -> int:
    return (left ^ right).bit_count()


def main() -> int:
    parser = argparse.ArgumentParser(description="Gate fotografico Automotive Buyer Atlas")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--base-dir", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()

    manifest = load_json(args.manifest)
    config = load_json(args.config)
    base_dir = (args.base_dir or args.manifest.parent).resolve()
    level = str(config["detail_level"])
    minimum_count = int(config["minimum_photos_by_level"][level])
    required_views = set(config["required_views"])
    minimum_width = int(config["minimum_width_px"])
    minimum_height = int(config["minimum_height_px"])
    minimum_mp = float(config["minimum_megapixels"])
    minimum_dpi = float(config["minimum_effective_dpi_if_published"])
    near_threshold = int(config["near_duplicate_hamming_distance"])

    checks: list[dict] = []
    exact_hashes: dict[str, str] = {}
    perceptual: list[tuple[str, int]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "status": "PASS" if passed else "FAIL", "detail": detail})

    vehicles = manifest.get("vehicles", [])
    add("vehicles_present", isinstance(vehicles, list) and bool(vehicles), f"vehicles={len(vehicles) if isinstance(vehicles, list) else 0}")

    for vehicle in vehicles if isinstance(vehicles, list) else []:
        key = vehicle.get("key", "vehicle-unknown")
        images = vehicle.get("images", [])
        add(f"{key}.minimum_count", len(images) >= minimum_count, f"foto={len(images)}; minimo={minimum_count}")
        views = {image.get("view") for image in images}
        required = set(required_views)
        if vehicle.get("has_third_row"):
            required.add("third_row")
        missing_views = sorted(required - views)
        add(f"{key}.required_views", not missing_views, f"mancanti={missing_views}")

        for image in images:
            image_id = image.get("id", "image-unknown")
            local = image.get("local_path")
            path = (base_dir / local).resolve() if isinstance(local, str) else None
            exists = bool(path and path.is_file())
            add(f"{image_id}.local_file", exists, str(path) if path else "local_path mancante")
            if not exists or path is None:
                continue

            try:
                with Image.open(path) as opened:
                    width, height = opened.size
                    opened.verify()
            except Exception as exc:
                add(f"{image_id}.decode", False, str(exc))
                continue
            add(f"{image_id}.decode", True, f"{width}×{height}")
            long_edge, short_edge = max(width, height), min(width, height)
            resolution_ok = long_edge >= minimum_width and short_edge >= minimum_height
            add(f"{image_id}.resolution", resolution_ok, f"{width}×{height}; minimo orientabile={minimum_width}×{minimum_height}")
            megapixels = width * height / 1_000_000
            add(f"{image_id}.megapixels", megapixels >= minimum_mp, f"MP={megapixels:.2f}; minimo={minimum_mp:.2f}")

            file_hash = sha256(path)
            duplicate = exact_hashes.get(file_hash)
            add(f"{image_id}.exact_duplicate", duplicate is None, f"duplicato_di={duplicate}" if duplicate else file_hash)
            exact_hashes.setdefault(file_hash, image_id)

            visual_hash = dhash(path)
            near = [other_id for other_id, other_hash in perceptual if hamming(visual_hash, other_hash) <= near_threshold]
            add(f"{image_id}.near_duplicate", not near, f"simile_a={near}")
            perceptual.append((image_id, visual_hash))

            provenance_ok = bool(image.get("source_name") and image.get("source_url") and image.get("source_date") and image.get("usage_basis"))
            add(f"{image_id}.provenance", provenance_ok, "fonte/data/licenza presenti" if provenance_ok else "provenienza incompleta")
            accessibility_ok = bool(image.get("caption") and image.get("alt_text"))
            add(f"{image_id}.caption_alt", accessibility_ok, "didascalia e alt presenti" if accessibility_ok else "didascalia/alt mancanti")

            if image.get("published_in_pdf"):
                dpi = image.get("effective_dpi")
                add(f"{image_id}.effective_dpi", isinstance(dpi, (int, float)) and dpi >= minimum_dpi, f"dpi={dpi}; minimo={minimum_dpi}")

            review = image.get("visual_review", {})
            visual_ok = review.get("status") == "pass" and all(review.get(flag) is True for flag in VISUAL_FLAGS) and bool(review.get("reviewed_at") and review.get("reviewer"))
            add(f"{image_id}.visual_review", visual_ok, "PASS visivo documentato" if visual_ok else "revisione visiva incompleta o rossa")

    passed = all(check["status"] == "PASS" for check in checks)
    payload = {"schema_version": 1, "overall": "VERDE" if passed else "ROSSO", "checks": checks}
    args.json_report.parent.mkdir(parents=True, exist_ok=True)
    args.json_report.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rows = "\n".join(f"| {item['name']} | {item['status']} | {item['detail']} |" for item in checks)
    args.report.write_text(f"# Gate fotografico\n\n**Esito: {payload['overall']}**\n\n| Controllo | Esito | Evidenza |\n|---|---:|---|\n{rows}\n", encoding="utf-8")
    print(f"{payload['overall']} — report: {args.report}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
