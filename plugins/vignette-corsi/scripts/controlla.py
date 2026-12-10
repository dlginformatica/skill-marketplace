# controlla.py - controlli di una vignetta SVG prima dell'uso in un corso.
# Uso: python3 controlla.py <vignetta.svg> [--max-kb 60]
# Esce con codice 1 se trova errori. Solo libreria standard di Python 3.8 o successivo.
import os
import re
import sys
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/2000/svg}"


def main():
    a = sys.argv[1:]
    p = a[0]
    max_kb = float(a[a.index("--max-kb") + 1]) if "--max-kb" in a else 60.0
    err, avv = [], []
    dati = open(p, "rb").read()
    if dati.startswith(b"\xef\xbb\xbf"):
        avv.append("BOM all'inizio del file")
    testo = dati.decode("utf-8")
    kb = len(dati) / 1024
    if kb > max_kb:
        err.append(f"peso {kb:.1f} KB oltre il limite di {max_kb:.0f} KB")
    try:
        radice = ET.fromstring(testo)
    except ET.ParseError as e:
        print("ERRORE SVG non valido:", e); sys.exit(1)
    if radice.tag != NS + "svg":
        err.append("l'elemento radice non è <svg>")
    if not radice.get("viewBox"):
        err.append("manca viewBox: la vignetta non si ridimensiona")
    if radice.get("role") != "img":
        err.append('manca role="img"')
    tit, desc = radice.find(NS + "title"), radice.find(NS + "desc")
    if tit is None or not (tit.text or "").strip():
        err.append("manca <title>")
    if desc is None or len((desc.text or "").strip()) < 40:
        err.append("manca <desc> o è più corta di 40 caratteri: serve come testo alternativo")
    for tag in ("image", "script", "foreignObject", "iframe"):
        if list(radice.iter(NS + tag)):
            err.append(f"contiene <{tag}>: non ammesso (immagini raster, codice o contenuti esterni)")
    for el in radice.iter():
        for k, v in el.attrib.items():
            if k.endswith("href") and not v.startswith("#"):
                err.append(f"riferimento esterno {v[:60]}")
            if k.startswith("on"):
                err.append(f"attributo di evento {k}")
    if re.search(r"@import|url\(\s*['\"]?(https?:|//)", testo):
        err.append("CSS con risorse esterne (@import o url remoto)")
    corpo_min = 14
    for t in radice.iter(NS + "text"):
        fs = t.get("font-size")
        if fs is None:
            avv.append("testo senza font-size esplicito: verificare a vista la leggibilità")
            continue
        if float(re.sub(r"[^\d.]", "", fs)) < corpo_min:
            err.append(f"testo di corpo {fs} sotto {corpo_min}: «{(t.text or '')[:30]}»")
    if "animation" in testo and "prefers-reduced-motion" not in testo:
        err.append("animazione senza rispetto di prefers-reduced-motion")
    parole = sum(len((t.text or "").split()) for t in radice.iter(NS + "text"))
    if parole > 70:
        avv.append(f"{parole} parole nella vignetta: per una vignetta di contorno ne bastano di solito meno di 50")
    for x in err:
        print("ERRORE", x)
    for x in avv:
        print("AVVISO", x)
    print(f"{os.path.basename(p)}: {kb:.1f} KB, {parole} parole, {'non superato' if err else 'superato'}")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
