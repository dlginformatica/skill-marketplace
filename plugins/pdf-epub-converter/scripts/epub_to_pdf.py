#!/usr/bin/env python3
"""EPUB → PDF orchestrator.

Reads the EPUB, assembles a single HTML document with the typography's CSS applied,
then feeds it to WeasyPrint to produce the PDF. Optionally post-processes for PDF/A.

Usage:
    python scripts/epub_to_pdf.py \
        --input book.epub --output book.pdf \
        --typography typography.used.json \
        --output-profile print-ready-pdf|digital-pdf \
        --image-resample-strategy standard|aggressive \
        --allow-upsample 1.0 \
        --workdir /tmp/conv \
        --pdfa-version 2b|none
"""
from __future__ import annotations

import argparse
import json
import logging
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

LOG = logging.getLogger("epub2pdf")


def read_epub_content(epub_path: Path, workdir: Path) -> dict[str, Any]:
    import ebooklib
    from ebooklib import epub
    from lxml import html as lxml_html

    workdir.mkdir(parents=True, exist_ok=True)
    book = epub.read_epub(epub_path)

    images_dir = workdir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    for item in book.get_items_of_type(ebooklib.ITEM_IMAGE):
        out = images_dir / Path(item.get_name()).name
        out.write_bytes(item.get_content())

    body_fragments: list[str] = []
    language = "en-US"
    for item in book.spine:
        if isinstance(item, tuple):
            uid = item[0]
        else:
            uid = item
        doc_item = book.get_item_with_id(uid)
        if not doc_item or doc_item.get_type() != ebooklib.ITEM_DOCUMENT:
            continue
        try:
            root = lxml_html.fromstring(doc_item.get_content())
        except Exception as exc:
            LOG.warning("Skipping %s: %s", doc_item.get_name(), exc)
            continue
        # Rewrite image paths to workdir/images/<basename>
        for img in root.xpath("//img"):
            src = img.get("src", "")
            if src:
                img.set("src", f"images/{Path(src).name}")
        body_node = root.find(".//body")
        if body_node is not None:
            body_fragments.append(lxml_html.tostring(body_node,
                                                     encoding="unicode",
                                                     method="html"))

    title_md = book.get_metadata("DC", "title")
    title = title_md[0][0] if title_md else epub_path.stem
    lang_md = book.get_metadata("DC", "language")
    if lang_md:
        language = lang_md[0][0]

    return {"fragments": body_fragments, "title": title, "language": language,
            "images_dir": str(images_dir)}


def render_css_for_print(typography: dict, output_profile: str) -> str:
    body = typography["body_font"]
    heads = {h["level"]: h for h in typography.get("heading_stack", [])}
    margins = typography.get("margins_mm", {"top": 20, "outer": 18, "bottom": 20, "inner": 22})
    para = typography.get("paragraph", {})
    align = para.get("align", "justify")
    indent = para.get("indent_em", 0)
    hyphenate = "auto" if para.get("hyphenate") else "manual"
    leading_ratio = body["leading_pt"] / max(0.01, body["size_pt"])

    # Page size: A5 for print-ready unless typography hints otherwise; Letter for digital.
    page_size = "A5" if output_profile == "print-ready-pdf" else "A4"

    css = [
        f"@page {{ size: {page_size}; "
        f"margin: {margins['top']}mm {margins['outer']}mm {margins['bottom']}mm {margins['inner']}mm; }}",
        "@page :left { margin-left: %dmm; margin-right: %dmm; }" % (margins["outer"], margins["inner"]),
        "@page :right { margin-left: %dmm; margin-right: %dmm; }" % (margins["inner"], margins["outer"]),
        "@page { @top-center { content: string(chapter-title); } "
        "        @bottom-center { content: counter(page); } }",
        f'body {{ font-family: "{body["family"]}", serif; '
        f'font-size: {body["size_pt"]}pt; line-height: {leading_ratio:.3f}; '
        f'text-align: {align}; hyphens: {hyphenate}; '
        f'orphans: {typography.get("widow_orphan", {}).get("min_lines", 2)}; '
        f'widows: {typography.get("widow_orphan", {}).get("min_lines", 2)}; }}',
        "h1, h2, h3, h4 { page-break-after: avoid; break-after: avoid; }",
        "h1 { string-set: chapter-title content(); }",
    ]
    for lvl in (1, 2, 3, 4):
        if lvl in heads:
            h = heads[lvl]
            css.append(
                f'h{lvl} {{ font-family: "{h["family"]}", sans-serif; '
                f'font-weight: {h.get("weight", 700)}; '
                f'font-size: {h["size_pt"]}pt; '
                f'line-height: {h["leading_pt"] / h["size_pt"]:.3f}; '
                f"margin: 1.5em 0 0.6em; }}"
            )
    css.append(f"p {{ text-indent: {indent}em; margin: 0; }}")
    css.append("p:first-of-type, h1 + p, h2 + p, h3 + p { text-indent: 0; }")
    css.append("figure { break-inside: avoid; page-break-inside: avoid; "
               "margin: 1.2em auto; text-align: center; }")
    css.append("figure img { max-width: 100%; height: auto; }")
    css.append("figcaption { font-size: 0.85em; font-style: italic; margin-top: 0.3em; }")
    return "\n".join(css)


