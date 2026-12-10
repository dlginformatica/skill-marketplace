# pdf-epub-converter — Cowork skill

Bidirectional PDF ↔ EPUB conversion with professional-grade typographic control, layout
preservation, intelligent image resizing, automatic removal of blank or malformed pages,
and an iterative quality-assurance loop that keeps refining the output until the
user-defined quality target (default 100%) is reached.

## Installation

1. Place the unzipped `pdf-epub-converter/` folder in your Cowork skills directory,
   either:
   - per-user: `~/.claude/skills/pdf-epub-converter/`
   - per-plugin: inside your plugin's `skills/` directory.
2. Install Python dependencies once:
   ```bash
   python scripts/install_deps.py
   ```
   Optionally install `epubcheck` and `verapdf` via your OS package manager if you want
   the full validator pass.

## What it does

Run the end-to-end conversion with a single call:

```bash
python scripts/convert.py \
    --direction pdf-to-epub \
    --input libro.pdf \
    --output libro.epub \
    --output-profile reflowable \
    --typography-profile preserve-original \
    --quality-target 100 \
    --max-iterations 7
```

This produces:

- `libro.epub` — the converted output.
- `libro.qa/` — every artefact of the run: source analysis, typography used, conversion
  log, per-iteration QA reports (`qa_report.json`, `qa_report.html`), and
  `final_summary.md`.

## The quality-assurance loop

The skill refuses to consider the conversion "done" until the user explicitly signs off.
After every iteration it computes a 0–100 score across 27 typographic, structural, image
and hygiene criteria, and exposes an HTML report that shows:

- the total score and whether it meets the target;
- each criterion's status (pass / partial / fail / skipped);
- the measured value, a human note, and the exact CLI flag to tune if the user wants
  the next iteration to fix it.

The user decides which defects to fix. The skill applies the corresponding flags from
`references/refinement_matrix.md` and re-runs the pipeline. This continues until the
user is satisfied.

## Files

```
pdf-epub-converter/
├── SKILL.md                    # Skill prompt; Claude reads this when triggered
├── README.md                   # (this file)
├── scripts/
│   ├── install_deps.py
│   ├── analyse_source.py
│   ├── typography_control.py
│   ├── page_sanitizer.py
│   ├── image_resizer.py
│   ├── pdf_to_epub.py
│   ├── epub_to_pdf.py
│   ├── postprocess.py
│   ├── quality_inspector.py
│   └── convert.py
├── references/
│   ├── typography_rules.md
│   ├── quality_criteria.md
│   ├── refinement_matrix.md
│   ├── font_fallbacks.md
│   ├── epub_structure.md
│   ├── pdf_structure.md
│   └── troubleshooting.md
├── assets/
│   └── default_base.css
└── templates/
    ├── container.xml
    ├── content.opf.tpl
    └── nav.xhtml.tpl
```

## License

MIT — see LICENSE if distributed separately.
