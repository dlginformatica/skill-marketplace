#!/usr/bin/env python3
"""verify_docx.py — verifica automatica di un rendering DOCX contro la sua forma canonica Markdown.

Uso:
    python scripts/verify_docx.py <config.yaml> <canonico.md> <rendering.docx> [--json] [--keep-pdf]

Tre livelli, tutti contro il testo del .md (fonte di verità):
  1. struttura: il DOCX si apre (zip valido con word/document.xml) e non contiene campi
     segnaposto residui ({{...}}, [FONTE DA VERIFICARE]) né revisioni/commenti aperti;
  2. testo: estrazione con pandoc (docx → plain) e similarità con il canonico ≥ min_similarity,
     più i tratti del canonico assenti (SequenceMatcher);
  3. resa a video: conversione DOCX → PDF con LibreOffice headless e verifica OCR identica a
     quella del PDF (verify_pdf_ocr.py), così un DOCX con font mancanti o layout rotto
     fallisce come fallirebbe il PDF.
Uno strumento assente (pandoc, LibreOffice, poppler, tesseract) fa FALLIRE il livello
corrispondente: un controllo non eseguito non è un controllo superato. Esce 0 solo se i tre
livelli sono stati eseguiti e superati.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import Report, load_config, read_text, strip_markdown  # noqa: E402
from verify_pdf_ocr import missing_fragments, normalize, similarity  # noqa: E402

PLACEHOLDER_RE = re.compile(r"\{\{.*?\}\}|\[(?:FONTE DA VERIFICARE|TODO|TBD|XXX)\]|lorem ipsum", re.I)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("canonical_md", type=Path)
    ap.add_argument("docx", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--keep-pdf", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    thr = float(cfg.get("typography", {}).get("ocr", {}).get("min_similarity", 0.95))
    rep = Report("verify_docx", f"{a.docx.name} ↔ {a.canonical_md.name}")
    canon = normalize(strip_markdown(read_text(a.canonical_md)))
    rep.add("canonico non vuoto", bool(canon), f"{len(canon)} caratteri normalizzati")

    # livello 1: struttura
    try:
        with zipfile.ZipFile(a.docx) as z:
            names = z.namelist()
            xml = z.read("word/document.xml").decode("utf-8", errors="replace") if "word/document.xml" in names else ""
            comments = z.read("word/comments.xml").decode("utf-8", errors="replace") if "word/comments.xml" in names else ""
        rep.add("DOCX apribile (word/document.xml presente)", bool(xml), "")
        tc = re.findall(r"<w:(ins|del|rPrChange|pPrChange|moveFrom|moveTo|tblPrChange|numberingChange)[\s>/]", xml)
        rep.add("nessuna revisione aperta (track changes)", not tc, f"{len(tc)} revisioni ({', '.join(sorted(set(tc)))}): accettare o rifiutare prima della consegna" if tc else "")
        rep.add("nessun commento", "<w:comment " not in comments, "rimuovere i commenti prima della consegna")
        plain_xml = re.sub(r"<[^>]+>", "", xml)
        ph = PLACEHOLDER_RE.findall(plain_xml)
        rep.add("nessun segnaposto residuo", not ph, ", ".join(ph[:5]))
    except (zipfile.BadZipFile, KeyError, OSError) as e:
        rep.add("DOCX apribile", False, str(e)[:200])
        return rep.emit(a.json)

    # livello 2: testo via pandoc
    if shutil.which("pandoc"):
        r = subprocess.run(["pandoc", str(a.docx), "-t", "plain", "--wrap=none"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        extracted = normalize(re.sub(r"^[\s\-+=]{4,}$", "", r.stdout, flags=re.M))  # via i bordi delle tabelle in testo semplice
        sim = similarity(canon, extracted)
        rep.add(f"testo del DOCX ≈ canonico (≥ {thr})", r.returncode == 0 and sim >= thr, f"similarità {sim:.3f}")
        miss = missing_fragments(canon, extracted)
        rep.add("nessun tratto del canonico assente dal DOCX", not miss, " | ".join(f"…{m[:50]}…" for m in miss[:3]))
    else:
        rep.add("livello 2 eseguito (pandoc)", False, "pandoc non trovato: estrazione del testo non eseguita")

    # livello 3: resa a video via LibreOffice → PDF → OCR
    office = shutil.which("soffice") or shutil.which("libreoffice")
    if office:
        tmp = Path(tempfile.mkdtemp(prefix="docx_"))
        try:
            r = subprocess.run([office, "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(a.docx)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        except subprocess.TimeoutExpired:
            rep.add("DOCX convertito in PDF (LibreOffice)", False, "timeout di 300 s: LibreOffice non ha risposto (istanza bloccata? profilo utente?)")
            shutil.rmtree(tmp, ignore_errors=True)
            return rep.emit(a.json)
        pdf = tmp / (a.docx.stem + ".pdf")
        if r.returncode != 0 or not pdf.exists():
            rep.add("DOCX convertito in PDF (LibreOffice)", False, (r.stderr or r.stdout).strip()[-200:])
        else:
            rep.add("DOCX convertito in PDF (LibreOffice)", True, "")
            v = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "verify_pdf_ocr.py"), str(a.config), str(a.canonical_md), str(pdf), "--json"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            try:
                data = json.loads(v.stdout)
                for it in data.get("items", []):
                    rep.add("resa a video: " + it["check"], it["status"] == "PASS", it["detail"], level=it["status"] if it["status"] != "PASS" else "FAIL")
            except json.JSONDecodeError:
                rep.add("resa a video: verifica OCR eseguita", False, (v.stderr or v.stdout).strip()[-200:])
            if a.keep_pdf:
                kept = a.docx.with_suffix(".from-docx.pdf")
                shutil.copy(pdf, kept)
                rep.add("PDF derivato conservato", True, str(kept))
        shutil.rmtree(tmp, ignore_errors=True)
    else:
        rep.add("livello 3 eseguito (LibreOffice)", False, "LibreOffice non trovato: resa a video non verificata")

    return rep.emit(a.json)


if __name__ == "__main__":
    sys.exit(main())
