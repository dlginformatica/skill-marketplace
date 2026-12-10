#!/usr/bin/env python3
"""Phase 3c — image resizer.

Given a directory of images (extracted during conversion), re-encode each one to the
target DPI, maximum pixel width, and colour space for the output profile. Refuses to
upsample above `allow_upsample` and writes a per-image report.

Usage:
    python scripts/image_resizer.py \
        --input-dir /tmp/conv/images \
        --output-dir /tmp/conv/images_out \
        --profile reflowable|fixed-layout|print-ready-pdf|digital-pdf \
        --strategy standard|aggressive \
        --allow-upsample 1.0 \
        --report images.report.json
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

LOG = logging.getLogger("image-resizer")


@dataclass
class Target:
    target_dpi: int
    max_width_px: int
    jpeg_quality: int
    png_compression: int
    color_space: str  # "sRGB" or "CMYK"


PROFILES: dict[str, Target] = {
    "print-ready-pdf": Target(target_dpi=300, max_width_px=3500,
                              jpeg_quality=90, png_compression=6, color_space="sRGB"),
    "digital-pdf":     Target(target_dpi=150, max_width_px=1600,
                              jpeg_quality=85, png_compression=6, color_space="sRGB"),
    "reflowable":      Target(target_dpi=96,  max_width_px=1200,
                              jpeg_quality=82, png_compression=7, color_space="sRGB"),
    "fixed-layout":    Target(target_dpi=150, max_width_px=1800,
                              jpeg_quality=85, png_compression=6, color_space="sRGB"),
}


def resize_one(path: Path, out_path: Path, target: Target,
               strategy: str, allow_upsample: float) -> dict[str, Any]:
    from PIL import Image, ImageCms

    with Image.open(path) as im:
        im.load()
        orig_mode = im.mode
        orig_size = im.size

        # Convert color space if needed
        if target.color_space == "sRGB" and im.mode == "CMYK":
            try:
                srgb_profile = ImageCms.createProfile("sRGB")
                cmyk_profile = ImageCms.createProfile("sRGB")  # fallback if CMYK profile absent
                im = ImageCms.profileToProfile(im, cmyk_profile, srgb_profile, outputMode="RGB")
            except Exception as exc:
                LOG.warning("CMYK→sRGB conversion failed for %s: %s; fallback convert", path, exc)
                im = im.convert("RGB")

        # Compute resize factor
        w, h = im.size
        max_w = target.max_width_px
        factor_fit = max_w / max(1, w)
        factor = min(1.0, factor_fit)

        # Aggressive strategy tolerates a bit of upsampling on small images
        if strategy == "aggressive" and w < max_w and allow_upsample > 1.0:
            factor = min(allow_upsample, max_w / max(1, w))

        new_w = max(1, int(round(w * factor)))
        new_h = max(1, int(round(h * factor)))
        resized = im.resize((new_w, new_h), Image.LANCZOS) if (new_w, new_h) != (w, h) else im

        # Decide output format
        ext = path.suffix.lower()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if ext in {".jpg", ".jpeg"} or (resized.mode == "RGB" and path.suffix.lower() != ".png"):
            out = out_path.with_suffix(".jpg")
            save_kwargs = {
                "format": "JPEG",
                "quality": target.jpeg_quality,
                "optimize": True,
                "progressive": True,
                "dpi": (target.target_dpi, target.target_dpi),
            }
        elif ext == ".svg":
            # Vector passthrough
            out_path.write_bytes(path.read_bytes())
            return {"path": str(path), "kept": "vector-passthrough"}
        else:
            out = out_path.with_suffix(".png")
            save_kwargs = {
                "format": "PNG",
                "optimize": True,
                "compress_level": target.png_compression,
                "dpi": (target.target_dpi, target.target_dpi),
            }

        resized.save(out, **save_kwargs)

        return {
            "source": str(path),
            "destination": str(out),
            "orig_mode": orig_mode,
            "orig_size_px": orig_size,
            "new_size_px": resized.size,
            "scale_factor": round(factor, 4),
            "output_dpi": target.target_dpi,
            "size_bytes": out.stat().st_size,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--profile", required=True, choices=list(PROFILES))
    parser.add_argument("--strategy", default="standard", choices=["standard", "aggressive"])
    parser.add_argument("--allow-upsample", type=float, default=1.0)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    target = PROFILES[args.profile]
    out_dir = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    for path in sorted(args.input_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(args.input_dir)
        out_path = out_dir / rel
        try:
            info = resize_one(path, out_path, target, args.strategy, args.allow_upsample)
        except Exception as exc:
            LOG.error("Failed to resize %s: %s", path, exc)
            info = {"source": str(path), "error": str(exc)}
        results.append(info)

    report_path = args.report or (out_dir / "_report.json")
    report_path.write_text(json.dumps({"profile": args.profile, "items": results},
                                       indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"processed": len(results), "report": str(report_path)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
