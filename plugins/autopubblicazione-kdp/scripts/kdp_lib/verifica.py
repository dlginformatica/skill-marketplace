"""Verifiche tecniche pre-caricamento: interno PDF, copertine, EPUB, coerenza fra i file (quality gate).

Riproduce, per quanto possibile in locale, i controlli automatici del previewer KDP: formato pagina,
numero e parità delle pagine, font incorporati, corpo minimo, testo entro i margini, risoluzione delle
immagini, pagine bianche consecutive, dimensioni della copertina, area del codice a barre, coerenza
del titolo fra file e metadati.
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

from .config import ParametriKDP, Progetto
from .specifiche import chiave_carta, geometria_copertina, geometria_interno, limiti_pagine
from .util import Rapporto, immagine_esterna, immagini_markdown, leggi_testo

TOLL = 0.01   # pollici di tolleranza dimensionale


def _pt(x: float) -> float:
    return x / 72.0


def verifica_interno(progetto: Progetto, par: ParametriKDP, tipo: str, pdf: Path) -> Rapporto:
    import pymupdf
    r = Rapporto(f"Verifica interno — {tipo}")
    if not pdf or not Path(pdf).exists():
        r.errore("VI-FILE", "PDF dell'interno assente")
        return r
    cfg = progetto.kdp[tipo]
    doc = pymupdf.open(pdf)
    n = doc.page_count
    chiave = chiave_carta(cfg.get("inchiostro", "bn"), cfg.get("carta", "crema"))
    geo = geometria_interno(par, cfg["formato"], n, bool(cfg.get("bleed")))
    # formato pagina
    errate = [i + 1 for i, p in enumerate(doc)
              if abs(_pt(p.rect.width) - geo.pagina_larghezza) > TOLL or abs(_pt(p.rect.height) - geo.pagina_altezza) > TOLL]
    if errate:
        r.errore("VI-FORMATO", f"{len(errate)} pagine con formato diverso da {geo.pagina_larghezza}×{geo.pagina_altezza}\"",
                 f"pagine {errate[:10]}")
    else:
        r.ok("VI-FORMATO", f"Tutte le {n} pagine misurano {geo.pagina_larghezza}×{geo.pagina_altezza}\"")
    minimo, massimo = limiti_pagine(par, tipo, cfg["formato"], chiave)
    if n % 2:
        r.avviso("VI-PARI", f"Numero di pagine dispari ({n}): KDP arrotonda al pari aggiungendo una pagina bianca")
    if not (minimo <= n <= massimo):
        r.errore("VI-PAGINE", f"{n} pagine fuori dall'intervallo ammesso {minimo}–{massimo}")
    else:
        r.ok("VI-PAGINE", f"{n} pagine entro l'intervallo {minimo}–{massimo}")
    # font
    non_incorporati, corpo_min, fuori, img_bassa, bianche, max_bianche, sequenza = set(), 99.0, [], [], [], 0, 0
    img_alta = []
    gutter_min = geo.margine_interno_minimo
    esterno_min = geo.margine_esterno_minimo
    for i, p in enumerate(doc):
        for f in p.get_fonts(full=True):
            if f[1] in ("", "n/a") or f[2] == "Type3":
                non_incorporati.add(f[3])
        w, h = _pt(p.rect.width), _pt(p.rect.height)
        dispari = (i % 2 == 0)  # pagina 1 = recto
        testo = p.get_text("dict")
        ha_testo = False
        for b in testo["blocks"]:
            for riga in b.get("lines", []):
                for s in riga["spans"]:
                    if not s["text"].strip():
                        continue
                    ha_testo = True
                    corpo_min = min(corpo_min, s["size"])
                    x0, y0, x1, y1 = (_pt(v) for v in s["bbox"])
                    sx = x0 if dispari else w - x1           # distanza dal lato di cucitura
                    dx = (w - x1) if dispari else x0         # distanza dal lato esterno
                    if sx < gutter_min - TOLL or dx < esterno_min - TOLL or y0 < esterno_min - TOLL + 0 or (h - y1) < esterno_min - TOLL:
                        fuori.append(i + 1)
        for img in p.get_image_info():
            bw = _pt(img["bbox"][2] - img["bbox"][0])
            if bw > 0.2 and img.get("width"):
                dpi = img["width"] / bw
                if dpi < float(par["cartaceo"]["dpi_minimo_immagini"]) - 1:
                    img_bassa.append((i + 1, int(dpi)))
                elif dpi > float(par["cartaceo"].get("dpi_massimo_consigliato", 9999)) + 1:
                    img_alta.append((i + 1, int(dpi)))
        vuota = not ha_testo and not p.get_images()
        sequenza = sequenza + 1 if vuota else 0
        max_bianche = max(max_bianche, sequenza if i < n - 12 else 0)
        if vuota:
            bianche.append(i + 1)
    if non_incorporati:
        r.errore("VI-FONT", "Font non incorporati", ", ".join(sorted(non_incorporati)))
    else:
        r.ok("VI-FONT", "Tutti i font sono incorporati")
    lim_corpo = float(par["cartaceo"]["corpo_minimo_pt"])
    if corpo_min < lim_corpo - 0.05:
        r.errore("VI-CORPO", f"Testo in corpo {corpo_min:.1f} pt sotto il minimo di {lim_corpo} pt")
    else:
        r.ok("VI-CORPO", f"Corpo minimo rilevato {corpo_min:.1f} pt")
    if fuori:
        r.errore("VI-MARGINI", f"Testo oltre i margini minimi KDP in {len(set(fuori))} pagine", f"pagine {sorted(set(fuori))[:12]}")
    else:
        r.ok("VI-MARGINI", f"Testo entro i margini minimi (cucitura {gutter_min}\", esterno {esterno_min}\")")
    if img_bassa:
        r.avviso("VI-DPI", f"{len(img_bassa)} immagini sotto 300 dpi effettivi", "; ".join(f"p.{a}: {b} dpi" for a, b in img_bassa[:8]))
    if img_alta:
        r.info("VI-DPI-ALTA", f"{len(img_alta)} immagini oltre {par['cartaceo']['dpi_massimo_consigliato']} dpi effettivi: file più pesante senza guadagno di stampa",
               "; ".join(f"p.{a}: {b} dpi" for a, b in img_alta[:8]))
    lim = par["cartaceo"]["pagine_bianche_consecutive_max"]
    if max_bianche > int(lim["inizio_o_corpo"]):
        r.errore("VI-BIANCHE", f"{max_bianche} pagine bianche consecutive (massimo {lim['inizio_o_corpo']} prima della fine)")
    else:
        r.ok("VI-BIANCHE", f"Pagine bianche: {len(bianche)} in totale, al massimo {max_bianche} consecutive nel corpo")
    if doc.is_encrypted:
        r.errore("VI-CIFRATO", "PDF cifrato: KDP lo rifiuta")
    mb = Path(pdf).stat().st_size / 1_048_576
    if mb > float(par["cartaceo"]["dimensione_massima_mb"]):
        r.errore("VI-DIM", f"File di {mb:.0f} MB oltre il limite KDP")
    titolo_pdf = (doc.metadata or {}).get("title", "")
    if titolo_pdf and titolo_pdf.strip() != progetto.titolo.strip():
        r.avviso("VI-TITOLO", "Titolo nei metadati PDF diverso da libro.yaml", f"{titolo_pdf!r} ≠ {progetto.titolo!r}")
    testo_iniziale = " ".join(doc[k].get_text() for k in range(min(4, n)))
    parole_titolo = progetto.titolo.split()
    if not parole_titolo:
        r.errore("VI-FRONT", "Titolo del libro mancante in libro.yaml")
    elif parole_titolo[0] not in testo_iniziale:
        r.avviso("VI-FRONT", "Il titolo non compare nelle prime pagine dell'interno")
    # pagine bianche finali
    finali = 0
    for k in range(n - 1, -1, -1):
        if doc[k].get_text().strip() or doc[k].get_images():
            break
        finali += 1
    if finali > int(lim["fine"]):
        r.errore("VI-BIANCHE-FINE", f"{finali} pagine bianche in fondo (massimo {lim['fine']})")
    return r


def verifica_copertina(progetto: Progetto, par: ParametriKDP, tipo: str, pdf: Path, pagine: int) -> Rapporto:
    import pymupdf
    r = Rapporto(f"Verifica copertina — {tipo}")
    if not pdf or not Path(pdf).exists():
        r.errore("VC-FILE", "PDF della copertina assente")
        return r
    cfg = progetto.kdp[tipo]
    chiave = chiave_carta(cfg.get("inchiostro", "bn"), cfg.get("carta", "crema"))
    geo = geometria_copertina(par, tipo, cfg["formato"], pagine, chiave, cfg.get("calcolatore"))
    doc = pymupdf.open(pdf)
    if doc.page_count != 1:
        r.errore("VC-PAGINE", f"La copertina deve essere una pagina singola ({doc.page_count} trovate)")
    p = doc[0]
    w, h = _pt(p.rect.width), _pt(p.rect.height)
    if abs(w - geo["larghezza"]) > TOLL or abs(h - geo["altezza"]) > TOLL:
        r.errore("VC-DIM", f"Dimensioni {w:.3f}×{h:.3f}\" diverse da quelle attese {geo['larghezza']:.3f}×{geo['altezza']:.3f}\"",
                 f"{pagine} pagine, carta {chiave}")
    else:
        r.ok("VC-DIM", f"Dimensioni corrette {w:.3f}×{h:.3f}\" per {pagine} pagine ({chiave})")
    imgs = p.get_image_info()
    if imgs:
        dpi = imgs[0]["width"] / max(_pt(imgs[0]["bbox"][2] - imgs[0]["bbox"][0]), 0.01)
        (r.ok if dpi >= 299 else r.errore)("VC-DPI", f"Risoluzione della copertina {dpi:.0f} dpi")
    if geo.get("provvisoria"):
        r.errore("VC-PROVV", "Geometria provvisoria: mancano i valori del calcolatore KDP per la rigida")
    mb = Path(pdf).stat().st_size / 1_048_576
    (r.ok if mb <= 40 else r.avviso)("VC-PESO", f"Peso del file {mb:.1f} MB (consigliati ≤ 40 MB)")
    # controllo dell'area del codice a barre sul render (deve essere priva di elementi oltre lo sfondo)
    bc = geo["barcode"]
    clip = pymupdf.Rect(bc["x"] * 72, bc["y"] * 72, (bc["x"] + bc["w"]) * 72, (bc["y"] + bc["h"]) * 72)
    pix = p.get_pixmap(dpi=50, clip=clip)
    campioni = set()
    for y in range(0, pix.height, 3):
        for x in range(0, pix.width, 3):
            campioni.add(tuple(c // 24 for c in pix.pixel(x, y)))
    if len(campioni) > 2:
        r.errore("VC-BARCODE", "L'area del codice a barre contiene elementi grafici o testo",
                 "Lasciare l'area di 2×1,2\" libera: KDP vi applica il codice.")
    else:
        r.ok("VC-BARCODE", "Area del codice a barre libera")
    return r


def verifica_ebook(progetto: Progetto, par: ParametriKDP, epub: Path, copertina: Path | None) -> Rapporto:
    r = Rapporto("Verifica ebook")
    if not epub or not Path(epub).exists():
        r.errore("VE-FILE", "EPUB assente")
        return r
    with zipfile.ZipFile(epub) as z:
        nomi = z.namelist()
        if nomi[0] != "mimetype" or z.getinfo("mimetype").compress_type != zipfile.ZIP_STORED:
            r.errore("VE-MIME", "Il file mimetype deve essere il primo e non compresso")
        opf = next((n for n in nomi if n.endswith(".opf")), None)
        testo_opf = z.read(opf).decode("utf-8") if opf else ""
        html = [n for n in nomi if n.endswith((".xhtml", ".html"))]
        if len(html) >= int(par["ebook"]["file_html_max_numero"]):
            r.errore("VE-HTML", f"{len(html)} file HTML (limite {par['ebook']['file_html_max_numero']})")
        grandi = [n for n in html if z.getinfo(n).file_size > float(par["ebook"]["file_html_max_mb"]) * 1_048_576]
        if grandi:
            r.errore("VE-HTML-DIM", "File HTML oltre 30 MB", ", ".join(grandi))
    if 'properties="cover-image"' in testo_opf or 'name="cover"' in testo_opf:
        r.ok("VE-COP-INT", "Copertina interna dichiarata nel pacchetto EPUB")
    elif par["ebook"].get("copertina_interna_obbligatoria"):
        r.errore("VE-COP-INT", "Copertina interna assente: KDP la richiede negli EPUB",
                 "Generare le copertine e poi rigenerare l'ebook.")
    import html as _html
    if progetto.titolo and progetto.titolo not in _html.unescape(testo_opf):
        r.avviso("VE-TITOLO", "Titolo dell'OPF diverso da libro.yaml")
    from .ebook import epubcheck
    epubcheck(Path(epub), r)
    if copertina and Path(copertina).exists():
        from PIL import Image
        with Image.open(copertina) as im:
            w, h = im.size
            ok = max(w, h) >= int(par["ebook"]["copertina"]["lato_lungo_minimo_px"]) and max(w, h) <= int(par["ebook"]["copertina"]["lato_massimo_px"])
            (r.ok if ok and im.mode == "RGB" else r.errore)("VE-COP", f"Copertina ebook {w}×{h} px, modalità {im.mode}")
    else:
        r.errore("VE-COP", "Copertina ebook (JPEG) assente")
    return r


def verifica_testo_dorso(progetto: Progetto, tipo: str) -> Rapporto | None:
    """Esito della composizione del dorso registrato dalla compilazione (testo troppo lungo)."""
    f = progetto.lavoro / f"copertina-{tipo}" / "trabocchi.json"
    if not f.exists():
        return None
    r = Rapporto(f"Trabocchi di testo — copertina {tipo}")
    dati = json.loads(f.read_text(encoding="utf-8"))
    for voce in dati:
        r.errore("VC-TRABOCCO", f"Testo che non entra nello spazio disponibile: {voce}",
                 "Accorciare il testo o cambiare formato; l'anteprima con guide mostra il punto.")
    if not dati:
        r.ok("VC-TRABOCCO", "Nessun testo eccedente su fronte, dorso e quarta")
    return r


def verifica_completezza(progetto: Progetto, par: ParametriKDP) -> Rapporto:
    r = Rapporto("Completezza dei dati e validità dei parametri")
    for campo in progetto.mancanti():
        r.errore("DATI", f"Campo da completare: {campo}")
    if not progetto.mancanti():
        r.ok("DATI", "Tutti i campi necessari sono compilati")
    try:
        md = leggi_testo(progetto.manoscritto)
    except Exception:
        md = ""
    esterne = sorted({p for _, p in immagini_markdown(md) if immagine_esterna(p)})
    if esterne:
        r.errore("DATI-IMG-EST", f"{len(esterne)} immagini con percorso fuori da sorgente/", ", ".join(esterne))
    giorni = par.giorni_dalla_verifica()
    if par.obsoleti():
        r.avviso("PARAM-DATA", f"Parametri KDP verificati {giorni} giorni fa: ricontrollare le fonti prima della pubblicazione",
                 "Aggiornare dati/kdp-parametri.yaml e meta.data_verifica.")
    else:
        r.ok("PARAM-DATA", f"Parametri KDP verificati il {par.data_verifica} ({giorni} giorni fa)")
    return r


def salva_esiti(progetto: Progetto, rapporti: list[Rapporto]) -> Path:
    from .util import scrivi_testo
    out = progetto.cartella_uscita("verifiche") / "rapporto-verifiche.md"
    totale = {"ERRORE": 0, "AVVISO": 0}
    for rr in rapporti:
        c = rr.conteggi()
        totale["ERRORE"] += c["ERRORE"]
        totale["AVVISO"] += c["AVVISO"]
    testa = [f"# Rapporto di verifica — {progetto.titolo}", "",
             f"Errori bloccanti: **{totale['ERRORE']}**; avvisi: **{totale['AVVISO']}**. "
             "Un libro è pronto per il caricamento solo con zero errori; gli avvisi richiedono una decisione motivata.", ""]
    scrivi_testo(out, "\n".join(testa) + "\n".join(rr.markdown(2) for rr in rapporti))
    (out.parent / "rapporto-verifiche.json").write_text(json.dumps(
        [{"titolo": rr.titolo, "esiti": [e.__dict__ for e in rr.esiti]} for rr in rapporti], ensure_ascii=False, indent=2),
        encoding="utf-8")
    return out
