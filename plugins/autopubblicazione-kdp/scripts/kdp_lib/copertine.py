"""Copertine: ebook (JPEG RGB) e cartacee avvolgenti (PDF appiattito a 300 dpi), più anteprime con guide.

Tre vie di grafica, scelte per libro (copertina.via):
  tipografica  composizione originale in codice (modelli classica | moderna | minimale | geometrica)
  immagine     illustrazione fornita dall'autore o generata con un connettore AI (modello «immagine»)
La composizione (titolo, autore, dorso, quarta, area del codice a barre) è sempre generata dalla skill.
"""
from __future__ import annotations

import io
import random
import shutil
from pathlib import Path

from .config import ParametriKDP, Progetto
from .specifiche import chiave_carta, geometria_copertina, geometria_ebook
from .util import FONT_DIR, TEMPLATE_DIR, ErroreKDP, Rapporto, salva_json

PALETTE = {
    "notte":      {"sfondo": "#16223B", "testo": "#F3EAD8", "accento": "#C9A646", "testo_su_accento": "#16223B"},
    "carta":      {"sfondo": "#F2EADB", "testo": "#2A2522", "accento": "#8C2F39", "testo_su_accento": "#F2EADB"},
    "salvia":     {"sfondo": "#DCE4D4", "testo": "#1F2D22", "accento": "#4F7058", "testo_su_accento": "#F4F6F1"},
    "inchiostro": {"sfondo": "#121212", "testo": "#F2F0EB", "accento": "#D9542B", "testo_su_accento": "#121212"},
    "mare":       {"sfondo": "#0E4A59", "testo": "#F6F1E6", "accento": "#E0AE3C", "testo_su_accento": "#0E4A59"},
    "terracotta": {"sfondo": "#EFE0CC", "testo": "#3A2418", "accento": "#A9502A", "testo_su_accento": "#FFF8EE"},
    "giallo":     {"sfondo": "#F0C02F", "testo": "#141414", "accento": "#141414", "testo_su_accento": "#F0C02F"},
}
PER_GENERE = {"narrativa": ["notte", "mare", "carta", "terracotta"], "saggistica": ["carta", "salvia", "inchiostro"],
              "manualistica": ["inchiostro", "salvia", "mare"], "poesia": ["carta", "salvia"],
              "ragazzi": ["giallo", "mare", "terracotta"]}

STILI = {
    "classica":   {"font_titolo": "Cormorant", "peso_titolo": "semibold", "corpo_titolo": 0.115, "titolo_maiuscolo": False,
                   "spaziatura_titolo": 0.0, "allineamento": "centro", "autore_maiuscolo": False, "corpo_autore": 0.058},
    "moderna":    {"font_titolo": "Fira Sans", "peso_titolo": "semibold", "corpo_titolo": 0.13, "titolo_maiuscolo": False,
                   "spaziatura_titolo": -0.01, "allineamento": "sinistra", "autore_maiuscolo": True, "corpo_autore": 0.045},
    "minimale":   {"font_titolo": "EB Garamond", "peso_titolo": "regular", "corpo_titolo": 0.085, "titolo_maiuscolo": False,
                   "spaziatura_titolo": 0.0, "allineamento": "centro", "autore_maiuscolo": False, "corpo_autore": 0.045},
    "geometrica": {"font_titolo": "Bebas Neue", "peso_titolo": "regular", "corpo_titolo": 0.17, "titolo_maiuscolo": True,
                   "spaziatura_titolo": 0.03, "allineamento": "centro", "autore_maiuscolo": True, "corpo_autore": 0.05},
    "immagine":   {"font_titolo": "Cormorant", "peso_titolo": "semibold", "corpo_titolo": 0.125, "titolo_maiuscolo": False,
                   "spaziatura_titolo": 0.0, "allineamento": "centro", "autore_maiuscolo": True, "corpo_autore": 0.045},
}


