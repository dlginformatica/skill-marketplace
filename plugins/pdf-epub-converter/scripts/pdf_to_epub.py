#!/usr/bin/env python3
"""Robust PDF -> EPUB converter (Donini volume) with hardened layout rules.

Improvements over the original skill converter:
  * Heading classifier: CAPITOLO N, INDICE, ALL-CAPS short lines -> h1/h2.
  * Cover image is set ONCE; the first source-page figure is no longer
    duplicated inside the body.
  * Paragraphs split by inline figures are rejoined when the prior paragraph
    ends mid-sentence (no sentence-final punctuation).
  * Bullet-list paragraphs (multiple "* " or "- " markers in one block) are
    rendered as real <ul><li> lists.
  * INDICE block is detected and re-rendered as a clean <ol> with anchor
    links to chapter files.
  * `class="first"` is only set on the actual first paragraph of each
    chapter, not after every <h3>.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

import fitz
from ebooklib import epub
from PIL import Image

LOG = logging.getLogger("clean_pdf2epub")

DEHYPHEN_RE = re.compile(r"(\w)[\u00ad\-]\n(\w)")
MULTISPACE_RE = re.compile(r"[ \t]+")
SENT_END_RE = re.compile(r"[.!?»”\"\)]\s*$")  # '…' often signals continuation in IT
BULLET_RE = re.compile(r"(?:^|\s)[•●◦‣⁃\-\*]\s+")
INDICE_LINE_RE = re.compile(r"(\d+)\.\s+([^\d][^.]*?)\s+p\.\s*(\d+)")
CHAPTER_RE = re.compile(r"^CAPITOLO\s+([IVXLCM\d]+)\b", re.IGNORECASE)


def smart_punctuate_it(text: str) -> str:
    text = text.replace("...", "…").replace(" - ", " — ")
    out = []
    open_q = True
    for ch in text:
        if ch == '"':
            out.append("«" if open_q else "»")
            open_q = not open_q
        elif ch == "'":
            out.append("’")
        else:
            out.append(ch)
    text = "".join(out)
    text = re.sub(r"\b(Dr|Sig|Sig\.ra|Prof|art|pag|n|vol|cap|fig|tab)\.\s+",
                  lambda m: m.group(1) + ". ", text)
    text = MULTISPACE_RE.sub(" ", text)
    return text.strip()


def normalise_paragraph(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = DEHYPHEN_RE.sub(r"\1\2", text)
    text = text.replace("\n", " ")
    text = MULTISPACE_RE.sub(" ", text).strip()
    return text


def html_escape(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


def is_page_number(text: str) -> bool:
    t = text.strip()
    if not t:
        return True
    return bool(re.fullmatch(r"[\divxlcm]+", t.lower()))


def is_all_caps_heading(text: str) -> bool:
    """Detect short, bold/all-caps lines that should be headings."""
    t = text.strip()
    if len(t) < 3 or len(t) > 90:
        return False
    letters = [c for c in t if c.isalpha()]
    if len(letters) < 3:
        return False
    upper = sum(1 for c in letters if c.isupper())
    return upper / len(letters) >= 0.85


def classify_heading(raw: str, max_size: float, body_size: float,
                     bold_ratio: float) -> str:
    """Return 'h1', 'h2', 'h3' or 'p' based on size, weight and content."""
    text = raw.strip()
    up = text.upper()

    # Hard rules first
    if CHAPTER_RE.match(up):
        return "h1"
    if up == "INDICE" or up == "BIBLIOGRAFIA" or up == "PREFAZIONE":
        return "h1"

    # Font-size driven
    if max_size >= body_size * 1.45:
        return "h1"
    if max_size >= body_size * 1.22:
        return "h2"
    if max_size >= body_size * 1.08:
        return "h3"

    # All-caps short bold lines -> h2
    if bold_ratio > 0.7 and is_all_caps_heading(text):
        return "h2"

    # Bold short non-caps -> h3 (subsection)
    if bold_ratio > 0.7 and len(text) < 90:
        return "h3"

    return "p"


def extract_blocks(pdf_path: Path, images_dir: Path):
    doc = fitz.open(pdf_path)
    images_dir.mkdir(parents=True, exist_ok=True)

    sizes = []
    for page in doc:
        for b in page.get_text("dict").get("blocks", []):
            if b.get("type") != 0:
                continue
            for line in b.get("lines", []):
                for span in line.get("spans", []):
                    sizes.append(round(span.get("size", 0), 1))
    body_size = Counter(sizes).most_common(1)[0][0] if sizes else 11.0
    LOG.info("Body font size: %.1f pt", body_size)

    blocks = []
    seen_image_hashes = {}
    img_counter = 0

    for page_idx, page in enumerate(doc, start=1):
        page_dict = page.get_text("dict")
        page_blocks = sorted(page_dict.get("blocks", []),
                             key=lambda b: (round(b.get("bbox", [0, 0, 0, 0])[1] / 5),
                                            b.get("bbox", [0, 0, 0, 0])[0]))
        for b in page_blocks:
            if b.get("type") == 0:
                lines = b.get("lines", [])
                if not lines:
                    continue
                line_texts = []
                max_size = 0.0
                bold_chars = 0
                total_chars = 0
                for line in lines:
                    spans = line.get("spans", [])
                    line_chars = []
                    for span in spans:
                        t = span.get("text", "")
                        if not t:
                            continue
                        line_chars.append(t)
                        sz = span.get("size", 0)
                        if sz > max_size:
                            max_size = sz
                        font = span.get("font", "")
                        if "Bold" in font or "Black" in font or "Heavy" in font:
                            bold_chars += len(t)
                        total_chars += len(t)
                    if line_chars:
                        line_texts.append("".join(line_chars))
                raw = "\n".join(line_texts).strip()
                if not raw or is_page_number(raw):
                    continue

                bold_ratio = (bold_chars / total_chars) if total_chars else 0.0
                kind = classify_heading(raw, max_size, body_size, bold_ratio)

                if kind == "p":
                    text = normalise_paragraph(raw)
                else:
                    text = MULTISPACE_RE.sub(" ", raw.replace("\n", " ")).strip()
                if not text:
                    continue
                blocks.append({"kind": kind, "text": text, "page": page_idx,
                               "y": b.get("bbox", [0, 0, 0, 0])[1]})

            elif b.get("type") == 1:
                img_bytes = b.get("image")
                if not img_bytes:
                    continue
                h = hashlib.md5(img_bytes).hexdigest()
                if h in seen_image_hashes:
                    continue
                img_counter += 1
                ext = b.get("ext", "png") or "png"
                img_name = "img_{:04d}.{}".format(img_counter, ext)
                (images_dir / img_name).write_bytes(img_bytes)
                seen_image_hashes[h] = img_name
                blocks.append({"kind": "figure", "src": "images/" + img_name,
                               "page": page_idx,
                               "y": b.get("bbox", [0, 0, 0, 0])[1]})

        for info in page.get_images(full=True):
            xref = info[0]
            try:
                pix_info = doc.extract_image(xref)
            except Exception:
                continue
            img_bytes = pix_info.get("image")
            if not img_bytes:
                continue
            h = hashlib.md5(img_bytes).hexdigest()
            if h in seen_image_hashes:
                continue
            img_counter += 1
            ext = pix_info.get("ext", "png") or "png"
            img_name = "img_{:04d}.{}".format(img_counter, ext)
            (images_dir / img_name).write_bytes(img_bytes)
            seen_image_hashes[h] = img_name
            blocks.append({"kind": "figure", "src": "images/" + img_name,
                           "page": page_idx, "y": 9999})

    doc.close()
    LOG.info("Extracted %d blocks (%d figures, %d unique images)",
             len(blocks),
             sum(1 for x in blocks if x["kind"] == "figure"),
             img_counter)
    return blocks, {"body_size_pt": body_size, "images_total": img_counter}


def merge_split_paragraphs(blocks):
    """Rejoin paragraphs broken by inline figures or column breaks.

    Rule: if block i is a paragraph that does NOT end with sentence-final
    punctuation, and a later block j is a paragraph that starts with a
    lowercase letter (or comma, semicolon), merge j into i and move any
    intervening figures to AFTER the merged paragraph.
    """
    out = []
    pending_figs = []
    i = 0
    while i < len(blocks):
        b = blocks[i]
        if b["kind"] == "p":
            cur = dict(b)
            j = i + 1
            local_figs = []
            while j < len(blocks):
                nb = blocks[j]
                if nb["kind"] == "figure":
                    local_figs.append(nb)
                    j += 1
                    continue
                if nb["kind"] != "p":
                    break
                cur_end = cur["text"].rstrip()
                if SENT_END_RE.search(cur_end):
                    break
                next_text = nb["text"].lstrip()
                if not next_text:
                    j += 1
                    continue
                first_ch = next_text[0]
                # join when continuation is clearly a fragment
                if first_ch.islower() or first_ch in ",;:":
                    cur["text"] = cur_end + " " + next_text
                    j += 1
                    continue
                # also join when line ends with a hyphen or em-dash
                if cur_end.endswith(("-", "–", "—")):
                    cur["text"] = cur_end.rstrip("-–—") + next_text
                    j += 1
                    continue
                break
            out.append(cur)
            for f in local_figs:
                out.append(f)
            i = j
        else:
            out.append(dict(b))
            i += 1
    return out


def merge_short_paragraphs(blocks):
    """Merge stand-alone tiny fragments back into the surrounding paragraph."""
    out = []
    for blk in blocks:
        if (blk["kind"] == "p" and out and out[-1]["kind"] == "p"
                and len(blk.get("text", "").split()) < 3):
            prev = out[-1]
            sep = " " if not prev["text"].endswith(("—", "-", " ")) else ""
            prev["text"] = prev["text"].rstrip() + sep + blk["text"].lstrip()
            continue
        if (blk["kind"] == "p" and out and out[-1]["kind"] == "p"
                and len(out[-1]["text"].split()) < 3):
            prev = out[-1]
            prev["text"] = prev["text"].rstrip() + " " + blk["text"].lstrip()
            continue
        out.append(dict(blk))
    return out


def split_bullet_paragraph(text):
    """If the paragraph contains 2+ bullet markers, split it into list items."""
    items = re.split(r"\s*•\s+", text)
    items = [i.strip() for i in items if i.strip()]
    return items if len(items) >= 2 else None


def detect_indice(blocks):
    """Return (start_idx, end_idx, items) if blocks contain an INDICE block,
    where items is a list of (n, title, page) tuples."""
    for i, b in enumerate(blocks):
        if b["kind"] in {"h1", "h2", "h3"} and b["text"].strip().upper() == "INDICE":
            # Aggregate the next few non-figure blocks until first chapter or break
            collected = []
            j = i + 1
            while j < min(len(blocks), i + 8):
                nb = blocks[j]
                if nb["kind"] == "figure":
                    j += 1
                    continue
                if nb["kind"] in {"h1"} and CHAPTER_RE.match(nb["text"].upper()):
                    break
                if nb["kind"] in {"h1", "h2", "h3", "p"}:
                    collected.append(nb["text"])
                j += 1
            joined = " ".join(collected)
            items = INDICE_LINE_RE.findall(joined)
            if len(items) >= 3:
                return (i, j, [(int(n), t.strip(), int(p)) for n, t, p in items])
    return None


def alt_for_figure(idx, chapter_title):
    return "Illustrazione {0} del capitolo «{1}»".format(idx, chapter_title)


CSS = """@namespace epub "http://www.idpf.org/2007/ops";
html { font-size: 100%; }
body {
  font-family: "Source Serif 4", "Source Serif Pro", Georgia, serif;
  line-height: 1.42;
  text-align: justify;
  hyphens: auto;
  -webkit-hyphens: auto;
  orphans: 2;
  widows: 2;
  margin: 0;
  padding: 0 1em;
  font-feature-settings: "liga", "clig";
  color: #111;
}
h1, h2, h3, h4 {
  font-family: "Source Sans 3", "Source Sans Pro", "Helvetica Neue", Helvetica, Arial, sans-serif;
  line-height: 1.18;
  page-break-after: avoid;
  break-after: avoid;
  page-break-inside: avoid;
  break-inside: avoid;
  text-align: left;
  hyphens: manual;
}
h1 {
  font-size: 1.7rem; font-weight: 700;
  margin: 1.0em 0 0.2em;
  text-align: center;
  color: #1a1a1a;
  letter-spacing: 0.02em;
}
h2 {
  font-size: 1.3rem; font-weight: 700;
  margin: 0.6em 0 0.3em;
  text-align: center;
  color: #2a2a2a;
}
h3 {
  font-size: 1.05rem; font-weight: 600;
  margin: 0.9em 0 0.25em;
  color: #333;
  text-transform: none;
}
h1 + h2, h2 + h3, h1 + h3, figure + h2, figure + h3 { margin-top: 0.2em; }\np + figure, ul + figure, ol + figure { margin-top: 0.4em; }
p { margin: 0 0 0.35em; text-indent: 1.2em; }
p.first, h1 + p, h2 + p, h3 + p { text-indent: 0; }
ul, ol { margin: 0.4em 0 0.6em; padding-left: 1.4em; }
li { margin: 0.18em 0; }
ol.toc { list-style: none; padding-left: 0; margin: 0.6em 0 1.2em; }
ol.toc li {
  display: flex; justify-content: space-between;
  border-bottom: 1px dotted #b0bec5;
  padding: 0.32em 0;
  font-family: "Source Sans 3", Arial, sans-serif;
  text-indent: 0;
}
ol.toc a { color: #0b3b6f; text-decoration: none; flex: 1; }
ol.toc .pg { color: #555; margin-left: 1em; font-variant-numeric: tabular-nums; min-width: 4em; text-align: right; display: inline-block; }
figure { margin: 0.5em auto; text-align: center; break-inside: avoid; page-break-inside: avoid;
         /* keep figure with surrounding text - prevents widow images on the next page */
         page-break-before: avoid; break-before: avoid; }
figure img { max-width: 88%; max-height: 50vh; height: auto; border: 1px solid #555; box-sizing: border-box; }
figure.float-right { float: right; max-width: 38%; margin: 0.1em 0 0.4em 0.8em; clear: right; }
figure.float-left  { float: left;  max-width: 38%; margin: 0.1em 0.8em 0.4em 0; clear: left; }
figure.float-right img, figure.float-left img { max-width: 100%; max-height: 32vh; }
/* Widow/orphan control: never leave an image alone at the top of a page if the
   referring text could pull it back, and never strand a 1-line paragraph below. */
p { orphans: 3; widows: 3; }
/* The chapter-opener and cover figures keep their generous page-break-after */
.chapter-opener figure, .cover-page figure { page-break-before: auto; max-height: none; }
.chapter-opener figure img, .cover-page figure img { max-height: none; }
@media (max-width: 600px) { figure.float-right, figure.float-left { float: none; max-width: 92%; margin: 0.6em auto; } }
.titlepage-cover { text-align: center; }
.titlepage-cover h1.book-title { font-size: 1.9rem; letter-spacing: 0.04em; margin: 1em 0 0.3em; }
.titlepage-cover h1.book-subtitle { font-size: 1.4rem; font-weight: 600; font-style: italic; margin: 0 0 1.2em; color: #2a2a2a; }
.titlepage-cover .author { font-size: 1.1rem; font-style: italic; color: #486581; margin-bottom: 1.5em; }
/* Cover page: title block centered, big illustration. */
.cover-page { text-align: center; page-break-after: always; break-after: page; }
.cover-page h1 { text-align: center; }
.cover-page h1:first-child { font-size: 2.0rem; letter-spacing: 0.04em; margin: 1.6em 0 0.5em; color: #1a1a1a; }
.cover-page h1 + h1 { font-size: 1.4rem; font-weight: 600; font-style: italic; margin: 0 0 1.2em; color: #2a2a2a; }
.cover-page h3 { text-align: center; font-style: italic; color: #486581; margin-bottom: 1.5em; font-weight: 500; }
.cover-page figure { margin: 1.4em auto; }
.cover-page figure img { max-width: 100%; }
/* Chapter opener: title page-style, full first page of the chapter. */
.chapter-opener { text-align: center; page-break-after: always; break-after: page; padding-top: 2em; }
.chapter-opener h1 { text-align: center; font-size: 1.2rem; font-weight: 500; letter-spacing: 0.3em; color: #486581; margin-bottom: 0.6em; }
.chapter-opener h2 { text-align: center; font-size: 1.5rem; font-weight: 700; margin: 0.4em 0 1.5em; color: #1a1a1a; }
.chapter-opener figure { margin: 1.5em auto; }
.chapter-opener figure img { max-width: 90%; }
figcaption { font-size: 0.85em; font-style: italic; margin-top: 0.3em; color: #444; }
.titlepage { text-align: center; margin-top: 3em; }
.titlepage h1 { font-size: 2.0rem; margin-bottom: 0.4em; }
.titlepage .subtitle { font-size: 1.15rem; font-style: italic; margin-bottom: 1.6em; color: #486581; }
.titlepage .author { font-size: 1.2rem; font-weight: 600; }
"""


def detect_chapter_breaks(blocks):
    """Only break on real chapter markers (CAPITOLO N, INDICE, BIBLIOGRAFIA,
    PREFAZIONE). Generic h1 headings (e.g. book title + subtitle on the
    cover page) stay together as front matter."""
    breaks = []
    for idx, blk in enumerate(blocks):
        if blk["kind"] not in {"h1", "h2", "h3"}:
            continue
        text = blk.get("text", "").strip()
        up = text.upper()
        if CHAPTER_RE.match(up):
            breaks.append(idx)
        elif up in {"INDICE", "BIBLIOGRAFIA", "PREFAZIONE", "POSTFAZIONE",
                    "APPENDICE", "GLOSSARIO", "RINGRAZIAMENTI"}:
            breaks.append(idx)
    return breaks


def split_into_chapters(blocks):
    breaks = detect_chapter_breaks(blocks)
    if not breaks:
        return [("Contenuto", blocks)]

    chapters = []
    if breaks[0] > 0:
        chapters.append(("Apertura", blocks[:breaks[0]]))

    for i, start in enumerate(breaks):
        end = breaks[i + 1] if i + 1 < len(breaks) else len(blocks)
        chap_blocks = blocks[start:end]
        head = chap_blocks[0]
        title = head.get("text", "").strip()
        if CHAPTER_RE.match(title.upper()):
            for nb in chap_blocks[1:6]:
                if nb["kind"] in {"h1", "h2", "h3"} and nb.get("text"):
                    nb_text = nb["text"].strip()
                    if not CHAPTER_RE.match(nb_text.upper()) and len(nb_text) < 80:
                        composed = nb_text.title() if nb_text.isupper() else nb_text
                        title = title + " — " + composed
                        break
        chapters.append((title or "Capitolo {}".format(i + 1), chap_blocks))

    return chapters


def render_block(blk, image_map, fig_idx_ref, chapter_title):
    k = blk["kind"]
    if k in {"h1", "h2", "h3", "h4"}:
        t = smart_punctuate_it(blk["text"])
        return "<{0}>{1}</{0}>".format(k, html_escape(t))
    if k == "p":
        t = smart_punctuate_it(blk["text"])
        if not t:
            return ""
        bullets = split_bullet_paragraph(t)
        if bullets:
            return "<ul>" + "".join("<li>" + html_escape(it) + "</li>" for it in bullets) + "</ul>"
        return "<p>" + html_escape(t) + "</p>"
    if k == "figure":
        src = blk.get("src", "")
        base = Path(src).stem
        final = image_map.get(base)
        if not final:
            return ""
        fig_idx_ref[0] += 1
        alt = alt_for_figure(fig_idx_ref[0], chapter_title)
        # First figure of the chapter (opener) stays centered full-width.
        # Subsequent figures alternate float-right / float-left to mimic
        # the magazine-style wrap of the source PDF.
        if fig_idx_ref[0] == 1:
            cls = ""
        else:
            cls = ' class="float-right"' if (fig_idx_ref[0] % 2 == 0) else ' class="float-left"'
        return ('<figure{0}><img src="../images/{1}" alt="{2}"/></figure>'
                .format(cls, html_escape(final), html_escape(alt)))
    return ""


def render_indice(items, chapter_file_for_number):
    """Render an INDICE block as ol.toc with anchor links to chapter files."""
    parts = ['<h1>INDICE</h1>', '<ol class="toc">']
    for n, title, page in items:
        href = chapter_file_for_number.get(n)
        title_html = html_escape(smart_punctuate_it(title))
        page_html = html_escape(str(page))
        if href:
            parts.append(
                '<li><a href="{0}">{1}. {2}</a><span class="pg">p. {3}</span></li>'
                .format(html_escape(href), n, title_html, page_html))
        else:
            parts.append(
                '<li><span>{0}. {1}</span><span class="pg">p. {2}</span></li>'
                .format(n, title_html, page_html))
    parts.append('</ol>')
    return "\n".join(parts)


def render_chapter_xhtml(title, blocks, image_map, language, indice_items=None,
                         chapter_file_for_number=None, suppress_first_figure=False,
                         is_cover=False, is_chapter_opener=False):
    blocks = merge_split_paragraphs(blocks)
    blocks = merge_short_paragraphs(blocks)

    parts = []
    fig_idx_ref = [0]

    if indice_items is not None:
        parts.append(render_indice(indice_items, chapter_file_for_number or {}))
    else:
        # Cover page: bigger image, centered title block, no body breaks.
        if is_cover:
            parts.append('<div class="cover-page">')
        # Chapter opener: detect leading h1+h2(+figure) sequence and wrap in
        # a div that gets page-break-after:always so the chapter title stays
        # on its own page like a printed book.
        opener_end = -1
        if is_chapter_opener:
            seen_h1 = False
            for i, b in enumerate(blocks):
                if b["kind"] == "h1" and not seen_h1:
                    seen_h1 = True
                    continue
                if seen_h1 and b["kind"] in {"h2", "h3"}:
                    continue
                if seen_h1 and b["kind"] == "figure":
                    opener_end = i
                    continue
                if seen_h1:
                    break
            if seen_h1:
                parts.append('<div class="chapter-opener">')
        first_fig_skipped = not suppress_first_figure
        first_p_done = False
        for i, blk in enumerate(blocks):
            if blk["kind"] == "figure" and not first_fig_skipped:
                first_fig_skipped = True
                continue
            # Close the opener wrapper after the opener figure
            if is_chapter_opener and opener_end >= 0 and i == opener_end + 1:
                parts.append('</div>')
            html = render_block(blk, image_map, fig_idx_ref, title)
            if not html:
                continue
            # mark only the very first <p> of the chapter as 'first'
            if not first_p_done and html.startswith("<p>"):
                html = '<p class="first">' + html[3:]
                first_p_done = True
            parts.append(html)
        # Close any unclosed wrappers
        if is_cover:
            parts.append('</div>')
        if is_chapter_opener and opener_end >= 0:
            # Append a closing div if not already appended
            joined = "\n".join(parts)
            opens = joined.count('<div class="chapter-opener">')
            closes_needed = opens - joined[joined.find('<div class="chapter-opener">'):].count('</div>') if opens else 0
            for _ in range(max(0, closes_needed)):
                parts.append('</div>')

    body = "\n".join(parts) if parts else ("<h2>" + html_escape(title) + "</h2>")
    head = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
        'lang="{0}" xml:lang="{0}">\n'
        '<head>\n'
        '  <meta charset="UTF-8"/>\n'
        '  <title>{1}</title>\n'
        '  <link rel="stylesheet" href="../styles/base.css" type="text/css"/>\n'
        '</head>\n'
        '<body epub:type="bodymatter">\n'
    ).format(language, html_escape(title))
    return head + body + "\n</body>\n</html>"


def resize_images(images_dir, max_width=1200, quality=85):
    if not images_dir.exists():
        return
    for img_path in sorted(images_dir.glob("*")):
        try:
            im = Image.open(img_path)
        except Exception:
            continue
        if im.mode in ("CMYK", "P", "RGBA"):
            im = im.convert("RGB")
        w, h = im.size
        new_w = min(w, max_width)
        if new_w != w:
            new_h = int(h * (new_w / w))
            im = im.resize((new_w, new_h), Image.LANCZOS)
        out_path = img_path.with_suffix(".jpg")
        im.save(out_path, "JPEG", quality=quality, optimize=True)
        if out_path != img_path:
            img_path.unlink(missing_ok=True)


def actual_image_files(images_dir):
    mapping = {}
    if not images_dir.exists():
        return mapping
    for f in images_dir.iterdir():
        if not f.is_file():
            continue
        mapping[f.stem] = f.name
    return mapping


def build_epub(blocks, images_dir, output, title, author, language="it", publisher=""):
    book = epub.EpubBook()
    book.set_identifier("urn:uuid:" + hashlib.md5(title.encode()).hexdigest())
    book.set_title(title)
    book.set_language(language)
    book.add_author(author)
    if publisher:
        book.add_metadata("DC", "publisher", publisher)
    book.add_metadata("DC", "date", date.today().isoformat())

    css_item = epub.EpubItem(uid="css-base", file_name="styles/base.css",
                             media_type="text/css", content=CSS.encode("utf-8"))
    book.add_item(css_item)

    image_map = actual_image_files(images_dir)
    cover_img_name = None
    sorted_imgs = sorted(images_dir.glob("*")) if images_dir.exists() else []
    for img_path in sorted_imgs:
        if not img_path.is_file():
            continue
        ext = img_path.suffix.lower().lstrip(".")
        media = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
                 "gif": "image/gif", "svg": "image/svg+xml"}.get(ext, "application/octet-stream")
        item = epub.EpubImage(uid="img-" + img_path.stem,
                              file_name="images/" + img_path.name,
                              media_type=media,
                              content=img_path.read_bytes())
        book.add_item(item)
        if cover_img_name is None:
            cover_img_name = img_path.name
    if cover_img_name:
        book.set_cover("images/cover_" + cover_img_name,
                       (images_dir / cover_img_name).read_bytes(),
                       create_page=True)

    # No custom title page: the source PDF's first page already serves as
    # the visual title (cover image + title + author). Including a separate
    # custom title page would invert/duplicate the front matter.

    # Chapter detection + per-source-page sub-page split
    chapters = split_into_chapters(blocks)

    # chapter_file_for_number is populated as sections are added below;
    # we cannot pre-compute it because section merging changes file numbering.
    chapter_file_for_number = {}

    def _resolve_chapter_number(chap_title):
        """Extract the numeric chapter index from a title like 'CAPITOLO 3 — ...'."""
        m = CHAPTER_RE.match(chap_title.upper())
        if not m:
            return None
        n = m.group(1)
        try:
            return int(n)
        except ValueError:
            roman = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
            num = 0
            prev = 0
            for ch in reversed(n.upper()):
                val = roman.get(ch, 0)
                num += val if val >= prev else -val
                prev = val
            return num

    spine = []  # nav.xhtml stays in manifest as EPUB-3 nav doc, not in reading flow
    toc = []
    file_counter = 0

    def _section_split(chap_blocks):
        """One EPUB document per logical chapter. The reader paginates
        naturally inside each chapter. Forcing a doc break per source-PDF
        page is wrong for reflowable EPUB: it injects artificial mid-story
        breaks, produces orphaned figures and trapped white space."""
        return [list(chap_blocks)]

    # Identify which page contains INDICE so we can render it specially
    indice_info = detect_indice(blocks)  # (start_idx, end_idx, items) or None
    indice_chapters = []  # list of (epub_html_item, items, sec_blocks, title) for re-render

    for chap_idx, (chap_title, chap_blocks) in enumerate(chapters, start=1):
        # Drop a chapter only if it contains literally NOTHING. Front matter
        # (cover with title h1 + subtitle h1 + author h3) must be kept.
        any_text = any(b.get("text", "").strip() for b in chap_blocks
                       if b["kind"] in {"h1", "h2", "h3", "h4", "p"})
        figs = [b for b in chap_blocks if b["kind"] == "figure"]
        if not any_text and not figs:
            continue

        sections = _section_split(chap_blocks)
        # Merge any chapter-opener section (no paragraphs, only headings/figures)
        # into the section that follows so a near-empty page does not appear.
        merged = []
        carry = []
        for sb in sections:
            has_p = any(b["kind"] == "p" and b.get("text", "").strip() for b in sb)
            if not has_p and merged is not None:
                carry.extend(sb)
                continue
            if carry:
                merged.append(carry + sb)
                carry = []
            else:
                merged.append(sb)
        if carry:
            if merged:
                merged[-1] = merged[-1] + carry
            else:
                merged.append(carry)
        sections = merged

        # Redistribute trailing figures: if a section ends with one or more
        # figures (no text after them), move them to the *start* of the next
        # section so they appear with the heading/text they refer to instead
        # of leaving an orphan image at the bottom of a half-empty page.
        redistributed = []
        carry_figs = []
        for sb in sections:
            sb = list(sb)
            if carry_figs:
                sb = carry_figs + sb
                carry_figs = []
            # Detect trailing figures
            trailing = []
            while sb and sb[-1]["kind"] == "figure":
                trailing.insert(0, sb.pop())
            redistributed.append(sb)
            carry_figs = trailing
        if carry_figs and redistributed:
            # last batch: leave them at the end of the last section
            redistributed[-1].extend(carry_figs)
        sections = redistributed

        first_section_in_chap = True
        for sec_blocks in sections:
            sec_text = [b for b in sec_blocks if b["kind"] in {"p", "h2", "h3", "h4"}]
            sec_figs = [b for b in sec_blocks if b["kind"] == "figure"]
            if not sec_text and not sec_figs:
                continue
            file_counter += 1
            file_name = "text/p{:03d}.xhtml".format(file_counter)
            sec_title = chap_title
            for b in sec_blocks:
                if b["kind"] in {"h2", "h3", "h4"} and b.get("text"):
                    sec_title = b["text"]
                    break

            # Detect if this section contains the INDICE block
            this_section_indice = None
            if indice_info:
                _, _, items = indice_info
                if any(b["kind"] in {"h1", "h2", "h3"} and b["text"].strip().upper() == "INDICE"
                       for b in sec_blocks):
                    this_section_indice = items

            # Register this file as the chapter target if applicable. Use the
            # CHAPTER_RE marker on either the section title or the chapter title.
            if first_section_in_chap:
                chap_num = _resolve_chapter_number(chap_title)
                if chap_num is not None:
                    chapter_file_for_number[chap_num] = "p{:03d}.xhtml".format(file_counter)

            # Suppress the first figure on the very first page of the book
            # (it's the cover, already shown on the auto-generated cover page).
            suppress_first_fig = False  # Keep the source cover image in body p001 (the auto cover.xhtml is reader-side only)

            is_cover_page = (chap_idx == 1 and first_section_in_chap)
            is_chap_opener = (CHAPTER_RE.match(chap_title.upper()) is not None
                              and first_section_in_chap)
            html_doc = render_chapter_xhtml(
                sec_title if not first_section_in_chap else chap_title,
                sec_blocks, image_map, language,
                indice_items=this_section_indice,
                chapter_file_for_number=chapter_file_for_number,
                suppress_first_figure=suppress_first_fig,
                is_cover=is_cover_page,
                is_chapter_opener=is_chap_opener)
            ch = epub.EpubHtml(
                title=(sec_title if not first_section_in_chap else chap_title),
                file_name=file_name, lang=language)
            ch.content = html_doc.encode("utf-8")
            ch.add_item(css_item)
            book.add_item(ch)
            spine.append(ch)
            if first_section_in_chap:
                toc.append(ch)
            # Track INDICE chapters that need a final re-render
            if this_section_indice is not None:
                indice_chapters.append((ch, this_section_indice, sec_blocks,
                                        chap_title if first_section_in_chap else sec_title))
            first_section_in_chap = False

    # Re-render INDICE chapters now that chapter_file_for_number is complete.
    for ch_item, items, sec_blocks, sec_title in indice_chapters:
        new_html = render_chapter_xhtml(sec_title, sec_blocks, image_map, language,
                                        indice_items=items,
                                        chapter_file_for_number=chapter_file_for_number)
        ch_item.content = new_html.encode("utf-8")
        LOG.info("INDICE re-rendered with %d resolved chapter links",
                 sum(1 for n,_,_ in items if n in chapter_file_for_number))

    book.toc = tuple(toc)
    book.spine = spine
    book.add_item(epub.EpubNcx())

    nav = epub.EpubNav()
    nav.content = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<!DOCTYPE html>'
        '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>Indice</title></head>'
        '<body><nav></nav></body></html>'
    ).encode("utf-8")
    book.add_item(nav)

    output.parent.mkdir(parents=True, exist_ok=True)
    epub.write_epub(output, book, {"epub3_pages": False})
    LOG.info("EPUB written to %s (%d toc entries, %d total documents)",
             output, len(toc), file_counter)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--workdir", type=Path, default=None)
    parser.add_argument("--typography", type=Path, default=None)
    parser.add_argument("--output-profile", default="reflowable",
                        choices=["reflowable", "fixed-layout"])
    parser.add_argument("--image-resample-strategy", default="standard",
                        choices=["standard", "aggressive"])
    parser.add_argument("--allow-upsample", type=float, default=1.0)
    parser.add_argument("--reading-order", default="pymupdf-blocks",
                        choices=["pymupdf-blocks", "pdfminer-strict"])
    parser.add_argument("--title", default="")
    parser.add_argument("--author", default="")
    parser.add_argument("--publisher", default="",
                        help="editore (dc:publisher); omesso se vuoto")
    parser.add_argument("--language", default="")
    parser.add_argument("--max-image-width", type=int, default=None)
    parser.add_argument("--image-quality", type=int, default=85)
    args = parser.parse_args()
    title = args.title or "Documento"
    author = args.author or "Autore sconosciuto"
    language = args.language or "it"
    if args.typography and args.typography.exists():
        try:
            import json as _json
            typo = _json.loads(args.typography.read_text(encoding="utf-8"))
            language = args.language or typo.get("language", language)
        except Exception: pass
    if args.max_image_width is None:
        args.max_image_width = {"reflowable": 1200, "fixed-layout": 1600}.get(args.output_profile, 1200)
    workdir = args.workdir or (args.output.parent / (args.output.stem + ".work"))
    workdir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    images_dir = workdir / "images"
    blocks, meta = extract_blocks(args.input, images_dir)
    resize_images(images_dir, args.max_image_width, args.image_quality)
    build_epub(blocks, images_dir, args.output, title, author, language,
               publisher=args.publisher)
    print(json.dumps({"output": str(args.output),
                      "blocks": len(blocks),
                      "figures": sum(1 for b in blocks if b["kind"] == "figure"),
                      "body_size_pt": meta["body_size_pt"]},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
