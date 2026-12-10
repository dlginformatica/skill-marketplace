#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
genera_dpia.py — Genera DOCX + PDF (con mappa dei rischi) da una DPIA in Markdown.

Uso:
    python3 genera_dpia.py DPIA_nome.md [--rischi rischi.json] [--out cartella]

Input:
  - DPIA_nome.md : il documento DPIA compilato (forma canonica, fonte di verita').
  - rischi.json  : opzionale; valori per la mappa dei rischi, formato:
        {"rischi": [
            {"nome": "Accesso illegittimo", "g": 3, "p": 2, "g_res": 2, "p_res": 1},
            {"nome": "Modifica indesiderata", "g": 2, "p": 2, "g_res": 2, "p_res": 1},
            {"nome": "Scomparsa", "g": 2, "p": 2, "g_res": 1, "p_res": 1}
        ]}
    Se assente, lo script tenta di estrarre i valori dalla tabella 5.2 del Markdown.

Output (nella cartella --out, default = cartella del file di input):
  - DPIA_nome.docx
  - DPIA_nome.pdf
  - DPIA_nome_mappa-rischi.png

Dipendenze: python-docx, matplotlib, reportlab  (pip install python-docx matplotlib reportlab)
In alternativa, per la massima qualita' tipografica, usare il .md come sorgente con le
skill docx/pdf dell'ambiente (pandoc/docx-js), mantenendo questo script come fallback.
"""

import argparse
import json
import re
import sys
from pathlib import Path

LIVELLI = {1: "Trascurabile", 2: "Limitata", 3: "Significativa", 4: "Massima"}


# --------------------------------------------------------------------------- #
# Parsing del Markdown
# --------------------------------------------------------------------------- #
def leggi_md(percorso: Path) -> str:
    testo = percorso.read_text(encoding="utf-8")
    if testo.startswith("﻿"):
        testo = testo.lstrip("﻿")
    return testo


def estrai_rischi_da_md(testo: str):
    """Estrae G/P iniziali (tab. 5.1) e residui (tab. 5.2) se presenti."""
    rischi = []
    nomi = ("Accesso illegittimo", "Modifica indesiderata", "Scomparsa")
    for nome in nomi:
        iniz = re.search(
            rf"\|\s*{re.escape(nome)}[^|]*\|(?:[^|]*\|){{4}}\s*([1-4])[^|]*\|\s*([1-4])[^|]*\|",
            testo,
        )
        res = re.search(
            rf"\|\s*{re.escape(nome)}[^|]*\|[^|]*\|[^|]*\|\s*([1-4])[^|]*\|\s*([1-4])[^|]*\|",
            testo,
        )
        if iniz:
            voce = {"nome": nome, "g": int(iniz.group(1)), "p": int(iniz.group(2))}
            if res:
                voce["g_res"] = int(res.group(1))
                voce["p_res"] = int(res.group(2))
            rischi.append(voce)
    return rischi


# --------------------------------------------------------------------------- #
# Mappa dei rischi
# --------------------------------------------------------------------------- #
def genera_mappa(rischi, percorso_png: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(7.5, 6.5))
    colori = {
        (1, 1): "#c8e6c9", (1, 2): "#c8e6c9", (2, 1): "#c8e6c9",
        (2, 2): "#fff9c4", (1, 3): "#fff9c4", (3, 1): "#fff9c4",
        (1, 4): "#ffe0b2", (4, 1): "#ffe0b2", (2, 3): "#ffe0b2", (3, 2): "#ffe0b2",
    }
    for x in range(1, 5):
        for y in range(1, 5):
            colore = colori.get((x, y), "#ffcdd2")
            ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1,
                                   facecolor=colore, edgecolor="white", lw=2))

    marcatori = ["o", "s", "D"]
    palette = ["#1565c0", "#6a1b9a", "#2e7d32"]
    for i, r in enumerate(rischi):
        m, c = marcatori[i % 3], palette[i % 3]
        ax.scatter(r["p"], r["g"], s=260, marker=m, facecolors="none",
                   edgecolors=c, linewidths=2.5,
                   label=f"{r['nome']} — iniziale (G{r['g']}/P{r['p']})")
        if "g_res" in r and "p_res" in r:
            ax.scatter(r["p_res"], r["g_res"], s=260, marker=m, color=c,
                       label=f"{r['nome']} — residuo (G{r['g_res']}/P{r['p_res']})")
            ax.annotate("", xy=(r["p_res"], r["g_res"]), xytext=(r["p"], r["g"]),
                        arrowprops=dict(arrowstyle="->", color=c, lw=1.4, ls="--"))

    ax.set_xlim(0.5, 4.5)
    ax.set_ylim(0.5, 4.5)
    ax.set_xticks(range(1, 5))
    ax.set_yticks(range(1, 5))
    ax.set_xticklabels([f"{k}. {v}" for k, v in LIVELLI.items()], fontsize=9)
    ax.set_yticklabels([f"{k}. {v}" for k, v in LIVELLI.items()], fontsize=9)
    ax.set_xlabel("Probabilità", fontsize=11, fontweight="bold")
    ax.set_ylabel("Gravità", fontsize=11, fontweight="bold")
    ax.set_title("Mappa dei rischi (metodo PIA CNIL)\n○ iniziale → ● residuo",
                 fontsize=12, fontweight="bold")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8, ncol=2)
    ax.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(percorso_png, dpi=200, bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
# DOCX
# --------------------------------------------------------------------------- #
def md_a_docx(testo: str, mappa_png: Path, percorso_docx: Path):
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()
    stile = doc.styles["Normal"]
    stile.font.name = "Calibri"
    stile.font.size = Pt(10.5)

    def aggiungi_tabella(righe):
        celle = [
            [c.strip() for c in riga.strip().strip("|").split("|")]
            for riga in righe
            if not re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", riga)
        ]
        if not celle:
            return
        n_col = max(len(r) for r in celle)
        tab = doc.add_table(rows=len(celle), cols=n_col)
        tab.style = "Light Grid Accent 1"
        for i, riga in enumerate(celle):
            for j in range(n_col):
                testo_cella = riga[j] if j < len(riga) else ""
                testo_cella = re.sub(r"\*\*(.+?)\*\*", r"\1", testo_cella)
                testo_cella = re.sub(r"\*(.+?)\*", r"\1", testo_cella)
                cella = tab.cell(i, j)
                cella.text = testo_cella
                if i == 0:
                    for run in cella.paragraphs[0].runs:
                        run.bold = True

    def aggiungi_paragrafo(linea):
        p = doc.add_paragraph()
        pos = 0
        for m in re.finditer(r"\*\*(.+?)\*\*|\*(.+?)\*", linea):
            if m.start() > pos:
                p.add_run(linea[pos:m.start()])
            run = p.add_run(m.group(1) or m.group(2))
            if m.group(1):
                run.bold = True
            else:
                run.italic = True
            pos = m.end()
        if pos < len(linea):
            p.add_run(linea[pos:])

    righe = testo.splitlines()
    i = 0
    while i < len(righe):
        linea = righe[i]
        if linea.startswith("|"):
            blocco = []
            while i < len(righe) and righe[i].startswith("|"):
                blocco.append(righe[i])
                i += 1
            aggiungi_tabella(blocco)
            continue
        if linea.startswith("#"):
            livello = min(len(linea) - len(linea.lstrip("#")), 4)
            titolo = linea.lstrip("#").strip()
            h = doc.add_heading(titolo, level=livello)
            for run in h.runs:
                run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
            if "5.3" in titolo or "Mappa dei rischi" in titolo:
                if mappa_png and mappa_png.exists():
                    par = doc.add_paragraph()
                    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    par.add_run().add_picture(str(mappa_png), width=Inches(5.8))
        elif linea.strip().startswith(("- ", "* ")):
            doc.add_paragraph(
                re.sub(r"\*\*(.+?)\*\*", r"\1", linea.strip()[2:]),
                style="List Bullet",
            )
        elif re.match(r"^\s*\d+\.\s", linea):
            doc.add_paragraph(
                re.sub(r"^\s*\d+\.\s*", "",
                       re.sub(r"\*\*(.+?)\*\*", r"\1", linea)),
                style="List Number",
            )
        elif linea.strip() == "---":
            doc.add_paragraph()
        elif linea.strip():
            aggiungi_paragrafo(linea)
        i += 1

    doc.save(percorso_docx)


# --------------------------------------------------------------------------- #
# PDF
# --------------------------------------------------------------------------- #
def md_a_pdf(testo: str, mappa_png: Path, percorso_pdf: Path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image,
    )
    from xml.sax.saxutils import escape

    stili = getSampleStyleSheet()
    s_h = {
        1: ParagraphStyle("H1", parent=stili["Heading1"], textColor=colors.HexColor("#1f3a5f")),
        2: ParagraphStyle("H2", parent=stili["Heading2"], textColor=colors.HexColor("#1f3a5f")),
        3: ParagraphStyle("H3", parent=stili["Heading3"], textColor=colors.HexColor("#1f3a5f")),
        4: ParagraphStyle("H4", parent=stili["Heading4"], textColor=colors.HexColor("#1f3a5f")),
    }
    s_corpo = ParagraphStyle("Corpo", parent=stili["BodyText"], fontSize=9.5, leading=13)
    s_cella = ParagraphStyle("Cella", parent=s_corpo, fontSize=8, leading=10.5)

    def fmt(t):
        t = escape(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
        return t

    elementi = []
    righe = testo.splitlines()
    i = 0
    while i < len(righe):
        linea = righe[i]
        if linea.startswith("|"):
            blocco = []
            while i < len(righe) and righe[i].startswith("|"):
                blocco.append(righe[i])
                i += 1
            celle = [
                [Paragraph(fmt(c.strip()), s_cella)
                 for c in riga.strip().strip("|").split("|")]
                for riga in blocco
                if not re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", riga)
            ]
            if celle:
                n_col = max(len(r) for r in celle)
                for r in celle:
                    while len(r) < n_col:
                        r.append(Paragraph("", s_cella))
                larghezza = (A4[0] - 4 * cm) / n_col
                tab = Table(celle, colWidths=[larghezza] * n_col, repeatRows=1)
                tab.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                     [colors.white, colors.HexColor("#f2f5f8")]),
                ]))
                elementi.append(tab)
                elementi.append(Spacer(1, 8))
            continue
        if linea.startswith("#"):
            livello = min(len(linea) - len(linea.lstrip("#")), 4)
            titolo = linea.lstrip("#").strip()
            elementi.append(Paragraph(fmt(titolo), s_h[livello]))
            if ("5.3" in titolo or "Mappa dei rischi" in titolo) and mappa_png and mappa_png.exists():
                elementi.append(Spacer(1, 6))
                elementi.append(Image(str(mappa_png), width=15 * cm, height=13 * cm,
                                      kind="proportional"))
                elementi.append(Spacer(1, 6))
        elif linea.strip().startswith(("- ", "* ")):
            elementi.append(Paragraph("• " + fmt(linea.strip()[2:]), s_corpo))
        elif linea.strip() == "---":
            elementi.append(Spacer(1, 10))
        elif linea.strip():
            elementi.append(Paragraph(fmt(linea), s_corpo))
            elementi.append(Spacer(1, 3))
        i += 1

    docu = SimpleDocTemplate(
        str(percorso_pdf), pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
        title="DPIA", author="dpia-it",
    )
    docu.build(elementi)


# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser(description="Genera DOCX+PDF della DPIA da Markdown.")
    ap.add_argument("md", help="File DPIA in Markdown")
    ap.add_argument("--rischi", help="JSON con i valori dei rischi", default=None)
    ap.add_argument("--out", help="Cartella di output", default=None)
    args = ap.parse_args()

    src = Path(args.md)
    if not src.exists():
        sys.exit(f"Errore: file non trovato: {src}")
    out_dir = Path(args.out) if args.out else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    testo = leggi_md(src)

    if args.rischi:
        rischi = json.loads(Path(args.rischi).read_text(encoding="utf-8"))["rischi"]
    else:
        rischi = estrai_rischi_da_md(testo)

    base = src.stem
    mappa_png = out_dir / f"{base}_mappa-rischi.png"
    if rischi:
        genera_mappa(rischi, mappa_png)
        print(f"[ok] Mappa dei rischi: {mappa_png}")
    else:
        mappa_png = None
        print("[avviso] Nessun valore di rischio trovato: mappa non generata.")

    docx_path = out_dir / f"{base}.docx"
    md_a_docx(testo, mappa_png, docx_path)
    print(f"[ok] DOCX: {docx_path}")

    pdf_path = out_dir / f"{base}.pdf"
    md_a_pdf(testo, mappa_png, pdf_path)
    print(f"[ok] PDF: {pdf_path}")


if __name__ == "__main__":
    main()
