# Typography Rules
IDENTITÀ: pdf-epub-converter v6.4.1 — codice 4FE9B4 — gate 2026-12-07

This document codifies every typographic constraint the converter enforces. The rules
are grouped by profile and by language, and each rule specifies the parameter name used
in `typography_control.py` and the CLI flag that toggles it.

## 1. Body text

### 1.1 Point size
- Minimum 9 pt for print-ready PDF, 10 pt for digital PDF, 11 px equivalent for
  reflowable EPUB. Reader override is always allowed on EPUB.
- In `preserve-original` mode, clone the median body size found by `analyse_source.py`.

### 1.2 Leading (line-height)
- Ratio leading/size:
  - Serif body: 1.35×–1.50× (default 1.40×)
  - Sans body: 1.40×–1.55× (default 1.50×)
  - Monospaced: 1.20×–1.30× (default 1.25×)
- Never below 1.20× unless source uses a tighter ratio that `preserve-original` must
  honour.
- CLI: `--body-leading-ratio 1.4`

### 1.3 Paragraph indentation and spacing
- Continental (book-classic): first-line indent 1.0em–1.5em, zero space between
  paragraphs, except after headings.
- Anglo-American (book-modern): zero first-line indent, space after 0.5–0.8em.
- Never combine indentation and space-after in the same paragraph run: one or the other.

### 1.4 Alignment
- Justified only when hyphenation is available for the declared language.
- Otherwise ragged right to avoid rivers and awkward word spacing.
- Centred / right-aligned allowed only for headings, pull-quotes, captions.

### 1.5 Hyphenation
Hyphenation dictionaries are not bundled with the skill; use the system/renderer
dictionaries when available (fall back to ragged right otherwise, see §1.4).
Configure per-language minimum prefix and suffix:

| Language | min-prefix | min-suffix | limit per paragraph |
|----------|------------|------------|----------------------|
| it-IT    | 2          | 3          | 2 consecutive lines  |
| en-US    | 3          | 3          | 2 consecutive lines  |
| fr-FR    | 3          | 3          | 1 consecutive line   |
| de-DE    | 2          | 3          | 3 consecutive lines  |
| es-ES    | 2          | 3          | 2 consecutive lines  |

### 1.6 Widow / orphan control
- Minimum 2 lines at top or bottom of page or column.
- Enforced via CSS `widows: 2; orphans: 2` (see `assets/default_base.css`)
  and the `widow_orphan.min_lines` setting of the typography profiles.

## 2. Headings

### 2.1 Size hierarchy
Scale from body size using a modular scale. Default: minor third (1.2×). For a 11pt
body:

| Level | Size | Leading | Weight |
|-------|------|---------|--------|
| H1    | 28pt | 32pt    | 700    |
| H2    | 20pt | 24pt    | 600    |
| H3    | 15pt | 19pt    | 600    |
| H4    | 12pt | 16pt    | 600    |

### 2.2 Spacing
- Space before heading ≥ 1.5× the heading's own size.
- Space after heading = 0.5× heading size.
- Never leave a heading as the last line of a page or column.

### 2.3 Tracking
- Slight tracking on small caps and all-caps (20–60 units of 1/1000 em).
- No tracking on normal case body.

## 3. Quotes, dashes, spaces

### 3.1 Smart quotes
Replace straight quotes `"` and `'` with the language-appropriate pair:

| Language | opening | closing |
|----------|---------|---------|
| it-IT    | «       | »       |
| it-IT (inner) | "  | "       |
| en-US    | "       | "       |
| en-US (inner) | ' | '        |
| fr-FR    | «\u00A0 | \u00A0»  |
| de-DE    | „       | "       |
| es-ES    | «       | »       |

### 3.2 Dashes
- Em dash (—): dialogue, parenthetical breaks; no surrounding spaces in en-US,
  surrounded by hair spaces in it-IT.
- En dash (–): numeric ranges, compound modifiers.
- Hyphen (-): compound words, hyphenation.

### 3.3 Non-breaking spaces
- Before `:`, `;`, `!`, `?` in French.
- After honorifics and abbreviations in Italian (`Dr.\u00A0Rossi`, `Sig.\u00A0Bianchi`,
  `art.\u00A05`, `pag.\u00A012`, `n.\u00A01`).
- Between a figure and its unit (`12\u00A0kg`, `3\u00A0%`).
- Inside number groups (`1\u00A0000\u00A0000`, locale-dependent).

### 3.4 Ellipsis
Single character `…`, never three dots. Surrounding spaces per language:
- it-IT: joined to the previous word, space after.
- en-US: space before and after when mid-sentence, joined when truncating a sentence.

## 4. Ligatures and discretionary OpenType features

- Standard ligatures on by default: `liga`, `clig` (fi, fl, ffi, ffl).
- Contextual alternates on for scripts that need them (`calt`).
- Small caps on for acronyms longer than 3 letters in body text, using `smcp`.
- Old-style figures (`onum`) on in running text of `book-classic` profile; tabular
  lining figures (`tnum`, `lnum`) in tables.
- Discretionary ligatures (`dlig`) off by default; enable per-run on request.

