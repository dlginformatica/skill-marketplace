# Troubleshooting

## "The PDF looks like text but extraction produces gibberish"

Cause: the PDF uses a custom font with no `/ToUnicode` CMap. Character codes cannot be
mapped to Unicode scalars.

Fixes:
- Re-export from the source with a modern PDF engine that emits `/ToUnicode`.
- Run OCR over the rasterised pages: `ocrmypdf --force-ocr input.pdf ocr.pdf`, then
  feed `ocr.pdf` to this skill.
- If the source is unavailable and OCR is forbidden, stop and inform the user.

## "Images look fuzzy after conversion"

Cause A: target DPI is below the source DPI and resampling applied bicubic compression
that softens edges. Increase `--jpeg-quality` to 92–95 or switch the image to PNG.

Cause B: the source images were already low-DPI and were upsampled. Disable upsampling
with `--allow-upsample 1.0`.

## "Widows and orphans persist after strict control"

`--orphan-control strict` uses `tracking-adjust` to steal a small amount of width from
lines, which can fail when:

- Paragraphs are too short (< 3 lines). No fix by parameter; the user must accept or
  edit copy.
- Hyphenation is off. Turn it on in the paragraph's language.
- Justification is off. Switch to ragged right and re-measure — widows are usually less
  offensive on ragged right.

## "TOC has duplicate entries"

The source probably defined the heading both in the page content and in a separate
bookmark tree. Pass `--toc-source bookmarks-only` or `--toc-source headings-only` to
pick one.

## "EPUB opens but chapter X is blank"

The chapter file exists but the `<spine>` in `content.opf` doesn't reference it, or the
XHTML is non-well-formed. Open the EPUB (it's a ZIP), run `xmllint --noout
OEBPS/text/chapX.xhtml`, fix, re-zip with the `mimetype` stored first.

## "EPUBCheck errors: hlink-046, rsc-005"

- `hlink-046`: an `epub:type` attribute references a vocabulary that isn't declared.
  Add the `epub:prefix` attribute on `<package>`.
- `rsc-005`: XML/XHTML syntax error. Almost always an unclosed tag or a stray `&` not
  encoded as `&amp;`.

## "PDF/A-2b validation fails on font embedding"

veraPDF report says "A font is not embedded". This happens when a CFF subfont defines
a glyph that isn't covered by the embedded subset. Fix by passing
`--embed-all-fonts true --font-subset none`.

## "Tables look merged or split"

PDF tables have no semantic markup unless the source was tagged. We use the `camelot`
library (lattice or stream mode) to detect tables, then `tabula` as fallback. Pass
`--table-detection camelot-lattice` for tables with visible borders, or
`--table-detection camelot-stream` for tables aligned only by whitespace.

## "Smart quotes applied in the wrong language"

Detection fell back to a default. Pass `--language it-IT` (or other BCP-47 tag)
explicitly.

## "The converter ran but produced an empty file"

Check `conversion.log`. Common reasons:

- The input is encrypted. Pass `--password <pw>` if you have it.
- The input is a JavaScript-driven form PDF with no static content.
- The input is an EPUB with a malformed `content.opf`. Surface the exact errors with
  ```
  python scripts/postprocess.py --input broken.epub --output checked.epub --strict-validator
  ```
  (runs EPUBCheck when available), then fix `content.opf` by hand following
  `references/epub_structure.md`.

## "I'm hitting the 7-iteration cap"

Each iteration logs the diff of QA scores. If the score isn't improving over the last
three iterations, the remaining defects are structural. Stop the loop, present the
report, and describe the manual fix.
