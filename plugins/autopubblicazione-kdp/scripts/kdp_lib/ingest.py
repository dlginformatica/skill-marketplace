"""Ingestione del manoscritto: qualsiasi formato in ingresso → sorgente/manoscritto.md (forma canonica).

Formati: .docx .odt .rtf .epub .html .htm .tex (via Pandoc), .md .markdown .txt (diretti),
.pdf (estrazione euristica con PyMuPDF, sempre da rileggere).
Il file originale viene copiato intatto in sorgente/originale/ e non è mai modificato.
"""
from __future__ import annotations

import re
import shutil
from collections import Counter
from pathlib import Path

from .config import Progetto
from .util import ErroreKDP, Rapporto, immagine_esterna, immagini_markdown, leggi_testo, pandoc, scrivi_testo

FORMATI_PANDOC = {".docx": "docx", ".odt": "odt", ".rtf": "rtf", ".epub": "epub",
                  ".html": "html", ".htm": "html", ".tex": "latex"}
FORMATI_TESTO = {".md", ".markdown", ".txt"}

# Separatori di scena usati dagli autori, normalizzati in "* * *" (regola orizzontale Markdown).
_SEPARATORI = re.compile(r"^\s*(?:\*\s*\*\s*\*[\s*]*|#{1,3}|~{1,3}|§+|—|-\s*-\s*-|\*{3,}|o{3}|❦|⁂)\s*$")
_CAPITOLO_TESTUALE = re.compile(
    r"^(?:capitolo|parte|prologo|epilogo|introduzione|premessa|prefazione|postfazione)\b[\s\dIVXLC.:–—-]*.*$",
    re.IGNORECASE)
_SEZIONI_GENERATE = {"indice", "sommario", "copyright", "colophon", "indice generale"}

OUTPUT_MD = "markdown-raw_attribute-raw_html-native_divs-native_spans-bracketed_spans-fenced_divs-link_attributes-smart"


def _da_pandoc(sorgente: Path, formato: str, dest: Path) -> str:
    dest.mkdir(parents=True, exist_ok=True)
    # --sandbox: Pandoc legge solo il file indicato (e i media incorporati in DOCX, ODT ed EPUB);
    # non apre file locali né URL citati dal documento, che resta un dato non fidato.
    return pandoc(str(sorgente), "-f", formato, "-t", OUTPUT_MD, "--wrap=none", "--extract-media=.",
                  "--sandbox", cwd=dest)


