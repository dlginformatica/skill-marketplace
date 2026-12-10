"""Materiali promozionali derivati dalla copertina: immagini A+ Content, social, mockup piatto.

Dimensioni A+ dai minimi e consigliati KDP (dati/kdp-parametri.yaml, blocco `aplus`); JPEG RGB entro 2 MB.
I testi (slogan, estratto) vengono da libro.yaml → promozione; la skill non inventa citazioni di recensioni.
"""
from __future__ import annotations

from pathlib import Path

from .config import ParametriKDP, Progetto
from .copertine import scegli_palette
from .util import FONT_DIR, Rapporto, scrivi_testo

FONT_SERIF = FONT_DIR / "eb-garamond" / "EBGaramond-Regular.otf"
FONT_SERIF_IT = FONT_DIR / "eb-garamond" / "EBGaramond-Italic.otf"
FONT_TITOLO = FONT_DIR / "cormorant" / "Cormorant-SemiBold.ttf"


def _font(percorso: Path, corpo: int):
    from PIL import ImageFont
    return ImageFont.truetype(str(percorso), corpo)


def _a_capo(draw, testo: str, font, larghezza: int) -> list[str]:
    righe, corrente = [], ""
    for parola in testo.split():
        prova = (corrente + " " + parola).strip()
        if draw.textlength(prova, font=font) <= larghezza:
            corrente = prova
        else:
            if corrente:
                righe.append(corrente)
            corrente = parola
    if corrente:
        righe.append(corrente)
    return righe


def _blocco_testo(draw, xy, testo, font, larghezza, colore, interlinea=1.25, max_righe=8):
    x, y = xy
    righe = _a_capo(draw, testo, font, larghezza)[:max_righe]
    passo = int(font.size * interlinea)
    for riga in righe:
        draw.text((x, y), riga, font=font, fill=colore)
        y += passo
    return y


def _copertina_con_ombra(cop, altezza: int):
    from PIL import Image, ImageFilter
    im = cop.copy()
    im.thumbnail((int(altezza / 1.6) + 10, altezza))
    ombra = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0))
    base = Image.new("RGBA", im.size, (0, 0, 0, 150))
    ombra.paste(base, (36, 36))
    ombra = ombra.filter(ImageFilter.GaussianBlur(14))
    ombra.paste(im, (20, 20))
    return ombra


def _salva(im, percorso: Path, r: Rapporto, limite_mb: float = 2.0) -> None:
    q = 92
    while True:
        im.convert("RGB").save(percorso, "JPEG", quality=q, optimize=True)
        if percorso.stat().st_size <= limite_mb * 1_048_576 or q <= 60:
            break
        q -= 6
    r.ok("PROMO", f"{percorso.name} {im.width}×{im.height} px, {percorso.stat().st_size/1024:.0f} KB")


def genera_promo(progetto: Progetto, par: ParametriKDP, copertina_jpg: Path) -> Rapporto:
    from PIL import Image, ImageDraw
    r = Rapporto("Materiali promozionali")
    if not copertina_jpg or not Path(copertina_jpg).exists():
        r.errore("PROMO-COP", "Copertina ebook assente: generare prima le copertine")
        return r
    out = progetto.cartella_uscita("promozione")
    pal = scegli_palette(progetto)
    sfondo, testo, accento = pal["sfondo"], pal["testo"] if progetto.cfg["copertina"].get("via") != "immagine" else "#FFFFFF", pal["accento"]
    if progetto.cfg["copertina"].get("via") == "immagine":
        sfondo = "#1A1A1A"
    cop = Image.open(copertina_jpg).convert("RGBA")
    slogan = progetto.t((progetto.cfg["promozione"].get("slogan") or "").strip())
    estratto = progetto.t((progetto.cfg["promozione"].get("estratto") or "").strip())
    riga_libro = f"{progetto.titolo} — {progetto.autore}"

    # A+ «immagine con testo sovrapposto»: consigliato 1940×600
    w, h = par["aplus"]["immagini"]["testo_sovrapposto"]["consigliato"]
    im = Image.new("RGBA", (w, h), sfondo)
    d = ImageDraw.Draw(im)
    c = _copertina_con_ombra(cop, h - 80)
    im.alpha_composite(c, (120, (h - c.height) // 2))
    x = 120 + c.width + 80
    y = 120
    if slogan or estratto:
        y = _blocco_testo(d, (x, y), slogan or f"«{estratto}»", _font(FONT_TITOLO, 64), w - x - 120, testo, max_righe=4)
    d.line([(x, y + 30), (x + 140, y + 30)], fill=accento, width=4)
    _blocco_testo(d, (x, y + 60), riga_libro, _font(FONT_SERIF_IT, 40), w - x - 120, testo, max_righe=2)
    _salva(im, out / f"aplus-testo-sovrapposto-{w}x{h}.jpg", r, float(par["aplus"]["peso_massimo_mb"]))

    # A+ «tre immagini»/«immagine a sinistra»: 600×600 con la sola copertina
    w, h = par["aplus"]["immagini"]["tre_immagini"]["consigliato"]
    im = Image.new("RGBA", (w, h), sfondo)
    c = _copertina_con_ombra(cop, h - 60)
    im.alpha_composite(c, ((w - c.width) // 2, (h - c.height) // 2))
    _salva(im, out / f"aplus-copertina-{w}x{h}.jpg", r, float(par["aplus"]["peso_massimo_mb"]))

    # social: quadrato 1080×1080 e verticale 1080×1920
    for (w, h), nome in (((1080, 1080), "social-quadrato"), ((1080, 1920), "social-verticale")):
        im = Image.new("RGBA", (w, h), sfondo)
        d = ImageDraw.Draw(im)
        alt_cop = int(h * (0.62 if h > w else 0.7))
        c = _copertina_con_ombra(cop, alt_cop)
        im.alpha_composite(c, ((w - c.width) // 2, int(h * 0.06)))
        y = int(h * 0.06) + c.height + 20
        if slogan:
            y = _blocco_testo(d, (90, y), slogan, _font(FONT_TITOLO, 52 if h > w else 44), w - 180, testo, max_righe=3)
        _blocco_testo(d, (90, y + 10), riga_libro, _font(FONT_SERIF_IT, 34), w - 180, testo, max_righe=2)
        _salva(im, out / f"{nome}-{w}x{h}.jpg", r, 2.0)

    testi = ["# Testi promozionali", "", f"Libro: {progetto.titolo} — {progetto.autore}", "",
             "## Slogan", "", slogan or "[DA COMPLETARE: promozione.slogan in libro.yaml]", "",
             "## Estratto", "", f"«{estratto}»" if estratto else "[DA COMPLETARE: promozione.estratto]", "",
             "## Biografia dell'autore (Author Central e materiali stampa)", "",
             progetto.t(progetto.libro.get("biografia_autore") or "") or "[DA COMPLETARE]", "",
             "Nota: su amazon.it la pagina autore è costruita da Amazon a partire dai dati di amazon.com e non è "
             "modificabile direttamente; si gestisce da Author Central sui marketplace abilitati.", ""]
    scrivi_testo(out / "testi-promozionali.md", "\n".join(testi))
    return r