def assemble_html(content: dict[str, Any], typography: dict,
                  output_profile: str) -> str:
    css = render_css_for_print(typography, output_profile)
    body = "\n".join(content["fragments"])
    lang = content["language"]
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8"/>
  <title>{content['title']}</title>
  <style>{css}</style>
</head>
{body}
</html>
"""


def pdf_a_postprocess(pdf_path: Path, version: str) -> None:
    if version == "none":
        return
    try:
        import pikepdf
    except ImportError:
        LOG.warning("pikepdf not installed; skipping PDF/A post-process")
        return
    try:
        with pikepdf.open(pdf_path, allow_overwriting_input=True) as doc:
            with doc.open_metadata() as meta:
                meta["pdfaid:part"] = "2"
                meta["pdfaid:conformance"] = "B"
                meta["dc:title"] = pdf_path.stem
            doc.save(pdf_path, linearize=False)
        LOG.info("PDF/A-%s metadata applied", version)
    except Exception as exc:
        LOG.warning("PDF/A post-process failed: %s", exc)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--typography", required=True, type=Path)
    parser.add_argument("--output-profile", default="digital-pdf",
                        choices=["print-ready-pdf", "digital-pdf"])
    parser.add_argument("--image-resample-strategy", default="standard",
                        choices=["standard", "aggressive"])
    parser.add_argument("--allow-upsample", type=float, default=1.0)
    parser.add_argument("--workdir", type=Path, default=None)
    parser.add_argument("--pdfa-version", default="none", choices=["none", "2b"])
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    workdir = args.workdir or args.output.parent / (args.output.stem + ".work")
    workdir.mkdir(parents=True, exist_ok=True)

    typography = json.loads(args.typography.read_text(encoding="utf-8"))

    content = read_epub_content(args.input, workdir)

    # Resize images before rendering
    images_in = Path(content["images_dir"])
    images_out = workdir / "images_resized"
    if images_in.exists() and any(images_in.iterdir()):
        LOG.info("Resizing images")
        subprocess.call([
            sys.executable, str(Path(__file__).parent / "image_resizer.py"),
            "--input-dir", str(images_in),
            "--output-dir", str(images_out),
            "--profile", args.output_profile,
            "--strategy", args.image_resample_strategy,
            "--allow-upsample", str(args.allow_upsample),
        ])
        shutil.rmtree(images_in)
        shutil.move(images_out, images_in)

    html_text = assemble_html(content, typography, args.output_profile)
    html_file = workdir / "assembled.html"
    html_file.write_text(html_text, encoding="utf-8")
    LOG.info("Assembled HTML written to %s", html_file)

    from weasyprint import HTML  # type: ignore

    HTML(string=html_text, base_url=str(workdir)).write_pdf(args.output)
    LOG.info("PDF written to %s", args.output)

    pdf_a_postprocess(args.output, args.pdfa_version)

    return 0


if __name__ == "__main__":
    sys.exit(main())
