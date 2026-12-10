"""Verifica OCR dell'interno PDF (loop di conformità).

Due misure distinte:
  1. Fedeltà di resa: OCR (Tesseract, italiano) di ogni pagina renderizzata a 400 dpi confrontato con il
     livello testuale del PDF della stessa pagina → CER e WER. Rileva glifi mancanti, sostituzioni di
     carattere, problemi di codifica e di rendering.
  2. Integrità del contenuto: parole del manoscritto confrontate con il testo del PDF → testo mancante
     ed eccedente. Il testo di servizio (testatine, folii, frontespizio, colophon, indice) è escluso.
Soglie: CER ≤ 0,5%, WER ≤ 1,0%, testo mancante = 0. Ogni esecuzione è un'iterazione registrata
in uscita/verifiche/OCR-LOOP.md; l'analisi delle differenze guida la classificazione (categorie A–F).
"""
from __future__ import annotations

import difflib
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

from .config import Progetto
from .util import Rapporto, leggi_testo, oggi, pandoc, scrivi_testo

SOGLIE = {"cer": 0.005, "wer": 0.010, "mancante": 0.0}
_SOST = {"’": "'", "‘": "'", "“": '"', "”": '"', "«": '"', "»": '"', "–": "-", "—": "-", "…": "...",
         "­": "", "ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl"}


def _norm(testo: str) -> str:
    t = unicodedata.normalize("NFKC", testo)
    t = re.sub(r"\u00ad\s*\n\s*", "", t)                                  # trattino morbido a fine riga
    for a, b in _SOST.items():
        t = t.replace(a, b)
    t = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t)                       # sillabazione a fine riga
    t = re.sub(r"\b(?:\w ){2,}\w\b", lambda m: m.group(0).replace(" ", ""), t)  # lettere spaziate (maiuscoletto)
    t = re.sub(r"(?:\.\s*){3,}", " ", t)                                    # puntini guida dell'indice
    return t.casefold()


def _senza_cifre(t: str) -> str:
    """Le cifre (folii, numeri di nota, numeri dell'indice) sono escluse dalle metriche OCR: l'OCR legge
    male i numeri in stile antico e gli apici (categoria F). Le cifre del testo restano coperte dal
    controllo di integrità manoscritto ↔ PDF."""
    return re.sub(r"\d+", "", t)


def _parole(testo: str) -> list[str]:
    t = re.sub(r"(\d)([a-zà-ÿ])|([a-zà-ÿ])(\d)", lambda m: " ".join(x for x in m.groups() if x), _norm(testo))
    return re.findall(r"[0-9a-zà-ÿ']+", t)


def _distanza(a: str, b: str) -> int:
    try:
        from rapidfuzz.distance import Levenshtein
        return Levenshtein.distance(a, b)
    except ImportError:  # ripiego più lento ma senza dipendenze
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        return sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal")


def _tesseract() -> str | None:
    t = shutil.which("tesseract")
    if not t:
        return None
    esito = subprocess.run([t, "--list-langs"], capture_output=True, text=True)
    lingue = esito.stdout + esito.stderr
    return t if "ita" in lingue.split() else None


def _ocr_pagina(tesseract: str, png: Path) -> str:
    out = subprocess.run([tesseract, str(png), "stdout", "-l", "ita", "--psm", "4"], capture_output=True,
                         text=True, encoding="utf-8")
    return out.stdout