# ---------------------------------------------------------------- colore e contrasto (WCAG 2.x)
def _lum(hexcol: str) -> float:
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrasto(a: str, b: str) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def scegli_palette(progetto: Progetto) -> dict:
    cfg = progetto.cfg["copertina"]
    scelta = cfg.get("palette", "auto")
    if isinstance(scelta, dict):
        base = {**PALETTE["carta"], **scelta}
    elif isinstance(scelta, str) and scelta in PALETTE:
        base = dict(PALETTE[scelta])
    else:
        candidati = PER_GENERE.get(progetto.libro.get("genere", "narrativa"), PER_GENERE["narrativa"])
        base = dict(PALETTE[candidati[int(cfg.get("seme", 7)) % len(candidati)]])
    base.setdefault("sfondo_retro", base["sfondo"])
    base.setdefault("testo_retro", base["testo"])
    base.setdefault("accento_retro", base["accento"])
    base.setdefault("sfondo_dorso", base["sfondo"])
    base.setdefault("testo_dorso", base["testo"])
    base.setdefault("velatura", "#000000")
    if (cfg.get("via") == "immagine" or cfg.get("modello") == "immagine") and (cfg.get("immagine_fronte") or "").strip():
        base["testo"] = "#FFFFFF"
    return base


def _hex(rgb) -> str:
    return "#%02X%02X%02X" % tuple(int(max(0, min(255, c))) for c in rgb)


def palette_da_immagine(percorso: Path, base: dict) -> dict:
    """Retro e dorso in armonia con l'illustrazione: colore medio della fascia inferiore dell'immagine,
    scurito o schiarito finché il testo raggiunge un contrasto di almeno 7:1."""
    from PIL import Image
    with Image.open(percorso) as im:
        piccola = im.convert("RGB").resize((40, 64))
    fascia = [piccola.getpixel((x, y)) for x in range(40) for y in range(40, 64)]
    media = [sum(c[i] for c in fascia) / len(fascia) for i in range(3)]
    scuro = _lum(_hex(media)) < 0.3
    testo = "#F4EFE6" if scuro else "#1B1B1B"
    colore = list(media)
    for _ in range(30):
        if contrasto(_hex(colore), testo) >= 7.0:
            break
        colore = [c * 0.88 for c in colore] if scuro else [c + (255 - c) * 0.12 for c in colore]
    pal = dict(base)
    pal.update({"sfondo_retro": _hex(colore), "sfondo_dorso": _hex(colore), "testo_retro": testo,
                "testo_dorso": testo, "accento_retro": testo})
    return pal


def motivo(seme: int, palette: dict) -> list[dict]:
    """Motivo geometrico originale e deterministico (stesso seme, stesso disegno)."""
    rnd = random.Random(seme)
    forme = []
    schema = seme % 3
    acc, txt = palette["accento"], palette["testo"]
    # Zone riservate (frazioni dell'altezza): titolo e sottotitolo fino a 0,48; autore da 0,78.
    # Il motivo occupa la fascia 0,50–0,75, così non interferisce mai con i testi.
    if schema == 0:      # costellazione di cerchi
        for _ in range(12):
            r_ = rnd.uniform(0.025, 0.11)
            forme.append({"tipo": "cerchio", "x": rnd.uniform(0.08, 0.92), "y": rnd.uniform(0.5 + r_ * 0.62, 0.75 - r_ * 0.62),
                          "r": r_, "pieno": rnd.random() < 0.55,
                          "colore": acc if rnd.random() < 0.7 else txt, "trasparenza": rnd.uniform(0.35, 0.8)})
    elif schema == 1:    # fasci di linee oblique
        for i in range(18):
            y = 0.56 + i * 0.011
            forme.append({"tipo": "linea", "x1": -0.05, "y1": y + rnd.uniform(-0.006, 0.006), "x2": 1.05,
                          "y2": y - 0.06 + rnd.uniform(-0.01, 0.01), "spessore": rnd.uniform(0.002, 0.008),
                          "colore": acc if i % 3 else txt, "trasparenza": rnd.uniform(0.2, 0.7)})
    else:                # griglia di rettangoli sfalsati
        for r_ in range(3):
            for c_ in range(5):
                if rnd.random() < 0.6:
                    forme.append({"tipo": "rettangolo", "x": 0.03 + c_ * 0.19 + rnd.uniform(0, 0.02), "y": 0.52 + r_ * 0.075,
                                  "w": rnd.uniform(0.08, 0.17), "h": rnd.uniform(0.03, 0.06),
                                  "colore": acc if rnd.random() < 0.75 else txt, "trasparenza": rnd.uniform(0.15, 0.6)})
    return forme