## 5. Page geometry

### 5.1 Margins

| Profile              | Top | Outer | Bottom | Inner |
|----------------------|-----|-------|--------|-------|
| print-ready-pdf A5   | 18mm| 15mm  | 20mm   | 20mm  |
| print-ready-pdf A4   | 25mm| 20mm  | 28mm   | 28mm  |
| digital-pdf Letter   | 20mm| 18mm  | 20mm   | 22mm  |
| fixed-layout EPUB    | clone source | | | |
| reflowable EPUB      | reader-controlled | | | |

### 5.2 Gutter and running heads
- Inner margin = outer + binding allowance (4–6mm) on print profiles.
- Running head with chapter title on verso, book title on recto. Page number on outer.
- Suppress running head on chapter-start pages and front-matter.

### 5.3 Baseline grid
- On print-ready-pdf, lock all body text to a baseline grid of `body_leading_pt`.
- Headings, captions, pull-quotes are allowed to break the grid, but the next body
  line resumes on grid.

## 6. Tables

- Column widths: auto-fit with minimum 12mm per numeric column and 25mm per text
  column, then equalise remainder.
- Horizontal rules: 0.5pt above the header row, 0.25pt under the header row, 0.5pt at
  the bottom of the table. No vertical rules unless the source uses them.
- Row height: 1.3× body leading. Zebra striping optional per `--table-zebra`.
- Numerics right-aligned, text left-aligned, headers centred.

## 7. Figures and captions

- `<figure>` + `<figcaption>` pairing mandatory. Caption uses body size × 0.85 and
  the italic variant of the body font.
- Figure anchor point: after the paragraph that first references it, with a 2em space
  before and 1em after.
- Numbering: `Fig. N.M` in it-IT, `Figure N.M` in en-US.

## 8. Notes (footnotes and endnotes)

- Footnotes: body × 0.8, leading × 0.85. Numbered per-page on print, per-chapter on
  EPUB. Horizontal separator 20% page width, 0.5pt stroke.
- Endnotes: collected at end of chapter (EPUB) or book (PDF). Cross-linked
  bidirectionally.
- Reference marks: superscript digits `¹²³` with no space before, standard space after.

## 9. Pull-quotes and epigraphs

- Size: 1.2× body. Italic. Indented on both sides by 2em. Attribution on a new line,
  right-aligned, body size × 0.85.
- Never break a pull-quote across pages if ≤ 6 lines.

## 10. Language and locale

The language tag set on the root element of the EPUB (or the `/Lang` entry of the
PDF catalog) governs hyphenation, smart-quote pairs, non-breaking-space insertion and
date / number formatting. Default detection: use `langid.py` on a 1000-char sample
from the body text. Confirm with the user if the detector's confidence < 0.85.

## 11. Typography JSON (`typography.used.json`)

All fonts, margins and leading are configured through a single JSON passed to the
converters with `--typography-json`. Canonical shape:

```json
{
  "body_font": { "family": "Source Serif 4", "size_pt": 11, "leading_pt": 15 },
  "heading_stack": [
    { "level": 1, "family": "Source Sans 3", "size_pt": 28, "leading_pt": 32, "weight": 700 },
    { "level": 2, "family": "Source Sans 3", "size_pt": 20, "leading_pt": 24, "weight": 600 },
    { "level": 3, "family": "Source Sans 3", "size_pt": 15, "leading_pt": 19, "weight": 600 }
  ],
  "margins_mm": { "top": 20, "outer": 18, "bottom": 20, "inner": 22 },
  "paragraph": { "indent_em": 1.2, "space_before_pt": 0, "space_after_pt": 0, "align": "justify", "hyphenate": true },
  "widow_orphan": { "min_lines": 2 },
  "language": "it-IT"
}
```

If the user does not provide one, `typography_control.py` synthesises it from the source
analysis. The final JSON is saved next to the output as `typography.used.json` so it can
be reused for batch conversions.

## 12. Always-on constraints (moved here from SKILL.md, v6.2.0)

- Body leading between 1.25x and 1.55x of body point size, matched to the source when
  `preserve-original` is selected (detail in § 1.2).
- Side margins >= 15mm on print-ready PDF, >= 3% of page width on digital PDF, adaptive
  on EPUB reflowable, reader-controlled (detail in § 5.1).
- Justification with hyphenation **only** when the language is known and a hyphenation
  dictionary is available (dictionaries are not bundled with the skill; system
  dictionaries are used when available). Otherwise fall back to ragged-right to avoid
  rivers (detail in § 1.5).
- Widow/orphan control: minimum 2 lines at top or bottom of page/column (§ 1.6).
- Smart quotes, ellipses, en/em dashes, non-breaking spaces after abbreviations
  (IT: "Dr.", "Sig.", "ecc." take a NBSP before the next word) — §§ 3.1-3.4.
- Ligatures preserved when the font supports them (fi, fl, ffi, ffl by default; st, ct
  on request) — § 4.
- Hanging punctuation on justified paragraphs when the profile is `book-classic`.
- In `preserve-original` mode never force a typographic change the user did not ask for:
  the goal is fidelity, not "improvement".