def _da_pdf(sorgente: Path, rapporto: Rapporto) -> str:
    """Ricostruzione euristica: corpo = dimensione di carattere più frequente; righe più grandi
    e brevi = titoli; testatine e folii ripetuti eliminati; sillabazione di fine riga ricomposta."""
    import pymupdf  # import locale: dipendenza pesante

    doc = pymupdf.open(sorgente)
    righe_pagine, dimensioni = [], Counter()
    for pagina in doc:
        righe = []
        for blocco in pagina.get_text("dict")["blocks"]:
            for riga in blocco.get("lines", []):
                testo = "".join(s["text"] for s in riga["spans"]).strip()
                if not testo:
                    continue
                dim = round(max(s["size"] for s in riga["spans"]), 1)
                dimensioni[dim] += len(testo)
                righe.append((riga["bbox"][1], dim, testo))
        righe_pagine.append(righe)
    if not dimensioni:
        raise ErroreKDP("Il PDF non contiene testo estraibile (scansione?): serve OCR o il file sorgente.")
    corpo = dimensioni.most_common(1)[0][0]
    ripetute = Counter(t for righe in righe_pagine for _, _, t in righe[:1] + righe[-1:])
    da_scartare = {t for t, n in ripetute.items() if n >= max(3, len(righe_pagine) // 3)}
    paragrafi, corrente, y_prec = [], [], None
    for righe in righe_pagine:
        for y, dim, testo in righe:
            if testo in da_scartare or re.fullmatch(r"\d{1,4}", testo):
                continue
            testo = re.sub(r"\b(?:\w ){2,}\w\b", lambda m: m.group(0).replace(" ", ""), testo)  # lettere spaziate
            if dim >= corpo * 1.3 and len(testo) < 90:
                if corrente:
                    paragrafi.append(" ".join(corrente)); corrente = []
                if paragrafi and paragrafi[-1].startswith("# ") and y_prec is not None and (y - y_prec) < dim * 2.2:
                    paragrafi[-1] += " " + testo          # titolo su più righe
                else:
                    paragrafi.append("# " + testo)
                y_prec = y
                continue
            nuovo = y_prec is not None and (y - y_prec) > corpo * 1.9
            if nuovo and corrente:
                paragrafi.append(" ".join(corrente)); corrente = []
            if corrente and corrente[-1].endswith(("-", "\u00ad")) and testo[:1].islower():
                corrente[-1] = corrente[-1][:-1] + testo
            else:
                corrente.append(testo)
            y_prec = y
        y_prec = None
    if corrente:
        paragrafi.append(" ".join(corrente))
    rapporto.avviso("ING-PDF", "Conversione da PDF euristica: rileggere titoli, paragrafi e note",
                    "Il PDF non conserva la struttura logica; se esiste il file sorgente (.docx/.odt) usarlo.")
    return "\n\n".join(paragrafi) + "\n"


def normalizza(md: str, rapporto: Rapporto, titolo_libro: str = "") -> str:
    md = md.replace("\r\n", "\n").replace("\r", "\n").replace(" ", " ").replace("﻿", "")
    righe = [r.rstrip() for r in md.split("\n")]

    # separatori di scena
    n_sep = 0
    for i, r in enumerate(righe):
        if _SEPARATORI.match(r) and r.strip() not in ("---",):
            if r.strip() != "* * *":
                righe[i] = "* * *"
                n_sep += 1
    if n_sep:
        rapporto.info("ING-SEP", f"{n_sep} separatori di scena normalizzati in «* * *»")

    md = "\n".join(righe)
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    md = re.sub(r"\\\n", "\n", md)                      # interruzioni di riga manuali di Word
    md = re.sub(r"(?m)^#{1,6}\s*$\n?", "", md)            # titoli vuoti

    livelli = Counter(len(m.group(1)) for m in re.finditer(r"(?m)^(#{1,6})\s+\S", md))
    # titolo del libro ripetuto come unico H1 in testa
    primo = re.match(r"\s*#\s+(.+)\n", md)
    if primo and livelli.get(1, 0) == 1 and livelli.get(2, 0) >= 2:
        if not titolo_libro or primo.group(1).strip().lower() == titolo_libro.strip().lower():
            md = md[primo.end():]
            rapporto.info("ING-TIT", "Rimosso il titolo del libro ripetuto in testa al testo (va nel frontespizio)")
            livelli = Counter(len(m.group(1)) for m in re.finditer(r"(?m)^(#{1,6})\s+\S", md))
    if livelli and min(livelli) > 1:
        salto = min(livelli) - 1
        md = re.sub(r"(?m)^(#{2,6})(\s+)", lambda m: "#" * (len(m.group(1)) - salto) + m.group(2), md)
        rapporto.info("ING-LIV", f"Livelli dei titoli promossi di {salto}: i capitoli sono ora titoli di primo livello")
    if not livelli:
        candidati = [r for r in md.split("\n\n") if _CAPITOLO_TESTUALE.match(r.strip()) and len(r) < 80]
        if candidati:
            for c in candidati:
                md = md.replace("\n\n" + c + "\n\n", "\n\n# " + c.strip() + "\n\n", 1)
            rapporto.avviso("ING-CAP", f"Nessun titolo marcato: {len(candidati)} righe «Capitolo…» convertite in titoli",
                            "Verificare; se i titoli contengono già il numero impostare stile.numerazione_capitoli: nessuna.")
        else:
            rapporto.avviso("ING-NOCAP", "Il testo non contiene titoli di capitolo",
                            "Il libro sarà composto come testo unico; marcare i capitoli con «# Titolo» se esistono.")

    # sezioni che la skill rigenera
    for m in list(re.finditer(r"(?m)^#\s+(.+)$", md)):
        if m.group(1).strip().lower() in _SEZIONI_GENERATE:
            rapporto.avviso("ING-GEN", f"Sezione «{m.group(1).strip()}» presente nel manoscritto",
                            "Indice e colophon sono generati dalla skill: eliminarla dal manoscritto per evitare doppioni.")
    if re.search(r"(?m)^#\s+.*\{[^}]*\}\s*$", md) is None and re.search(r"(?m)^#{1,6}\s+(capitolo|chapter)\s+\w+\s*$", md, re.I):
        rapporto.info("ING-NUM", "I titoli contengono già «Capitolo N»",
                      "Per evitare la doppia numerazione impostare stile.numerazione_capitoli: nessuna.")
    return md


def statistiche(md: str) -> dict:
    testo = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", md)
    testo = re.sub(r"\[\^[^\]]+\]", "", testo)
    parole = re.findall(r"[\wÀ-ÿ’']+", testo)
    return {
        "parole": len(parole),
        "caratteri": len(testo),
        "capitoli": len(re.findall(r"(?m)^#\s+\S", md)),
        "sottotitoli": len(re.findall(r"(?m)^#{2,3}\s+\S", md)),
        "note": len(re.findall(r"(?m)^\[\^[^\]]+\]:", md)),
        "immagini": [p for _, p in immagini_markdown(md)],
    }


def ingerisci(progetto: Progetto, sorgente: Path) -> Rapporto:
    sorgente = Path(sorgente).expanduser().resolve()
    if not sorgente.exists():
        raise ErroreKDP(f"File del manoscritto non trovato: {sorgente}")
    r = Rapporto("Ingestione del manoscritto")
    orig = progetto.sorgente / "originale"
    orig.mkdir(parents=True, exist_ok=True)
    copia = orig / sorgente.name
    if copia.resolve() != sorgente:
        shutil.copy2(sorgente, copia)
    ext = sorgente.suffix.lower()
    if ext in FORMATI_PANDOC:
        md = _da_pandoc(copia, FORMATI_PANDOC[ext], progetto.sorgente)
        r.ok("ING-FMT", f"Convertito da {ext} con Pandoc")
    elif ext in FORMATI_TESTO:
        md = leggi_testo(sorgente)
        for _, img in immagini_markdown(md):
            if immagine_esterna(img):
                continue          # segnalata più sotto, mai copiata
            src = (sorgente.parent / img)
            if src.exists():
                dst = progetto.sorgente / img
                dst.parent.mkdir(parents=True, exist_ok=True)
                if src.resolve() != dst.resolve():
                    shutil.copy2(src, dst)
            else:
                r.errore("ING-IMG", f"Immagine non trovata: {img}")
        r.ok("ING-FMT", f"Letto testo {ext}")
    elif ext == ".pdf":
        md = _da_pdf(sorgente, r)
    else:
        raise ErroreKDP(f"Formato non supportato: {ext}. Usare .docx, .odt, .rtf, .md, .txt, .epub, .html o .pdf")

    for _, img in immagini_markdown(md):
        motivo = immagine_esterna(img)
        if motivo:
            r.errore("ING-IMG-EST", f"Immagine fuori dal progetto non importata: {img} ({motivo})",
                     "Copiare l'immagine accanto al manoscritto e citarla con un percorso relativo.")
    md = normalizza(md, r, progetto.libro.get("titolo", ""))
    scrivi_testo(progetto.manoscritto, md)
    st = statistiche(md)
    r.info("ING-STAT", f"{st['parole']} parole, {st['capitoli']} capitoli, {st['note']} note, {len(st['immagini'])} immagini")
    if st["parole"] < 2500:
        r.avviso("ING-BREVE", "Testo molto breve per un volume cartaceo",
                 "Il cartaceo KDP richiede un numero minimo di pagine: vedere la verifica dell'interno.")
    return r