# ---------------------------------------------------------------- composizione
def _dati(progetto: Progetto, modo: str, geometria: dict, guide: bool, immagine: str) -> dict:
    cfg = progetto.cfg["copertina"]
    modello = "immagine" if cfg.get("via") == "immagine" else cfg.get("modello", "classica")
    if modello == "immagine" and not immagine:
        modello = "classica"   # ripiego tipografico: l'errore è segnalato da _prepara_immagine
    if modello not in STILI:
        raise ErroreKDP(f"Modello di copertina sconosciuto: {modello} ({', '.join(STILI)})")
    pal = scegli_palette(progetto)
    if modello == "immagine" and immagine:
        pal = palette_da_immagine(Path(geometria.get("_cartella", ".")) / immagine, pal)
    serie = progetto.libro.get("serie") or {}
    testo_serie = ""
    if serie.get("nome"):
        testo_serie = progetto.t(serie["nome"]) + (f" · {serie['numero']}" if serie.get("numero") else "")
    stile = dict(STILI[modello])
    stile["font_testo"] = "EB Garamond"
    stile["allineamento"] = "sinistra" if stile["allineamento"] == "sinistra" else "centro"
    stile["velatura"] = True
    return {
        "modo": modo, "modello": modello, "guide": guide, "lingua": progetto.lingua,
        "regione": (progetto.libro.get("regione") or "IT").upper(),
        "titolo": progetto.titolo, "sottotitolo": progetto.sottotitolo, "autore": progetto.autore,
        "titolo_dorso": progetto.titolo, "serie": testo_serie,
        "quarta": progetto.t((progetto.libro.get("quarta_di_copertina") or "").strip()),
        "biografia": progetto.t((progetto.libro.get("biografia_autore") or "").strip())
        if len((progetto.libro.get("biografia_autore") or "").split()) <= 90 else "",
        "palette": pal, "stile": stile, "font_titolo": cfg.get("font_titolo") or "",
        "immagine_fronte": immagine, "motivo": motivo(int(cfg.get("seme", 7)), pal),
        "testo_dorso": bool(geometria.get("testo_dorso_ammesso", False)),
        "dorso_direzione": progetto.stile.get("dorso_direzione", "dal_basso"),
        "geometria": geometria,
    }


def _compila(cartella: Path, fmt: str = "pdf", ppi: int | None = None) -> bytes:
    import typst
    try:
        return typst.compile(str(cartella / "copertina.typ"), root=str(cartella), font_paths=[str(FONT_DIR)],
                             format=fmt, ppi=ppi)
    except Exception as exc:
        raise ErroreKDP(f"Typst non è riuscito a comporre la copertina:\n{exc}") from exc


def _prepara_immagine(progetto: Progetto, cartella: Path, r: Rapporto, px_minimi: tuple[int, int], nome: str) -> str:
    sorg = (progetto.cfg["copertina"].get("immagine_fronte") or "").strip()
    if not sorg:
        r.errore("COP-IMG", "Via «immagine» scelta ma copertina.immagine_fronte è vuoto",
                 "Indicare il file dell'illustrazione; nel frattempo la copertina usa il modello tipografico «classica».")
        return ""
    p = Path(sorg)
    if not p.is_absolute():
        p = progetto.dir / p
    if not p.exists():
        r.errore("COP-IMG", f"Immagine di copertina non trovata: {sorg}")
        return ""
    from PIL import Image
    with Image.open(p) as im:
        w, h = im.size
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        dest = cartella / f"fronte-{nome}.jpg"
        im.convert("RGB").save(dest, "JPEG", quality=95)
    pw, ph = px_minimi
    if w < pw or h < ph:
        r.avviso("COP-IMG-RIS", f"Immagine {w}×{h} px sotto i {pw}×{ph} px richiesti per 300 dpi ({nome})",
                 "Rigenerare o ingrandire l'immagine: a stampa risulterebbe sgranata.")
    else:
        r.ok("COP-IMG-RIS", f"Risoluzione immagine adeguata per {nome}: {w}×{h} px (minimo {pw}×{ph})")
    rap_img, rap_pan = w / h, pw / ph
    if abs(rap_img - rap_pan) / rap_pan > 0.08:
        r.info("COP-IMG-RIT", f"Proporzioni diverse dal pannello ({nome}): l'immagine sarà ritagliata al centro",
               f"immagine {rap_img:.3f}, pannello {rap_pan:.3f}")
    return dest.name


