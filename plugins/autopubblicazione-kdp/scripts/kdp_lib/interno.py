"""Interno stampabile (copertina flessibile o rigida) composto con Typst a partire da manoscritto.md.

La compilazione è iterativa: il margine di cucitura minimo di KDP dipende dal numero di pagine,
che a sua volta dipende dai margini; si ricompila finché la fascia di pagine si stabilizza.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from .config import ParametriKDP, Progetto
from .servizio import NUMERI_IN_LETTERE, colophon
from .specifiche import (chiave_carta, geometria_interno, limiti_pagine, margine_interno_minimo,
                         verifica_formato)
from .util import (FONT_DIR, TEMPLATE_DIR, ErroreKDP, Rapporto, immagine_esterna, immagini_markdown, leggi_testo, pandoc, salva_json,
                   scrivi_testo)


def _compila(cartella: Path) -> bytes:
    import typst  # dipendenza: pip install typst
    try:
        return typst.compile(str(cartella / "interno.typ"), root=str(cartella), font_paths=[str(FONT_DIR)])
    except Exception as exc:  # errori di Typst: messaggio leggibile
        raise ErroreKDP(f"Typst non è riuscito a comporre l'interno:\n{exc}") from exc


def _prepara(progetto: Progetto, formato: str, cartella: Path) -> None:
    shutil.copy2(TEMPLATE_DIR / "interno.typ", cartella / "interno.typ")
    md = leggi_testo(progetto.manoscritto)
    mancanti = []
    esterne = [p for _, p in immagini_markdown(md) if immagine_esterna(p)]
    if esterne:
        raise ErroreKDP("Immagini con percorso fuori da sorgente/ (assoluto, URL o «..»): " + ", ".join(sorted(set(esterne)))
                        + ". Copiarle in sorgente/ e citarle con un percorso relativo.")
    for img in sorted({p for _, p in immagini_markdown(md)}):
        src = progetto.sorgente / img
        if not src.exists():
            mancanti.append(img)
            continue
        dst = cartella / img
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:   # immagini con trasparenza: appiattite su bianco (KDP non accetta trasparenze)
            from PIL import Image
            with Image.open(src) as im:
                if im.mode in ("RGBA", "LA", "P") and ("A" in im.getbands() or "transparency" in im.info):
                    fondo = Image.new("RGB", im.size, "white")
                    fondo.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[-1])
                    fondo.save(dst)
                    continue
        except Exception:
            pass
        shutil.copy2(src, dst)
    if mancanti:
        raise ErroreKDP("Immagini citate nel manoscritto ma assenti in sorgente/: " + ", ".join(mancanti))
    corpo = pandoc(str(progetto.manoscritto), "-f", "markdown+smart", "-t", "typst", "--wrap=preserve",
                   cwd=progetto.sorgente)
    # Le citazioni marcate restano virgolette dritte: Typst le rende secondo lo stile (smartquote).
    scrivi_testo(cartella / "corpo.typ", corpo)


def _meta(progetto: Progetto, formato: str, geometria: dict) -> dict:
    L, s = progetto.libro, progetto.stile
    ep = L.get("epigrafe") or {}
    serie = L.get("serie") or {}
    testo_serie = ""
    if serie.get("nome"):
        testo_serie = progetto.t(serie["nome"]) + (f" · {serie['numero']}" if serie.get("numero") else "")
    return {
        "titolo": progetto.titolo, "sottotitolo": progetto.sottotitolo, "serie": testo_serie,
        "marchio": progetto.t(L.get("marchio_editoriale") or ""), "autore": progetto.autore,
        "autore_documento": [progetto.autore], "parole_chiave": [str(k) for k in progetto.kdp.get("parole_chiave") or []],
        "lingua": progetto.lingua, "regione": (L.get("regione") or "IT").upper(),
        "testatina_pari": progetto.autore,
        "dedica": progetto.t((L.get("dedica") or "").strip()),
        "epigrafe": {"testo": progetto.t((ep.get("testo") or "").strip()), "fonte": progetto.t((ep.get("fonte") or "").strip())},
        "colophon": colophon(progetto, formato),
        "geometria": geometria,
        "stile": {
            "font_testo": s.get("font_testo", "EB Garamond"), "corpo_pt": float(s.get("corpo_pt", 11)),
            "interlinea_em": float(s.get("interlinea_em", 0.62)), "rientro_em": float(s.get("rientro_em", 1.2)),
            "rientro_primo_paragrafo": bool(s.get("rientro_primo_paragrafo", True)),
            "virgolette": progetto.virgolette, "testatine": bool(s.get("testatine", True)),
            "testatina_dispari": s.get("testatina_dispari", "titolo"),
            "numerazione_capitoli": s.get("numerazione_capitoli", "arabi"),
            "capitoli_a_destra": bool(s.get("capitoli_a_destra", True)), "indice": s.get("indice", "fine"),
        },
        "testi": {"etichetta_capitolo": s.get("etichetta_capitolo", "Capitolo"), "titolo_indice": "Indice",
                  "numeri_in_lettere": NUMERI_IN_LETTERE},
    }


def _post_matter_md(progetto: Progetto) -> str:
    """Ringraziamenti, nota sull'autore e altri titoli in coda all'interno (titoli non numerati)."""
    L = progetto.libro
    parti = []
    if (L.get("ringraziamenti") or "").strip():
        parti += ["", "# Ringraziamenti {.unnumbered}", "", L["ringraziamenti"].strip()]
    if (L.get("biografia_autore") or "").strip():
        parti += ["", "# Nota sull’autore {.unnumbered}", "", L["biografia_autore"].strip()]
    altri = [x for x in L.get("altri_titoli") or [] if str(x).strip()]
    if altri:
        parti += ["", "# Dello stesso autore {.unnumbered}", ""] + [f"*{t}*\\" for t in altri[:-1]] + [f"*{altri[-1]}*"]
    return "\n".join(parti) + "\n" if parti else ""


def genera_interno(progetto: Progetto, par: ParametriKDP, formato: str) -> tuple[Rapporto, Path, int]:
    if formato not in ("flessibile", "rigida"):
        raise ErroreKDP("Formato dell'interno: flessibile | rigida")
    r = Rapporto(f"Interno — copertina {formato}")
    cfg = progetto.kdp[formato]
    chiave = chiave_carta(cfg.get("inchiostro", "bn"), cfg.get("carta", "crema"))
    for p in verifica_formato(par, formato, cfg["formato"], chiave):
        r.errore("INT-FMT", p)
    if r.peggiore == "ERRORE":
        return r, Path(), 0
    cartella = progetto.cartella_lavoro(f"interno-{formato}")
    _prepara(progetto, formato, cartella)
    coda = _post_matter_md(progetto)
    if coda:
        corpo_coda = pandoc("-f", "markdown+smart", "-t", "typst", "--wrap=preserve",
                            str(scrivi_testo(cartella / "coda.md", coda)))
        scrivi_testo(cartella / "corpo.typ", leggi_testo(cartella / "corpo.typ") + "\n" + corpo_coda)
    bleed = bool(cfg.get("bleed", False))
    pagine, pdf = 200, b""
    for giro in range(4):
        geo = geometria_interno(par, cfg["formato"], pagine, bleed)
        salva_json(cartella / "meta.json", _meta(progetto, formato, geo.per_typst()))
        pdf = _compila(cartella)
        import pymupdf
        nuove = pymupdf.open(stream=pdf, filetype="pdf").page_count
        if margine_interno_minimo(par, nuove) == geo.margine_interno_minimo:
            pagine = nuove
            break
        pagine = nuove
    else:
        r.avviso("INT-ITER", "La fascia di pagine non si è stabilizzata in 4 compilazioni; margine prudenziale applicato")
    out = progetto.cartella_uscita(formato) / f"{progetto.slug}-interno-{formato}.pdf"
    out.write_bytes(pdf)
    minimo, massimo = limiti_pagine(par, formato, cfg["formato"], chiave)
    if pagine < minimo:
        r.errore("INT-PAG-MIN", f"{pagine} pagine: sotto il minimo KDP di {minimo} per questo formato",
                 "Valutare un formato più piccolo, un corpo maggiore o la sola edizione ebook.")
    elif pagine > massimo:
        r.errore("INT-PAG-MAX", f"{pagine} pagine: oltre il massimo KDP di {massimo} per questo formato e carta")
    else:
        r.ok("INT-PAG", f"{pagine} pagine (ammesse {minimo}–{massimo})")
    r.info("INT-GEO", f"Margini: cucitura {geo.margine_interno}\" (min. {geo.margine_interno_minimo}\"), "
                      f"esterno {geo.margine_esterno}\", alto {geo.margine_alto}\", basso {geo.margine_basso}\"",
           f"pagina {geo.pagina_larghezza}×{geo.pagina_altezza}\" {'con' if bleed else 'senza'} abbondanza")
    return r, out, pagine
