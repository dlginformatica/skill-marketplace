#!/usr/bin/env python3
"""Phase 3b — detect and repair blank, duplicate, mis-rotated or malformed pages.

Usage (PDF path only; EPUB sanitation is handled inline by pdf_to_epub.py):
    python scripts/page_sanitizer.py --input in.pdf --output cleaned.pdf \
        --analysis analysis.json \
        --blank-page-detection aggressive|standard|off \
        --duplicate-page-drop true|false \
        --rotation-autofix true|false \
        --empty-glyph-threshold 0.02
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sys
from pathlib import Path
from typing import Any

LOG = logging.getLogger("sanitize")


def pixel_hash(page) -> str:
    """Compute a low-resolution hash of the rendered page — used for duplicate detection."""
    import fitz  # PyMuPDF
    pix = page.get_pixmap(matrix=fitz.Matrix(0.25, 0.25), alpha=False)
    return hashlib.md5(pix.samples).hexdigest()


def is_effectively_blank(page, empty_glyph_threshold: float) -> bool:
    text = page.get_text("text").strip()
    imgs = page.get_images()
    paths = page.get_drawings()
    if not text and not imgs and not paths:
        return True
    # Ghost content: text exists but all glyphs are alpha=0 or same as background.
    # Heuristic: area covered by non-whitespace glyphs / page area.
    if text:
        char_count = sum(1 for c in text if not c.isspace())
        ratio = char_count / max(1.0, page.rect.width * page.rect.height / 1000.0)
        if ratio < empty_glyph_threshold:
            return True
    return False


def detect_rotation_needed(page) -> int:
    """Heuristic: if most text blocks read sideways, flag for rotation."""
    d = page.get_textpage().extractDICT()
    angles: list[float] = []
    for block in d.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            direction = line.get("dir", [1.0, 0.0])
            dx, dy = direction
            import math
            ang = math.degrees(math.atan2(dy, dx))
            angles.append(ang)
    if not angles:
        return 0
    mean = sum(angles) / len(angles)
    if 80 < mean < 100:
        return 90
    if -100 < mean < -80:
        return 270
    if 170 < abs(mean) <= 180:
        return 180
    return 0


def sanitize_pdf(in_path: Path, out_path: Path, *,
                 blank_mode: str, drop_duplicates: bool, rotation_autofix: bool,
                 empty_glyph_threshold: float) -> dict[str, Any]:
    import fitz
    doc = fitz.open(in_path)
    report: dict[str, Any] = {"removed": [], "rotated": [], "duplicates_removed": []}
    seen_hashes: dict[str, int] = {}
    keep_indices: list[int] = []

    for i, page in enumerate(doc):
        action = "keep"

        if blank_mode != "off" and is_effectively_blank(page, empty_glyph_threshold):
            action = "drop-blank"

        if drop_duplicates:
            h = pixel_hash(page)
            if h in seen_hashes:
                action = f"drop-duplicate-of-{seen_hashes[h] + 1}"
                report["duplicates_removed"].append(i + 1)
            else:
                seen_hashes[h] = i

        if rotation_autofix:
            rot = detect_rotation_needed(page)
            if rot and action == "keep":
                page.set_rotation((page.rotation + rot) % 360)
                report["rotated"].append({"page": i + 1, "applied_rotation": rot})

        if action == "keep":
            keep_indices.append(i)
        else:
            report["removed"].append({"page": i + 1, "reason": action})

    LOG.info("Keeping %d of %d pages", len(keep_indices), len(doc))
    new = fitz.open()
    for idx in keep_indices:
        new.insert_pdf(doc, from_page=idx, to_page=idx)

    new.save(out_path, garbage=4, deflate=True, clean=True)
    new.close()
    doc.close()
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--analysis", type=Path, default=None)
    parser.add_argument("--blank-page-detection", default="standard",
                        choices=["off", "standard", "aggressive"])
    parser.add_argument("--duplicate-page-drop", default="true", choices=["true", "false"])
    parser.add_argument("--rotation-autofix", default="true", choices=["true", "false"])
    parser.add_argument("--empty-glyph-threshold", type=float, default=0.02)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    if args.input.suffix.lower() != ".pdf":
        LOG.error("page_sanitizer currently supports PDF only. Got %s", args.input.suffix)
        return 2

    threshold = args.empty_glyph_threshold
    if args.blank_page_detection == "aggressive":
        threshold = max(threshold, 0.04)

    report = sanitize_pdf(
        args.input, args.output,
        blank_mode=args.blank_page_detection,
        drop_duplicates=args.duplicate_page_drop == "true",
        rotation_autofix=args.rotation_autofix == "true",
        empty_glyph_threshold=threshold,
    )

    out_report = args.report or args.output.with_suffix(".sanitize.json")
    out_report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