def _controlli_colore(pal: dict, r: Rapporto, modello: str) -> None:
    coppie = [("testo", "sfondo", "titolo e autore sul fronte"), ("testo_retro", "sfondo_retro", "quarta di copertina"),
              ("testo_dorso", "sfondo_dorso", "dorso")]
    if modello == "moderna":
        coppie.append(("testo_su_accento", "accento", "autore sulla fascia"))
    if modello == "immagine":
        coppie = coppie[1:]
        r.info("COP-CONTR-IMG", "Contrasto del testo sull'immagine non misurabile in anticipo",
               "Verificare l'anteprima: il testo bianco poggia su una velatura scura.")
    for a, b, dove in coppie:
        cr = contrasto(pal[a], pal[b])
        if cr < 3.0:
            r.errore("COP-CONTR", f"Contrasto insufficiente per {dove}: {cr:.2f}:1")
        elif cr < 4.5:
            r.avviso("COP-CONTR", f"Contrasto modesto per {dove}: {cr:.2f}:1 (consigliato ≥ 4,5:1)")
        else:
            r.ok("COP-CONTR", f"Contrasto adeguato per {dove}: {cr:.2f}:1")


def _trabocchi(cartella: Path, r: Rapporto) -> list[str]:
    """Testi che non entrano nei riquadri (marcatori <trabocco> scritti dal modello Typst)."""
    import json as _json
    import typst
    try:
        voci = typst.query(str(cartella / "copertina.typ"), "<trabocco>", field="value", root=str(cartella),
                           font_paths=[str(FONT_DIR)])
        nomi = sorted(set(_json.loads(voci))) if isinstance(voci, str) else sorted(set(voci))
    except Exception as exc:  # la verifica non deve bloccare la generazione
        r.avviso("COP-TRABOCCO", "Controllo dei testi eccedenti non eseguito", str(exc)[:120])
        return []
    salva_json(cartella / "trabocchi.json", nomi)
    for n in nomi:
        r.errore("COP-TRABOCCO", f"Testo che non entra nello spazio disponibile: {n}",
                 "Accorciare il testo o scegliere un formato più grande.")
    return nomi


def _appiattisci(pdf: bytes, dpi: int = 300) -> bytes:
    """Rasterizza la copertina a 300 dpi in un PDF a pagina singola senza trasparenze (richiesta KDP)."""
    import pymupdf
    from PIL import Image
    src = pymupdf.open(stream=pdf, filetype="pdf")
    pagina = src[0]
    pix = pagina.get_pixmap(dpi=dpi, alpha=False, colorspace=pymupdf.csRGB)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=95, dpi=(dpi, dpi), subsampling=0)
    out = pymupdf.open()
    nuova = out.new_page(width=pagina.rect.width, height=pagina.rect.height)
    nuova.insert_image(nuova.rect, stream=buf.getvalue())
    out.set_metadata({"title": "Copertina", "producer": "autopubblicazione-kdp"})
    return out.tobytes(garbage=4, deflate=True)


def _anteprima(pdf: bytes, dest: Path, dpi: int = 60) -> Path:
    import pymupdf
    pix = pymupdf.open(stream=pdf, filetype="pdf")[0].get_pixmap(dpi=dpi)
    pix.save(dest)
    return dest


def copertina_ebook(progetto: Progetto, par: ParametriKDP) -> tuple[Rapporto, Path]:
    """Fronte 1600×2560 px. Se l'ebook non è fra i formati attivi, il file serve solo ai materiali
    promozionali e resta in lavoro/ (non entra nel pacchetto di caricamento)."""
    r = Rapporto("Copertina ebook" if progetto.formato_attivo("ebook") else "Fronte per i materiali promozionali")
    cart = progetto.cartella_lavoro("copertina-ebook")
    shutil.copy2(TEMPLATE_DIR / "copertina.typ", cart / "copertina.typ")
    geo = geometria_ebook(par)
    w_px, h_px = geo["px"]
    geo_typst = {"larghezza": geo["larghezza"], "altezza": geo["altezza"], "sicurezza": geo["sicurezza"],
                 "bordi": geo["sicurezza"], "dorso_margine_testo": 0, "dorso_margine_verticale": 0}
    img = _prepara_immagine(progetto, cart, r, (w_px, h_px), "ebook") if progetto.cfg["copertina"].get("via") == "immagine" else ""
    dati = _dati(progetto, "ebook", {**geo_typst, "_cartella": str(cart)}, False, img)
    salva_json(cart / "copertina.json", dati)
    _controlli_colore(dati["palette"], r, dati["modello"])
    png = _compila(cart, "png", ppi=geo["dpi"])
    _trabocchi(cart, r)
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if im.size != (w_px, h_px):
        im = im.resize((w_px, h_px), Image.LANCZOS)
    out = (progetto.cartella_uscita("ebook") if progetto.formato_attivo("ebook") else cart) / f"{progetto.slug}-copertina-ebook.jpg"
    im.save(out, "JPEG", quality=92, optimize=True, dpi=(300, 300))
    mb = out.stat().st_size / 1_048_576
    e = par["ebook"]["copertina"]
    if mb > float(e["dimensione_massima_mb"]):
        r.errore("COP-EB-DIM", f"File di {mb:.1f} MB oltre il limite di {e['dimensione_massima_mb']} MB")
    r.ok("COP-EB", f"Copertina ebook {w_px}×{h_px} px, JPEG RGB, {mb:.2f} MB", out.name)
    return r, out


