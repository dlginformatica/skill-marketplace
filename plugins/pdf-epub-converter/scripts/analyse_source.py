#!/usr/bin/env python3
"""Phase 2 — profile the source document and emit analysis.json.

Usage:
    python scripts/analyse_source.py --input book.pdf --out analysis.json
    python scripts/analyse_source.py --input book.epub --out analysis.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import statistics
import sys
from pathlib import Path
from typing import Any

LOG = logging.getLogger("analyse")


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            data = fh.read(chunk)
            if not data:
                break
            h.update(data)
    return h.hexdigest()


def detect_language(text: str) -> tuple[str, float]:
    try:
        import langid
        lang, confidence = langid.classify(text[:4000])
        return lang, confidence
    except Exception:
        return "und", 0.0


def analyse_pdf(path: Path) -> dict[str, Any]:
    import fitz  # PyMuPDF

    doc = fitz.open(path)
    if doc.is_encrypted and not doc.authenticate(""):
        raise SystemExit(f"Refusing to analyse: {path} is encrypted or DRM-locked.")

    pages_info: list[dict[str, Any]] = []
    fonts_seen: dict[str, dict[str, Any]] = {}
    images_seen: list[dict[str, Any]] = []
    body_sizes: list[float] = []
    body_leadings: list[float] = []

    for page_idx, page in enumerate(doc):
        textpage = page.get_textpage()
        blocks = textpage.extractDICT().get("blocks", [])
        text_blocks = [b for b in blocks if b.get("type") == 0]
        # Compute median size per block
        block_sizes: list[float] = []
        for block in text_blocks:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    block_sizes.append(span.get("size", 0))
                    fnt = span.get("font", "unknown")
                    fonts_seen.setdefault(fnt, {"glyphs": 0, "first_page": page_idx + 1})
                    fonts_seen[fnt]["glyphs"] += len(span.get("text", ""))
        if block_sizes:
            body_sizes.extend(block_sizes)

        # Estimate leading from consecutive baselines within each block
        for block in text_blocks:
            lines = block.get("lines", [])
            baselines = [ln.get("bbox", [0, 0, 0, 0])[1] for ln in lines]
            for a, b in zip(baselines, baselines[1:]):
                body_leadings.append(abs(b - a))

        # Images
        for img in page.get_images(full=True):
            xref = img[0]
            info = doc.extract_image(xref)
            images_seen.append({
                "page": page_idx + 1,
                "xref": xref,
                "width": info.get("width"),
                "height": info.get("height"),
                "colorspace": info.get("colorspace", 0),
                "ext": info.get("ext"),
                "size_bytes": len(info.get("image", b"")),
            })

        # Detect blank or near-blank pages
        page_text = page.get_text().strip()
        is_blank = len(page_text) < 5 and not page.get_images()
        pages_info.append({
            "index": page_idx + 1,
            "width_pt": page.rect.width,
            "height_pt": page.rect.height,
            "rotation": page.rotation,
            "text_chars": len(page_text),
            "images": len(page.get_images()),
            "is_blank": is_blank,
        })

    sample_text = ""
    for page in doc:
        if page.get_text().strip():
            sample_text = page.get_text()[:4000]
            break
    lang, lang_conf = detect_language(sample_text)

    median_size = statistics.median(body_sizes) if body_sizes else 11.0
    typical_leading = (
        statistics.median(body_leadings) if body_leadings else median_size * 1.4
    )

    # Rough TOC from document outline
    toc = doc.get_toc() or []
    toc_entries = [{"level": t[0], "title": t[1], "page": t[2]} for t in toc]

    result = {
        "format": "pdf",
        "path": str(path.resolve()),
        "sha256": sha256_file(path),
        "size_bytes": path.stat().st_size,
        "page_count": len(doc),
        "language": {"bcp47": lang, "confidence": round(lang_conf, 3)},
        "fonts": fonts_seen,
        "body_metrics": {
            "median_size_pt": round(median_size, 2),
            "median_leading_pt": round(typical_leading, 2),
            "leading_ratio": round(typical_leading / median_size, 3) if median_size else None,
        },
        "images": images_seen[:500],
        "images_total": len(images_seen),
        "pages": pages_info,
        "blank_page_indices": [p["index"] for p in pages_info if p["is_blank"]],
        "toc": toc_entries,
        "encrypted": bool(doc.is_encrypted),
    }
    doc.close()
    return result


def analyse_epub(path: Path) -> dict[str, Any]:
    import ebooklib
    from ebooklib import epub
    from lxml import etree

    book = epub.read_epub(path)
    items = list(book.get_items())
    doc_items = [i for i in items if i.get_type() == ebooklib.ITEM_DOCUMENT]
    img_items = [i for i in items if i.get_type() == ebooklib.ITEM_IMAGE]
    css_items = [i for i in items if i.get_type() == ebooklib.ITEM_STYLE]
    font_items = [i for i in items if i.get_type() == ebooklib.ITEM_FONT]

    fonts_seen = {f.get_name(): {"size_bytes": len(f.get_content())} for f in font_items}
    images_info = []
    for img in img_items:
        data = img.get_content()
        images_info.append({
            "href": img.get_name(),
            "size_bytes": len(data),
        })

    # Extract body text for language detection and typography sniffing
    body_text_fragments: list[str] = []
    for doc_item in doc_items[:20]:
        try:
            tree = etree.HTML(doc_item.get_content())
            if tree is None:
                continue
            body_text_fragments.append(" ".join(tree.xpath("//text()")))
        except Exception as exc:
            LOG.warning("Failed to parse %s: %s", doc_item.get_name(), exc)

    sample_text = " ".join(body_text_fragments)[:8000]
    lang, lang_conf = detect_language(sample_text)

    toc = []

    def walk_toc(entries, level=1):
        for entry in entries:
            if isinstance(entry, tuple):
                section, children = entry
                toc.append({"level": level, "title": getattr(section, "title", "")})
                walk_toc(children, level + 1)
            else:
                toc.append({"level": level, "title": getattr(entry, "title", "")})

    try:
        walk_toc(book.toc)
    except Exception as exc:
        LOG.warning("TOC walk failed: %s", exc)

    # Try to pull typography rules from CSS
    body_font = None
    body_leading = None
    for css_item in css_items:
        try:
            css = css_item.get_content().decode("utf-8", errors="ignore")
            if "body" in css and "font-family" in css and body_font is None:
                for line in css.splitlines():
                    if "font-family" in line:
                        body_font = line.split(":", 1)[-1].strip().rstrip(";")
                        break
            if "line-height" in css and body_leading is None:
                for line in css.splitlines():
                    if "line-height" in line:
                        body_leading = line.split(":", 1)[-1].strip().rstrip(";")
                        break
        except Exception:
            continue

    return {
        "format": "epub",
        "path": str(path.resolve()),
        "sha256": sha256_file(path),
        "size_bytes": path.stat().st_size,
        "document_count": len(doc_items),
        "image_count": len(img_items),
        "css_count": len(css_items),
        "font_count": len(font_items),
        "language": {"bcp47": lang, "confidence": round(lang_conf, 3)},
        "fonts": fonts_seen,
        "images": images_info[:500],
        "toc": toc,
        "body_css": {"font_family": body_font, "line_height": body_leading},
        "title": book.get_metadata("DC", "title"),
        "creator": book.get_metadata("DC", "creator"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    if not args.input.exists():
        LOG.error("Input not found: %s", args.input)
        return 2

    ext = args.input.suffix.lower()
    if ext == ".pdf":
        analysis = analyse_pdf(args.input)
    elif ext == ".epub":
        analysis = analyse_epub(args.input)
    else:
        LOG.error("Unsupported extension: %s (expected .pdf or .epub)", ext)
        return 2

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(analysis, indent=2, ensure_ascii=False), encoding="utf-8")
    LOG.info("Analysis written to %s", args.out)
    print(json.dumps({
        "format": analysis["format"],
        "pages_or_docs": analysis.get("page_count") or analysis.get("document_count"),
        "language": analysis["language"],
        "fonts_seen": len(analysis["fonts"]),
        "images_seen": analysis.get("images_total") or analysis.get("image_count"),
        "blank_page_count": len(analysis.get("blank_page_indices", [])),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
