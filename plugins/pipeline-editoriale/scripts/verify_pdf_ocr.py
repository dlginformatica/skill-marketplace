#!/usr/bin/env python3
"""verify_pdf_ocr.py — verifica che un PDF renda fedelmente la sua forma canonica Markdown.

Uso:
    python scripts/verify_pdf_ocr.py <config.yaml> <canonico.md> <rendering.pdf> [--json] [--keep-images]

Due livelli, entrambi contro il testo del .md (la forma canonica è la fonte di verità):
  1. estrazione testuale con pdftotext (poppler): confronto rapido, individua testo mancante o
     duplicato, header assente, pagine vuote;
  2. rasterizzazione (pdftoppm) + OCR (tesseract, lingue da typography.ocr.languages, usate
     insieme come 'ita+eng' per le consegne bilingui): verifica
     che ciò che un lettore VEDE coincida con il canonico — intercetta font mancanti, glifi
     sostituiti (virgolette, trattini, lettere accentate), testo fuori pagina, overlay.
La similarità è il rapporto di SequenceMatcher su testo normalizzato; la soglia è
typography.ocr.min_similarity. Se tesseract o poppler mancano, il livello corrispondente FALLISCE
con il motivo: un controllo non eseguito non è un controllo superato. Esce 0 solo se entrambi i
livelli sono stati eseguiti e superano la soglia.
"""
import argparse
import difflib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import Report, load_config, read_text, strip_markdown  # noqa: E402


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("«", '"').replace("»", '"')
    text = text.replace("–", "-").replace("—", "-").replace("…", "...")
    text = re.sub(r"[|#*_>`]+", " ", text)
    text = re.sub(r"-\n(?=\w)", "", text)  # sillabazione a fine riga
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def similarity(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0.0


def missing_fragments(canon, seen, min_len=40):
    """Tratti del canonico che non trovano corrispondenza nel testo visto (blocchi non allineati da SequenceMatcher)."""
    sm = difflib.SequenceMatcher(None, canon, seen, autojunk=False)
    out, pos = [], 0
    for a_start, _b, size in sm.get_matching_blocks():
        if a_start - pos >= min_len:
            out.append(canon[pos:a_start])
        pos = a_start + size
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("canonical_md", type=Path)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--keep-images", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    ocr = cfg.get("typography", {}).get("ocr", {}) or {}
    thr = float(ocr.get("min_similarity", 0.95))
    langs_req = ocr.get("languages") or ["ita"]
    dpi = int(ocr.get("dpi", 200))
    rep = Report("verify_pdf_ocr", f"{a.pdf.name} ↔ {a.canonical_md.name}")

    canon = normalize(strip_markdown(read_text(a.canonical_md)))
    rep.add("canonico non vuoto", bool(canon), f"{len(canon)} caratteri normalizzati")

    # livello 1: pdftotext
    if shutil.which("pdftotext") and ocr.get("compare_with_pdftotext_first", True):
        txt = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(a.pdf), "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        txt = txt.rstrip("\f")
        pages = txt.count("\f") + 1
        extracted = normalize(txt)
        sim1 = similarity(canon, extracted)
        rep.add(f"testo estratto ≈ canonico (≥ {thr})", sim1 >= thr, f"similarità {sim1:.3f}, {pages} pagine")
        empty = sum(1 for p in txt.split("\f") if len(p.strip()) < 20)
        rep.add("nessuna pagina (quasi) vuota", empty == 0, f"{empty} pagine con meno di 20 caratteri", level="WARN")
        miss = missing_fragments(canon, extracted)
        rep.add("nessun frammento del canonico assente dal PDF", not miss, " | ".join(f"…{m[:50]}…" for m in miss[:3]))
    elif not ocr.get("compare_with_pdftotext_first", True):
        rep.add("livello 1 (pdftotext) disattivato nel config", True, "compare_with_pdftotext_first: false — fa fede il solo OCR", level="WARN")
    else:
        rep.add("livello 1 eseguito (pdftotext)", False, "poppler non trovato: verifica non eseguita")

    # livello 2: rasterizzazione + OCR
    if shutil.which("pdftoppm") and shutil.which("tesseract"):
        tmp = Path(tempfile.mkdtemp(prefix="ocr_"))
        pp = subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(a.pdf), str(tmp / "page")], capture_output=True, text=True, encoding="utf-8", errors="replace")
        images = sorted(tmp.glob("page*.png"))
        if pp.returncode != 0 or not images:
            rep.add("PDF rasterizzabile", False, (pp.stderr or "nessuna pagina prodotta").strip()[:200])
            return rep.emit(a.json)
        seen_parts = []
        installed = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.split()
        missing_l = [l for l in langs_req if l not in installed]
        if missing_l:
            # nessun ripiego: le consegne sono spesso bilingui e un OCR nella lingua sbagliata dà similarità false
            rep.add("lingue OCR richieste installate", False, f"mancano: {', '.join(missing_l)} (installare tesseract-ocr-<lingua>); OCR non eseguito")
            shutil.rmtree(tmp, ignore_errors=True)
            return rep.emit(a.json)
        use_lang = "+".join(langs_req)
        rep.add("lingue OCR", True, use_lang)
        for img in images:
            r = subprocess.run(["tesseract", str(img), "-", "-l", use_lang, "--psm", "3"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode != 0:
                rep.add(f"OCR pagina {img.stem}", False, (r.stderr or "").strip()[-200:])
            seen_parts.append(r.stdout)
        seen = normalize("\n".join(seen_parts))
        sim2 = similarity(canon, seen)
        rep.add(f"OCR delle pagine ≈ canonico (≥ {thr})", sim2 >= thr, f"similarità {sim2:.3f} su {len(images)} pagine a {dpi} dpi")
        # glifi sostituiti: caratteri accentati del canonico che l'OCR non ritrova
        accents = set(re.findall(r"[àèéìòù]", canon))
        lost = [c for c in accents if canon.count(c) > 3 and seen.count(c) < canon.count(c) * 0.5]
        rep.add("lettere accentate rese correttamente", not lost, f"perse: {''.join(lost)}")
        miss = missing_fragments(canon, seen, min_len=60)
        rep.add("nessun tratto illeggibile a video (≥ 60 caratteri)", not miss, " | ".join(f"…{m[:45]}…" for m in miss[:3]))
        if not a.keep_images:
            shutil.rmtree(tmp, ignore_errors=True)
        else:
            rep.add("immagini conservate", True, str(tmp))
    else:
        rep.add("livello 2 eseguito (pdftoppm + tesseract)", False, "OCR non eseguibile: installare poppler-utils e tesseract-ocr (+ pacchetto lingua); verifica a video non eseguita")

    return rep.emit(a.json)


if __name__ == "__main__":
    sys.exit(main())