def verifica_ocr(progetto: Progetto, pdf: Path, pagine: list[int] | None = None, dpi: int = 400) -> Rapporto:
    import pymupdf
    r = Rapporto(f"Verifica OCR — {Path(pdf).name}")
    tess = _tesseract()
    if not tess:
        r.avviso("OCR-TOOL", "Tesseract con lingua italiana non disponibile: verifica OCR non eseguita",
                 "Installare Tesseract e il pacchetto lingua «ita» (tessdata), poi ripetere `kdp.py ocr`.")
        return r
    doc = pymupdf.open(pdf)
    indici = [p - 1 for p in pagine] if pagine else list(range(doc.page_count))
    tot_car = tot_err = tot_par = tot_err_par = 0
    # Falsi positivi accertati (categoria F), registrati in libro.yaml → ocr.falsi_positivi dopo ispezione
    falsi = [(str(x.get("letto", "")), str(x.get("atteso", ""))) for x in
             (progetto.cfg.get("ocr", {}) or {}).get("falsi_positivi", []) or [] if x.get("letto")]
    applicati = 0
    peggiori = []
    with tempfile.TemporaryDirectory() as tmp:
        for i in indici:
            pagina = doc[i]
            riferimento = pagina.get_text()
            if not riferimento.strip():
                continue
            png = Path(tmp) / f"p{i+1}.png"
            pagina.get_pixmap(dpi=dpi).save(png)
            letto = _ocr_pagina(tess, png)
            for sbagliato, giusto in falsi:
                applicati += letto.count(sbagliato)
                letto = letto.replace(sbagliato, giusto)
            a = re.sub(r"\s+", "", _senza_cifre(_norm(riferimento)))
            b = re.sub(r"\s+", "", _senza_cifre(_norm(letto)))
            err = _distanza(a, b)
            pa = [x for x in _parole(riferimento) if not x.isdigit()]
            pb = [x for x in _parole(letto) if not x.isdigit()]
            sm = difflib.SequenceMatcher(None, pa, pb, autojunk=False)
            err_par = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal")
            tot_car += max(len(a), 1); tot_err += err; tot_par += max(len(pa), 1); tot_err_par += err_par
            if err:
                diff = [f"«{' '.join(pa[i1:i2])}» → «{' '.join(pb[j1:j2])}»" for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
                peggiori.append((i + 1, err / max(len(a), 1), diff[:4]))
    cer, wer = tot_err / max(tot_car, 1), tot_err_par / max(tot_par, 1)
    (r.ok if cer <= SOGLIE["cer"] else r.errore)("OCR-CER", f"CER {cer*100:.3f}% (soglia {SOGLIE['cer']*100:.1f}%)",
                                                 f"{tot_err} errori su {tot_car} caratteri, {len(indici)} pagine")
    (r.ok if wer <= SOGLIE["wer"] else r.errore)("OCR-WER", f"WER {wer*100:.3f}% (soglia {SOGLIE['wer']*100:.1f}%)",
                                                 f"{tot_err_par} parole difformi su {tot_par}")
    if falsi:
        r.info("OCR-F", f"Falsi positivi registrati applicati: {applicati} sostituzioni ({len(falsi)} regole)",
               "; ".join(f"{a}→{b}" for a, b in falsi))
    # integrità del contenuto: manoscritto contro testo del PDF
    sorgente = pandoc(str(progetto.manoscritto), "-f", "markdown+smart", "-t", "plain", "--wrap=none")
    from collections import Counter
    p_src = _parole(sorgente)
    p_pdf = _parole("\n".join(doc[k].get_text() for k in range(doc.page_count)))
    # confronto per multinsieme: indipendente dalla posizione delle note a piè di pagina
    diff_manc = Counter(p_src) - Counter(p_pdf)
    diff_ecc = Counter(p_pdf) - Counter(p_src)
    mancanti = [f"{w} ×{n}" if n > 1 else w for w, n in diff_manc.most_common(8)]
    n_manc = sum(diff_manc.values())
    eccedenti = sum(diff_ecc.values())
    rapporto_manc = n_manc / max(len(p_src), 1)
    (r.ok if n_manc == 0 else r.errore)("OCR-MANCANTE", f"Testo del manoscritto mancante nel PDF: {n_manc} parole ({rapporto_manc*100:.3f}%)",
                                        "; ".join(f"«{m[:50]}»" for m in mancanti[:5]))
    r.info("OCR-ECCEDENTE", f"Parole presenti solo nel PDF: {eccedenti}",
           "Attese: frontespizio, colophon, testatine, folii, etichette di capitolo e indice (categoria F, falso positivo).")
    # registro del loop
    cart = progetto.cartella_uscita("verifiche")
    n_iter = len(list(cart.glob(f"OCR-REPORT-{Path(pdf).stem}-iter*.md"))) + 1
    righe = [f"# OCR-REPORT — {Path(pdf).name} — iterazione {n_iter}", "", f"Data: {oggi()}. Strumento: Tesseract (ita), {dpi} dpi, PSM 4. Cifre escluse dalle metriche CER/WER (categoria F).",
             "", r.markdown(2), "", "## Pagine con differenze (da classificare A–F)", ""]
    righe += ["| Pagina | CER pagina | Differenze principali |", "|---|---|---|"]
    for pag, c, d in sorted(peggiori, key=lambda x: -x[1])[:25]:
        righe.append(f"| {pag} | {c*100:.2f}% | {'; '.join(d).replace('|', '/')} |")
    righe += ["", "Categorie: A tipografia; B impaginazione; C caratteri speciali; D ordine di lettura; E compressione; "
              "F falso positivo dell'OCR (es. maiuscoletto letto come maiuscolo, legature, numeri in stile antico).", ""]
    scrivi_testo(cart / f"OCR-REPORT-{Path(pdf).stem}-iter{n_iter}.md", "\n".join(righe))
    loop = cart / "OCR-LOOP.md"
    storico = leggi_testo(loop) if loop.exists() else "# OCR-LOOP\n\n| Iter. | Data | File | CER | WER | Mancante | Esito |\n|---|---|---|---|---|---|---|\n"
    esito = "conforme" if (cer <= SOGLIE["cer"] and wer <= SOGLIE["wer"] and n_manc == 0) else "non conforme"
    storico += f"| {n_iter} | {oggi()} | {Path(pdf).name} | {cer*100:.3f}% | {wer*100:.3f}% | {n_manc} | {esito} |\n"
    scrivi_testo(loop, storico)
    if n_iter >= 7 and esito != "conforme":
        r.errore("OCR-LOOP", "Settima iterazione non conforme: arresto, serve una decisione dell'autore")
    return r
