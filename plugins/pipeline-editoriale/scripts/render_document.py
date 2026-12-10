#!/usr/bin/env python3
"""render_document.py — rende un .md canonico in PDF (o HTML/DOCX) con il motore disponibile.

Uso:
    python scripts/render_document.py <canonico.md> <uscita.pdf|.html|.docx> [--css file.css] [--lang it]

Ordine dei motori per il PDF: pandoc→HTML→wkhtmltopdf (robusto con UTF-8 e font di sistema),
poi pandoc con xelatex, poi LibreOffice (via DOCX). Il motore usato è stampato in uscita e va
riportato nel ledger, perché il loop stilografico (references/14_stilografia_ocr.md) deve poter
riprodurre il rendering. Nessun motore disponibile → uscita 2 e messaggio esplicito, mai un
ripiego silenzioso. Il titolo del documento è quello del .md: nulla viene aggiunto al testo.
"""
import argparse
import shutil
import subprocess
import sys

# Console Windows (cp1252) e caratteri non ASCII nei report: forza UTF-8 su stdout/stderr (equivale a PYTHONUTF8=1)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

import tempfile
from pathlib import Path

DEFAULT_CSS = """
body { font-family: "DejaVu Serif", Georgia, serif; font-size: 11pt; line-height: 1.45; max-width: 17cm; margin: 2cm auto; color: #111; }
h1, h2, h3 { font-family: "DejaVu Sans", Arial, sans-serif; line-height: 1.2; page-break-after: avoid; }
table { border-collapse: collapse; margin: 0.6em 0; } td, th { border: 1px solid #999; padding: 3px 8px; }
p { orphans: 3; widows: 3; } code { font-family: "DejaVu Sans Mono", monospace; font-size: 9.5pt; }
"""


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--css", type=Path)
    ap.add_argument("--lang", default="it")
    a = ap.parse_args()
    if not shutil.which("pandoc"):
        print("pandoc non trovato: installarlo (https://pandoc.org) — nessun ripiego", file=sys.stderr)
        return 2
    ext = a.output.suffix.lower()
    title = a.source.stem
    if ext in (".html", ".docx"):
        r = run(["pandoc", str(a.source), "-o", str(a.output), "--standalone", "--metadata", f"pagetitle={title}", "--metadata", f"lang={a.lang}"])
        print(f"motore: pandoc → {ext}" if r.returncode == 0 else r.stderr)
        return r.returncode
    if ext != ".pdf":
        print("formato di uscita non supportato: usare .pdf, .html o .docx", file=sys.stderr)
        return 2

    tmp = Path(tempfile.mkdtemp(prefix="render_"))
    css = a.css if a.css else tmp / "style.css"
    if not a.css:
        css.write_text(DEFAULT_CSS, encoding="utf-8")
    html = tmp / "doc.html"
    r = run(["pandoc", str(a.source), "-o", str(html), "--standalone", "--css", str(css), "--metadata", f"pagetitle={title}", "--metadata", f"lang={a.lang}"])
    if r.returncode != 0:
        print(r.stderr, file=sys.stderr)
        return 1
    if shutil.which("wkhtmltopdf"):
        r = run(["wkhtmltopdf", "-q", "--encoding", "utf-8", "--enable-local-file-access", "--page-size", "A4", "--margin-top", "18mm", "--margin-bottom", "18mm", str(html), str(a.output)])
        if r.returncode == 0 and a.output.exists():
            print("motore: pandoc → HTML → wkhtmltopdf")
            return 0
    if shutil.which("xelatex"):
        r = run(["pandoc", str(a.source), "-o", str(a.output), "--pdf-engine=xelatex", "-V", "mainfont=DejaVu Serif", "-V", f"lang={a.lang}", "-V", "geometry:margin=2cm"])
        if r.returncode == 0 and a.output.exists():
            print("motore: pandoc → xelatex")
            return 0
    office = shutil.which("soffice") or shutil.which("libreoffice")
    if office:
        docx = tmp / "doc.docx"
        run(["pandoc", str(a.source), "-o", str(docx)])
        r = run([office, "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(docx)])
        produced = tmp / "doc.pdf"
        if produced.exists():
            shutil.move(str(produced), str(a.output))
            print("motore: pandoc → DOCX → LibreOffice")
            return 0
    print("nessun motore PDF riuscito: installare wkhtmltopdf, oppure TeX (xelatex), oppure LibreOffice", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