def copertina_cartacea(progetto: Progetto, par: ParametriKDP, tipo: str, pagine: int) -> tuple[Rapporto, Path | None]:
    r = Rapporto(f"Copertina {tipo}")
    cfg = progetto.kdp[tipo]
    chiave = chiave_carta(cfg.get("inchiostro", "bn"), cfg.get("carta", "crema"))
    geo = geometria_copertina(par, tipo, cfg["formato"], pagine, chiave, cfg.get("calcolatore"))
    cart = progetto.cartella_lavoro(f"copertina-{tipo}")
    shutil.copy2(TEMPLATE_DIR / "copertina.typ", cart / "copertina.typ")
    px = (round((geo["larghezza"] - geo["dorso"] - geo["esterno"] - geo["rifilo_larghezza"]) * 300),
          round(geo["altezza"] * 300))
    img = _prepara_immagine(progetto, cart, r, px, tipo) if progetto.cfg["copertina"].get("via") == "immagine" else ""
    dati = _dati(progetto, "avvolgente", {**geo, "_cartella": str(cart)}, False, img)
    if not geo["testo_dorso_ammesso"]:
        r.info("COP-DORSO", f"{pagine} pagine: testo sul dorso non ammesso (minimo {par['cartaceo']['testo_dorso_pagine_minime']})")
    else:
        spessore_utile = geo["dorso"] - 2 * geo["dorso_margine_testo"]
        corpo = min(spessore_utile * 72 * 0.9, 13)
        if corpo < float(par["cartaceo"]["corpo_minimo_pt"]):
            dati["testo_dorso"] = False
            r.info("COP-DORSO", f"Dorso di {geo['dorso']:.3f}\": testo omesso perché risulterebbe sotto "
                                f"{par['cartaceo']['corpo_minimo_pt']} pt")
        else:
            r.ok("COP-DORSO", f"Testo sul dorso a circa {corpo:.1f} pt", f"dorso {geo['dorso']:.3f}\"")
    if geo.get("provvisoria"):
        r.errore("COP-RIGIDA-CALC", "Copertina rigida PROVVISORIA: mancano i valori del calcolatore KDP",
                 "Inserire larghezza totale, altezza totale e dorso in kdp.rigida.calcolatore e rigenerare "
                 "(https://kdp.amazon.com/en_US/cover-calculator). Il file serve solo ad approvare la grafica.")
    salva_json(cart / "copertina.json", dati)
    _controlli_colore(dati["palette"], r, dati["modello"])
    vettoriale = _compila(cart, "pdf")
    _trabocchi(cart, r)
    finale = _appiattisci(vettoriale, 300)
    suff = "-PROVVISORIA" if geo.get("provvisoria") else ""
    out = progetto.cartella_uscita(tipo) / f"{progetto.slug}-copertina-{tipo}{suff}.pdf"
    out.write_bytes(finale)
    # anteprime: senza guide e con guide di rifilo, dorso, zone sicure e area del codice a barre
    _anteprima(vettoriale, progetto.cartella_uscita(tipo) / f"{progetto.slug}-copertina-{tipo}-anteprima.png")
    dati["guide"] = True
    salva_json(cart / "copertina.json", dati)
    con_guide = _compila(cart, "pdf")
    _anteprima(con_guide, progetto.cartella_uscita(tipo) / f"{progetto.slug}-copertina-{tipo}-guide.png", dpi=80)
    salva_json(cart / "geometria.json", geo)
    mb = out.stat().st_size / 1_048_576
    r.ok("COP-CART", f"Copertina {geo['larghezza']:.3f}×{geo['altezza']:.3f}\" (dorso {geo['dorso']:.3f}\"), "
                     f"PDF appiattito a 300 dpi, {mb:.1f} MB", out.name)
    return r, out
