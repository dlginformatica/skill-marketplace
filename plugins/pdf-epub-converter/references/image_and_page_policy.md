# Image resizing and page sanitisation policy

Read in Phase 3 (Convert) before running `image_resizer.py` and `page_sanitizer.py`, and
in Phase 5 when the user asks why a page or an image was changed. Moved out of SKILL.md
in v6.2.0; values are unchanged.

## Images: resizing policy

| Output profile | Target DPI | Max width | Format preference |
|---|---|---|---|
| print-ready-pdf | 300 | full page | JPEG q=90 or PNG-24 |
| digital-pdf | 150 | 1600 px | JPEG q=85 or PNG-24 |
| reflowable EPUB | 96 | 1200 px | JPEG q=82 or PNG-8/24 |
| fixed-layout EPUB | 150 | page size | JPEG q=85 or PNG-24 |

**Never upsample** beyond 1.2x the source pixel size: if the target DPI is unreachable,
warn and flag the image as `resolution_inadequate` in the QA report. Preserve vector
(SVG); convert CMYK to sRGB for EPUB and digital PDF; bake EXIF orientation into pixels
and strip EXIF from the output; keep figure + caption + cross-reference together
(`<figure>`/`<figcaption>` in EPUB, bookmark-anchored block in PDF).

## Blank and malformed pages

`scripts/page_sanitizer.py` detects empty pages, pages with only a folio or running head,
text bleed beyond the type area, unlabelled rotation, duplicate consecutive pages
(identical pixel hash) and ghost pages (invisible glyphs). Default strategy: **drop**
empty, ghost and duplicate pages, **re-flow** bleed pages, **auto-rotate** mis-oriented
pages. Every action is logged so the user can reverse it in Phase 5.
