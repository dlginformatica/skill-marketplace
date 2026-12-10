#!/usr/bin/env python3
"""PDF -> Fixed-Layout EPUB 3 (FXL) converter.

Each PDF page becomes one EPUB page rendered as inline SVG, preserving
visual layout 1:1 with the source. Text is selectable (SVG <text>),
images are embedded as base64 inside the SVG. The OPF manifest declares
`rendition:layout=pre-paginated` so EPUB readers display each XHTML
page at its native size without reflow.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import logging
import sys
import zipfile
from pathlib import Path

import fitz

LOG = logging.getLogger("fxl_pdf2epub")


def page_to_xhtml_svg(page, page_w_pt, page_h_pt, page_idx, lang):
    """Return an XHTML string with an inline SVG of the page."""
    svg = page.get_svg_image(text_as_path=False)
    # PyMuPDF returns SVG with proper viewBox; we wrap it in an XHTML page
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"
      lang="{lang}" xml:lang="{lang}">
<head>
  <meta charset="UTF-8"/>
  <title>Pagina {page_idx}</title>
  <meta name="viewport" content="width={page_w_pt}, height={page_h_pt}"/>
  <style>
    html, body {{ margin: 0; padding: 0; background: #fff; }}
    svg {{ display: block; width: 100%; height: 100vh; }}
  </style>
</head>
<body>
{svg}
</body>
</html>"""


def build_fxl_epub(pdf_path: Path, output: Path, title: str, author: str, language: str = "it"):
    doc = fitz.open(pdf_path)
    n_pages = len(doc)
    LOG.info("Source has %d pages", n_pages)

    # Use first page dimensions as the EPUB nominal size
    page0 = doc[0]
    page_w_pt = round(page0.rect.width)
    page_h_pt = round(page0.rect.height)
    LOG.info("Page size: %dx%d pt", page_w_pt, page_h_pt)

    # Render each page as SVG XHTML
    pages_xhtml = []
    for i in range(n_pages):
        p = doc[i]
        x = page_to_xhtml_svg(p, page_w_pt, page_h_pt, i + 1, language)
        pages_xhtml.append(x)
    LOG.info("Rendered %d SVG pages", n_pages)

    # Render cover as a small JPG so the reader has a thumbnail
    cover_pix = doc[0].get_pixmap(dpi=110)
    cover_jpg = cover_pix.tobytes("jpeg")
    doc.close()

    book_uid = "urn:uuid:" + hashlib.md5(title.encode()).hexdigest()

    # Build manifest, spine, nav
    manifest_items = ['<item id="cover-img" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/>']
    for i in range(n_pages):
        manifest_items.append(
            f'<item id="page-{i+1:03d}" href="text/page-{i+1:03d}.xhtml" '
            f'media-type="application/xhtml+xml" properties="svg"/>'
        )
    manifest_items.append('<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>')

    spine_items = ''.join(
        f'<itemref idref="page-{i+1:03d}" properties="page-spread-{"left" if (i+1)%2==0 else "right"}"/>'
        for i in range(n_pages)
    )

    # nav.xhtml with chapter list
    nav_links = ''.join(
        f'<li><a href="text/page-{i+1:03d}.xhtml">Pagina {i+1}</a></li>'
        for i in range(n_pages)
    )
    nav_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"
      lang="{language}" xml:lang="{language}">
<head><title>Indice</title></head>
<body>
<nav epub:type="toc" id="toc"><h1>Indice</h1><ol>{nav_links}</ol></nav>
</body>
</html>"""

    opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid"
         prefix="rendition: http://www.idpf.org/vocab/rendition/#">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="bookid">{book_uid}</dc:identifier>
    <dc:title>{title}</dc:title>
    <dc:creator>{author}</dc:creator>
    <dc:language>{language}</dc:language>
    <dc:date>2026-04-26</dc:date>
    <meta property="dcterms:modified">2026-04-26T00:00:00Z</meta>
    <meta property="rendition:layout">pre-paginated</meta>
    <meta property="rendition:orientation">portrait</meta>
    <meta property="rendition:spread">none</meta>
    <meta name="cover" content="cover-img"/>
  </metadata>
  <manifest>
    {''.join(manifest_items)}
  </manifest>
  <spine>
    {spine_items}
  </spine>
</package>"""

    container = """<?xml version="1.0" encoding="UTF-8"?>
<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container" version="1.0">
  <rootfiles>
    <rootfile full-path="EPUB/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>"""

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as z:
        # mimetype must be FIRST and uncompressed
        z.writestr(zipfile.ZipInfo('mimetype'), 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
        z.writestr('META-INF/container.xml', container)
        z.writestr('EPUB/content.opf', opf)
        z.writestr('EPUB/nav.xhtml', nav_xhtml)
        z.writestr('EPUB/cover.jpg', cover_jpg)
        for i, xh in enumerate(pages_xhtml):
            z.writestr(f'EPUB/text/page-{i+1:03d}.xhtml', xh)

    LOG.info("FXL EPUB written: %s (%.1f MB)", output, output.stat().st_size / 1e6)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--title", default="")
    ap.add_argument("--author", default="")
    ap.add_argument("--language", default="it")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    title = args.title or args.input.stem
    author = args.author or "Autore sconosciuto"
    build_fxl_epub(args.input, args.output, title, author, args.language)
    print(json.dumps({"output": str(args.output), "size_bytes": args.output.stat().st_size},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
