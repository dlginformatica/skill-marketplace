# Refinement Matrix

When a QA criterion fails or is only partial, look it up in the table below. The
`action` column lists the exact CLI flag (or parameter-JSON key) that the next
iteration of `convert.py` must pass. Apply only the actions the user approved in
Phase 5.

| Criterion | Failure mode | Action |
|-----------|--------------|--------|
| A1 page count delta | Output shorter than source | `--page-break-strategy conservative` |
| A1 page count delta | Output longer than source | `--page-break-strategy aggressive --absorb-short-paragraphs` |
| A2 reading order | Paragraphs reshuffled | `--reading-order pdfminer-strict` or `--reading-order pymupdf-blocks` |
| A3 TOC | Missing heading levels | `--toc-max-depth 6 --heading-detection font-weight-and-size` |
| A4 footnotes | Notes dropped | `--footnote-strategy keep-in-place` then `--footnote-strategy endnotes` |
| A5 internal links | Broken anchors | `--link-rebuild aggressive` |
| B1 font match | Font substituted | `--font-fallbacks none --embed-all-fonts true` |
| B2 leading | Inconsistent line-height | `--body-leading-ratio <match-source>` |
| B3 margin | Inconsistent margins | `--margin-lock true` |
| B4 alignment | Alignment flipped | `--alignment-preserve strict` |
| B5 widow/orphan | Residual widows | `--orphan-control strict` + `--tracking-adjust -10..+10` |
| B6 hyphenation | Bad hyphen breaks | `--hyphen-minimum 2,3 --hyphen-limit-lines 1` |
| B7 quotes / dashes | Straight quotes remain | `--smart-punctuation language-aware` |
| C1 figure-caption | Caption detached | `--figure-anchor proximity-then-reference` |
| C2 table | Cells merged/split | `--table-detection camelot` then `--table-detection tabula` |
| C3 columns | Column count wrong | `--column-detection layout-aware` |
| C4 running heads | Missing headers | `--running-head regenerate-from-h1` |
| C5 pull-quotes | Placement off | `--pullquote-detection italic-and-size` |
| D1 image DPI | Below target | `--image-resample-strategy aggressive --allow-upsample 1.0` |
| D2 compression | PSNR low | `--jpeg-quality 92 --png-compression 6` |
| D3 colour space | Wrong profile | `--color-space-target srgb` or `cmyk` |
| D4 image anchor | Drifted | `--image-anchor section-scope-tight` |
| D5 alt-text | Missing | `--generate-alt-text true` |
| E1 blank pages | Residual blanks | `--blank-page-detection aggressive --empty-glyph-threshold 0.02` |
| E2 duplicate pages | Duplicates kept | `--duplicate-page-drop true` |
| E3 glyph integrity | .notdef present | `--embed-all-fonts true --font-substitution-log strict` |
| E4 validator | EPUBCheck errors | `--epubcheck-strict true --post-fix true` |
| E4 validator | PDF/A errors | `--pdfa-version 2b --embed-all-fonts true` |
| E5 file size | Too large / small | `--image-quality auto` or `--image-quality aggressive` |

## How to chain multiple corrections

If more than one criterion failed, pass all the corresponding flags on the same
command line. The converter resolves conflicts in this order:

1. User overrides (anything the user explicitly set) win.
2. Profile defaults (from `typography_control.py`) lose to explicit flags.
3. Within a single category (e.g., two conflicting image flags), the later flag wins.

## When no flag will help

A small number of defects cannot be fixed by parameter tuning because they are encoded
in the source:

- Source PDF has rasterised text (scanned pages) → requires OCR pass; beyond this
  skill's scope.
- Source PDF has custom encoding with no ToUnicode map → glyphs cannot be mapped to
  characters reliably. Flag to user and suggest the source owner re-export with ToUnicode.
- EPUB with broken XHTML → ask user to run `epubcheck --autofix` before converting.
- Copy-protected / DRM'd file → refuse to convert.

In each of these cases, stop the loop, report the situation, and hand back to the user.
