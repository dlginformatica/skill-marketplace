# Quality Criteria (27 checks, 100 points total)

`quality_inspector.py` scores the converted output against 27 weighted criteria grouped
in five pillars. Every criterion has a deterministic measurement, a pass/partial/fail
verdict, and a remediation knob (see `refinement_matrix.md`).

## Pillar A — Structural fidelity (25 pts)

### A1. Page or section count delta — 5 pts
- Measure: abs(converted_pages − source_pages) / source_pages
- Pass ≤ 0.02, partial ≤ 0.08, fail > 0.08.
- Partial scores pro-rata.

### A2. Reading order integrity — 6 pts
- Measure: longest common subsequence of paragraph hashes between source and output,
  divided by paragraph count.
- Pass ≥ 0.98, partial ≥ 0.92.

### A3. TOC completeness — 4 pts
- Measure: headings in output TOC / headings in source TOC, weighted by level.
- Pass 1.00, partial ≥ 0.90.

### A4. Footnote and endnote survival — 5 pts
- Measure: (notes_out + cross_refs_out) / (notes_src + cross_refs_src).
- Pass ≥ 0.98, partial ≥ 0.90.

### A5. Internal link validity — 5 pts
- Measure: fraction of internal links that resolve to a valid anchor in the output.
- Pass = 1.00, partial ≥ 0.95.

## Pillar B — Typography (25 pts)

### B1. Font match rate — 5 pts
- Measure: fraction of characters rendered in the intended family (or an approved
  substitute from `font_fallbacks.md`).
- Pass ≥ 0.98, partial ≥ 0.90.

### B2. Leading consistency — 4 pts
- Measure: stddev of leading across body paragraphs divided by mean.
- Pass ≤ 0.03, partial ≤ 0.08.

### B3. Margin consistency — 4 pts
- Measure: stddev of type-area width across pages divided by mean.
- Pass ≤ 0.01, partial ≤ 0.05.

### B4. Alignment preservation — 3 pts
- Measure: fraction of paragraphs whose alignment matches the source.
- Pass ≥ 0.98.

### B5. Widow and orphan count — 5 pts
- Measure: count of widows plus orphans across the whole document.
- Pass = 0, partial ≤ 3, fail > 3.

### B6. Hyphenation quality — 2 pts
- Measure: hyphens at end of line that violate min-prefix or min-suffix rules, per
  language.
- Pass = 0, partial ≤ 2.

### B7. Smart-quote and dash normalisation — 2 pts
- Measure: count of straight quotes or three-dot ellipses or hyphens used where an em
  dash is expected.
- Pass = 0.

## Pillar C — Layout (20 pts)

### C1. Figure / caption pairing — 5 pts
- Measure: fraction of figures whose caption appears in the correct order and within
  the correct block.
- Pass ≥ 0.98.

### C2. Table reconstruction — 5 pts
- Measure: per-cell content equivalence weighted by cell area.
- Pass ≥ 0.95.

### C3. Column respect — 3 pts
- Measure: column count per page matches source intent.
- Pass = 1.00 on fixed-layout; not scored on reflowable EPUB.

### C4. Running head / footer regeneration — 4 pts
- Measure: headers and footers present and correctly populated on the expected pages.
- Pass ≥ 0.95.

### C5. Pull-quote and epigraph placement — 3 pts
- Measure: fraction placed adjacent to the correct paragraph in the source.
- Pass ≥ 0.95.

## Pillar D — Images (15 pts)

### D1. Resolution adequacy — 5 pts
- Measure: fraction of images at or above the target DPI for the profile.
- Pass ≥ 0.98.

### D2. Compression artefacts — 3 pts
- Measure: average PSNR between source image and re-encoded image.
- Pass ≥ 38 dB, partial ≥ 34 dB.

### D3. Colour space correctness — 3 pts
- Measure: fraction of images in the expected colour space (sRGB for EPUB and
  digital PDF, CMYK optional for print-ready-pdf).
- Pass = 1.00.

### D4. Placement and anchoring — 2 pts
- Measure: fraction of images whose anchor is within the same section as the source
  reference.
- Pass ≥ 0.95.

### D5. Alt-text presence — 2 pts
- Measure: fraction of images with alt-text (preserved from source or generated).
- Pass ≥ 0.90.

## Pillar E — Hygiene (15 pts)

### E1. Blank page count — 4 pts
- Measure: pages with no content after sanitation.
- Pass = 0 (reflowable EPUB) or matches intentional blanks (fixed-layout / PDF).

### E2. Duplicate page detection — 3 pts
- Measure: pages with identical content hash to a neighbour.
- Pass = 0.

### E3. Glyph integrity — 3 pts
- Measure: fraction of characters that rendered as .notdef, tofu, or garbage.
- Pass = 0.

### E4. Validator conformance — 3 pts
- Measure: EPUBCheck errors (EPUB) or veraPDF non-conformance count (PDF/A).
- Pass = 0 errors.

### E5. File size reasonableness — 2 pts
- Measure: output_size / expected_size (from source size × profile factor).
- Pass within 0.6×–1.8× of expected.

## Scoring formula

```
score = sum(weight_i × status_i)
status_i = 1 if pass, 0.5 if partial, 0 if fail
```

The 27 weights sum to exactly 100. The skill refuses to sign off without explicit user
approval if `score < user_target`.

## Run artifacts — the `.qa/` directory (moved here from SKILL.md, v6.2.0)

Every run produces this directory next to the output file:

```
<output-basename>.qa/
├── analysis.json            # Phase 2 profile
├── typography.used.json     # Final typography parameters
├── conversion.log           # Step-by-step log of all phases
├── qa_report.json           # Machine-readable QA scoring
├── qa_report.html           # Human-readable side-by-side viewer
├── iterations/
│   ├── iter-1/qa_report.json
│   ├── iter-2/qa_report.json
│   └── …
└── final_summary.md         # Delivered alongside the output
```

Keep `conversion.log` across iterations so the user can diff them.
