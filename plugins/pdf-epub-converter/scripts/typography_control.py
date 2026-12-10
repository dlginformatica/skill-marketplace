#!/usr/bin/env python3
"""Phase 3a — build the typography.used.json from source analysis + user profile.

Usage:
    python scripts/typography_control.py \
        --analysis analysis.json \
        --profile preserve-original|book-classic|book-modern|custom \
        --language it-IT \
        --out typography.used.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


PRESETS: dict[str, dict[str, Any]] = {
    "book-classic": {
        "body_font": {"family": "Source Serif 4", "size_pt": 11, "leading_pt": 15.4},
        "heading_stack": [
            {"level": 1, "family": "Source Sans 3", "size_pt": 28, "leading_pt": 32, "weight": 700},
            {"level": 2, "family": "Source Sans 3", "size_pt": 20, "leading_pt": 24, "weight": 600},
            {"level": 3, "family": "Source Sans 3", "size_pt": 15, "leading_pt": 19, "weight": 600},
            {"level": 4, "family": "Source Sans 3", "size_pt": 12, "leading_pt": 16, "weight": 600},
        ],
        "margins_mm": {"top": 20, "outer": 18, "bottom": 22, "inner": 22},
        "paragraph": {
            "indent_em": 1.2,
            "space_before_pt": 0,
            "space_after_pt": 0,
            "align": "justify",
            "hyphenate": True,
        },
        "widow_orphan": {"min_lines": 2},
        "features": {
            "smart_quotes": True,
            "ligatures": ["liga", "clig"],
            "old_style_figures": True,
            "small_caps_acronyms": True,
            "hanging_punctuation": True,
        },
    },
    "book-modern": {
        "body_font": {"family": "Source Sans 3", "size_pt": 11, "leading_pt": 16.5},
        "heading_stack": [
            {"level": 1, "family": "Source Sans 3", "size_pt": 26, "leading_pt": 30, "weight": 700},
            {"level": 2, "family": "Source Sans 3", "size_pt": 19, "leading_pt": 22, "weight": 700},
            {"level": 3, "family": "Source Sans 3", "size_pt": 15, "leading_pt": 18, "weight": 600},
            {"level": 4, "family": "Source Sans 3", "size_pt": 12, "leading_pt": 15, "weight": 600},
        ],
        "margins_mm": {"top": 18, "outer": 15, "bottom": 18, "inner": 18},
        "paragraph": {
            "indent_em": 0,
            "space_before_pt": 0,
            "space_after_pt": 6,
            "align": "start",
            "hyphenate": False,
        },
        "widow_orphan": {"min_lines": 2},
        "features": {
            "smart_quotes": True,
            "ligatures": ["liga"],
            "old_style_figures": False,
            "small_caps_acronyms": False,
            "hanging_punctuation": False,
        },
    },
}


def preserve_original(analysis: dict) -> dict:
    """Clone metrics from the source analysis.json."""
    body = analysis.get("body_metrics", {}) or {}
    median_size = body.get("median_size_pt") or 11.0
    median_leading = body.get("median_leading_pt") or (median_size * 1.4)

    # Pick a plausible font family from the fonts_seen dict
    fonts = analysis.get("fonts", {}) or {}
    if fonts:
        top_font = max(fonts.items(), key=lambda kv: kv[1].get("glyphs", 0))[0]
    else:
        top_font = "Source Serif 4"

    body_css = analysis.get("body_css") or {}
    if body_css.get("font_family"):
        top_font = body_css["font_family"]

    return {
        "body_font": {
            "family": top_font,
            "size_pt": round(float(median_size), 2),
            "leading_pt": round(float(median_leading), 2),
        },
        "heading_stack": [
            {"level": 1, "family": top_font, "size_pt": round(median_size * 2.2, 1),
             "leading_pt": round(median_size * 2.6, 1), "weight": 700},
            {"level": 2, "family": top_font, "size_pt": round(median_size * 1.7, 1),
             "leading_pt": round(median_size * 2.0, 1), "weight": 700},
            {"level": 3, "family": top_font, "size_pt": round(median_size * 1.3, 1),
             "leading_pt": round(median_size * 1.6, 1), "weight": 600},
        ],
        "margins_mm": {"top": 20, "outer": 18, "bottom": 20, "inner": 22},
        "paragraph": {
            "indent_em": 1.2,
            "space_before_pt": 0,
            "space_after_pt": 0,
            "align": "justify",
            "hyphenate": True,
        },
        "widow_orphan": {"min_lines": 2},
        "features": {
            "smart_quotes": True,
            "ligatures": ["liga", "clig"],
            "old_style_figures": False,
            "small_caps_acronyms": True,
            "hanging_punctuation": False,
        },
    }


def build_typography(analysis: dict, profile: str, language: str,
                      overrides: dict | None = None) -> dict:
    if profile == "preserve-original":
        typo = preserve_original(analysis)
    elif profile in PRESETS:
        typo = json.loads(json.dumps(PRESETS[profile]))  # deep copy
    elif profile == "custom":
        typo = preserve_original(analysis)
    else:
        raise SystemExit(f"Unknown typography profile: {profile}")

    typo["language"] = language
    typo["profile"] = profile

    if overrides:
        def merge(target, patch):
            for k, v in patch.items():
                if isinstance(v, dict) and isinstance(target.get(k), dict):
                    merge(target[k], v)
                else:
                    target[k] = v
        merge(typo, overrides)

    return typo


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True, type=Path)
    parser.add_argument("--profile", required=True,
                        choices=["preserve-original", "book-classic", "book-modern", "custom"])
    parser.add_argument("--language", default="auto")
    parser.add_argument("--overrides", type=Path, default=None,
                        help="Optional JSON file with overrides to merge on top of the profile")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    analysis = json.loads(args.analysis.read_text(encoding="utf-8"))
    lang = args.language
    if lang == "auto":
        lang = analysis.get("language", {}).get("bcp47") or "en-US"

    overrides = None
    if args.overrides:
        overrides = json.loads(args.overrides.read_text(encoding="utf-8"))

    typo = build_typography(analysis, args.profile, lang, overrides)
    args.out.write_text(json.dumps(typo, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(typo, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
