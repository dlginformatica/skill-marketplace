#!/usr/bin/env python3
"""PDF -> Fixed-Layout EPUB 3 (image-based) converter.

Each PDF page is rasterized as a high-DPI JPG and embedded in an XHTML
page with exact viewport metadata. This is the universally compatible
FXL format (Apple Books, Kindle, Calibre, Adobe Digital Editions all
support it the same way). Visual fidelity is 1:1 with the source PDF.
Trade-off: text is not selectable (raster image), but all reading-position
features and bookmarks work.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sys
import zipfile
from pathlib import Path

import fitz

LOG = logging.getLogger("fxl_img_pdf2epub")


def page_xhtml(page_idx: int, jpg_filename: str, w_px: int, h_px: int, lang: str) -> str:
    """Image-only XHTML page with exact viewport sized to the source page."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"
      lang="{lang}" xml:lang="{lang}">
<head>
  <meta charset="UTF-8"/>
  <title>Pagina {page_idx}</title>
  <meta name="viewport" content="width={w_px}, height={h_px}"/>
  <style>
    html, body {{ margin: 0; padding: 0; background: #fff; height: 100%; }}
    .page {{ width: 100%; height: 100%; }}
    .page img {{ display: block; width: 100%; height: 100%; }}
  </style>
</head>
<body>
  <div class="page"><img src="../images/page-{page_idx:03d}.jpg" alt="Pagina {page_idx}"/></div>
</body>
</html>"""


def build(input_pdf: Path, output: Path, title: str, author: str,
          language: str = "it", dpi: int = 150, jpeg_quality: int = 88) -> None:
    doc = fitz.open(input_pdf)
    n_pages = len(doc)
    LOG.info("Source: %d pages", n_pages)

    # Use first page dimensions to declare nominal viewport (in px at chosen DPI)
    page0 = doc[0]
    scale = dpi / 72.0
    w_px = int(round(page0.rect.width * scale))
    h_px = int(round(page0.rect.height * scale))
    LOG.info("Viewport: %dx%d px @ %d DPI", w_px, h_px, dpi)

    # Render every page as JPG bytes
    page_jpgs: list[bytes] = []
    for i in range(n_pages):
        pix = doc[i].get_pixmap(dpi=dpi)
        page_jpgs.append(pix.tobytes("jpeg", jpg_quality=jpeg_quality))
        if (i + 1) % 20 == 0:
            LOG.info("Rendered %d/%d pages", i + 1, n_pages)
    LOG.info("All %d pages rendered", n_pages)

    # Cover image is page 1
    cover_jpg = page_jpgs[0]
    doc.close()

    book_uid = "urn:uuid:" + hashlib.md5(title.encode()).hexdigest()

    manifest_items = [
        '<item id="cover-img" href="images/cover.jpg" media-type="image/jpeg" properties="cover-image"/>',
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
    ]
    spine_items = []
    for i in range(n_pages):
        idx = i + 1
        manifest_items.append(
            f'<item id="page-{idx:03d}" href="text/page-{idx:03d}.xhtml" media-type="application/xhtml+xml"/>'
        )
        manifest_items.append(
            f'<item id="img-{idx:03d}" href="images/page-{idx:03d}.jpg" media-type="image/jpeg"/>'
        )
        spine_items.append(f'<itemref idref="page-{idx:03d}"/>')

    nav_links = ''.join(
        f'<li><a href="text/page-{i+1:03d}.xhtml">Pagina {i+1}</a></li>'
        for i in range(n_pages)
    )
    nav_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"
      lang="{language}" xml:lang="{language}">
<head><meta charset="UTF-8"/><title>Indice</title></head>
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
    <meta name="original-resolution" content="{w_px}x{h_px}"/>
    <meta name="fixed-layout" content="true"/>
    <meta name="orientation-lock" content="portrait"/>
    <meta name="book-type" content="comic"/>
  </metadata>
  <manifest>
    {''.join(manifest_items)}
  </manifest>
  <spine>
    {''.join(spine_items)}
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
        z.writestr(zipfile.ZipInfo('mimetype'), 'application/epub+zip',
                   compress_type=zipfile.ZIP_STORED)
        z.writestr('META-INF/container.xml', container)
        z.writestr('EPUB/content.opf', opf)
        z.writestr('EPUB/nav.xhtml', nav_xhtml)
        z.writestr('EPUB/images/cover.jpg', cover_jpg)
        for i in range(n_pages):
            idx = i + 1
            z.writestr(f'EPUB/images/page-{idx:03d}.jpg', page_jpgs[i])
            z.writestr(f'EPUB/text/page-{idx:03d}.xhtml',
                       page_xhtml(idx, f'page-{idx:03d}.jpg', w_px, h_px, language))

    LOG.info("FXL image-based EPUB written: %s (%.1f MB)",
             output, output.stat().st_size / 1e6)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--title", default="")
    ap.add_argument("--author", default="")
    ap.add_argument("--language", default="it")
    ap.add_argument("--dpi", type=int, default=150,
                    help="Page render DPI (150 default; 200 for retina, 110 for compact)")
    ap.add_argument("--jpeg-quality", type=int, default=88)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    title = args.title or args.input.stem
    author = args.author or "Autore sconosciuto"
    build(args.input, args.output, title, author, args.language,
          dpi=args.dpi, jpeg_quality=args.jpeg_quality)
    print(json.dumps({"output": str(args.output), "size_bytes": args.output.stat().st_size},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
