#!/usr/bin/env python3
"""Gate tipografico deterministico per Automotive Buyer Atlas."""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from statistics import median

from PIL import Image, ImageChops


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def run(command: list[str]) -> str:
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"Comando fallito ({result.returncode}): {' '.join(command)}\n{result.stderr}")
    return result.stdout


def page_number(path: Path) -> int:
    match = re.search(r"page-(\d+)\.(?:png|jpg|jpeg)$", path.name, re.IGNORECASE)
    if not match:
        raise ValueError(f"Nome pagina non riconosciuto: {path.name}")
    return int(match.group(1))


def page_coverage(path: Path, threshold: int, crop: dict[str, float]) -> float:
    image = Image.open(path).convert("RGB")
    width, height = image.size
    left = int(width * crop["left"])
    right = int(width * crop["right"])
    top = int(height * crop["top"])
    bottom = int(height * crop["bottom"])
    region = image.crop((left, top, right, bottom))

    samples = [
        image.getpixel((2, 2)),
        image.getpixel((width - 3, 2)),
        image.getpixel((2, height - 3)),
        image.getpixel((width - 3, height - 3)),
    ]
    background = tuple(sorted(sample[channel] for sample in samples)[len(samples) // 2] for channel in range(3))
    background_image = Image.new("RGB", region.size, background)
    difference = ImageChops.difference(region, background_image).convert("L")
    mask = difference.point(lambda value: 255 if value > threshold else 0)
    bbox = mask.getbbox()
    if bbox is None:
        return 0.0
    occupied_width = bbox[2] - bbox[0]
    occupied_height = bbox[3] - bbox[1]
    return (occupied_width * occupied_height) / (region.width * region.height)


def parse_fonts(pdf: Path) -> tuple[int, list[str]]:
    lines = run(["pdffonts", str(pdf)]).splitlines()[2:]
    failures: list[str] = []
    count = 0
    for line in lines:
        if not line.strip():
            continue
        columns = line.split()
        if len(columns) < 8:
            failures.append(f"Riga pdffonts non interpretabile: {line}")
            continue
        count += 1
        # Le colonne `type` e `encoding` possono contenere spazi; `emb`, `sub`,
        # `uni`, object e ID sono invece le cinque colonne finali stabili.
        if columns[-5].lower() != "yes":
            failures.append(f"Font non incorporato: {columns[0]}")
    return count, failures


def parse_images(pdf: Path, minimum_dpi: float) -> tuple[int, float | None, list[str]]:
    lines = run(["pdfimages", "-list", str(pdf)]).splitlines()[2:]
    count = 0
    dpi_values: list[float] = []
    failures: list[str] = []
    for line in lines:
        columns = line.split()
        if len(columns) < 16 or columns[2] not in {"image", "stencil"}:
            continue
        count += 1
        try:
            x_dpi = float(columns[12])
            y_dpi = float(columns[13])
        except ValueError:
            failures.append(f"DPI non interpretabile: {line}")
            continue
        effective = min(x_dpi, y_dpi)
        dpi_values.append(effective)
        if effective < minimum_dpi:
            failures.append(
                f"Immagine pagina {columns[0]} sotto soglia: {effective:.1f} dpi < {minimum_dpi:.1f} dpi"
            )
    return count, min(dpi_values) if dpi_values else None, failures


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit tipografico del PDF Automotive Buyer Atlas")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--verify-report", type=Path, required=True)
    parser.add_argument("--review-manifest", type=Path, required=True)
    parser.add_argument("--visual-report", type=Path, required=True)
    parser.add_argument("--running-matter-report", type=Path)
    parser.add_argument("--pages-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()

    config = load_json(args.config)
    verify = load_json(args.verify_report)
    review = load_json(args.review_manifest)
    visual_text = args.visual_report.read_text(encoding="utf-8")
    running_matter = load_json(args.running_matter_report) if args.running_matter_report and args.running_matter_report.is_file() else {}
    deliberate = {int(key): value for key, value in config.get("deliberate_low_coverage_pages", {}).items()}

    checks: list[dict] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "status": "PASS" if passed else "FAIL", "detail": detail})

    add("verifica_deterministica", verify.get("overall") == "PASS", f"overall={verify.get('overall')}")

    page_count = int(review.get("page_count", 0))
    min_pages = int(config["min_pages"])
    max_pages = int(config["max_pages"])
    add("numero_pagine", min_pages <= page_count <= max_pages, f"pagine={page_count}; soglia={min_pages}–{max_pages}")

    rendered = [Path(path) for path in review.get("rendered_pages", [])]
    exhaustive = review.get("mode") == "exhaustive" and len(set(rendered)) == page_count
    add("revisione_esaustiva", exhaustive, f"mode={review.get('mode')}; render={len(set(rendered))}/{page_count}")

    visual_green = "**VERDE.**" in visual_text and "DA CORREGGERE" not in visual_text
    add("revisione_visiva", visual_green, "report visivo verde e senza rilievi aperti")
    running_required = config.get("require_running_matter") is True
    add("testatine_pie_pagina", (not running_required) or running_matter.get("overall") == "VERDE", f"overall={running_matter.get('overall', 'MANCANTE')}")

    font_count, font_failures = parse_fonts(args.pdf)
    add("font_incorporati", not font_failures and font_count > 0, f"font={font_count}; rilievi={font_failures}")

    image_count, minimum_dpi, image_failures = parse_images(args.pdf, float(config["min_effective_dpi"]))
    images_pass = image_count >= int(config["min_images"]) and not image_failures
    add(
        "immagini_embedded_dpi",
        images_pass,
        f"immagini={image_count}; dpi_min={minimum_dpi}; rilievi={image_failures}",
    )

    page_paths = sorted(args.pages_dir.glob("page-*.png"), key=page_number)
    coverage: dict[int, float] = {}
    for path in page_paths:
        coverage[page_number(path)] = page_coverage(
            path,
            int(config.get("background_threshold", 18)),
            config.get("coverage_crop", {"left": 0.04, "right": 0.96, "top": 0.03, "bottom": 0.92}),
        )

    coverage_complete = len(coverage) == page_count
    add("raster_completo", coverage_complete, f"pagine raster={len(coverage)}/{page_count}")

    content_values = [value for page, value in coverage.items() if page not in deliberate]
    low_pages = [
        {"page": page, "coverage": round(value, 4)}
        for page, value in coverage.items()
        if page not in deliberate and value < float(config["min_page_coverage"])
    ]
    median_value = median(content_values) if content_values else 0.0
    add(
        "copertura_minima",
        not low_pages,
        f"pagine sotto {float(config['min_page_coverage']):.0%}: {low_pages}",
    )
    add(
        "copertura_mediana",
        median_value >= float(config["median_page_coverage"]),
        f"mediana={median_value:.2%}; soglia={float(config['median_page_coverage']):.2%}",
    )

    consecutive: list[tuple[int, int]] = []
    low_threshold = float(config["consecutive_low_threshold"])
    for page in range(1, page_count):
        if page in deliberate or page + 1 in deliberate:
            continue
        if coverage.get(page, 1.0) < low_threshold and coverage.get(page + 1, 1.0) < low_threshold:
            consecutive.append((page, page + 1))
    add("due_pagine_basse_consecutive", not consecutive, f"coppie={consecutive}")

    passed = all(check["status"] == "PASS" for check in checks)
    payload = {
        "schema_version": 1,
        "overall": "VERDE" if passed else "ROSSO",
        "pdf": str(args.pdf.resolve()),
        "page_count": page_count,
        "coverage_median": round(median_value, 4),
        "coverage": {str(page): round(value, 4) for page, value in coverage.items()},
        "deliberate_low_coverage_pages": deliberate,
        "checks": checks,
    }
    args.json_report.parent.mkdir(parents=True, exist_ok=True)
    args.json_report.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = "\n".join(
        f"| {check['name']} | {check['status']} | {check['detail']} |" for check in checks
    )
    markdown = (
        "# Gate tipografico PDF\n\n"
        f"**Esito: {payload['overall']}**\n\n"
        "| Controllo | Esito | Evidenza |\n|---|---:|---|\n"
        f"{rows}\n\n"
        f"Mediana occupazione area utile: **{median_value:.2%}**. "
        f"Pagine deliberate escluse: {deliberate or 'nessuna'}.\n"
    )
    args.report.write_text(markdown, encoding="utf-8")
    print(f"{payload['overall']} — report: {args.report}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
