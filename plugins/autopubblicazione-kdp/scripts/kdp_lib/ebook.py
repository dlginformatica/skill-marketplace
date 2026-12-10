"""Ebook Kindle: EPUB3 da manoscritto.md con Pandoc, metadati di accessibilità e validazione EPUBCheck."""
from __future__ import annotations

import re
import shutil
import subprocess
import uuid
import zipfile
from pathlib import Path

from .config import Progetto
from .servizio import NUMERI_IN_LETTERE, altri_titoli, colophon
from .util import TEMPLATE_DIR, ErroreKDP, Rapporto, immagine_esterna, immagini_markdown, leggi_testo, pandoc, salva_yaml, scrivi_testo


def _md_servizio(progetto: Progetto) -> tuple[str, str]:
    L = progetto.libro
    pre = ["# Colophon {.unnumbered .unlisted .nascosto .colophon epub:type=copyright-page}", ""]
    for riga in colophon(progetto, "ebook"):
        pre += [riga, ""]
    if (L.get("dedica") or "").strip():
        pre += ["# Dedica {.unnumbered .unlisted .nascosto .dedica epub:type=dedication}", "",
                progetto.t(L["dedica"].strip()), ""]
    ep = L.get("epigrafe") or {}
    if (ep.get("testo") or "").strip():
        pre += ["# Epigrafe {.unnumbered .unlisted .nascosto .epigrafe epub:type=epigraph}", "",
                progetto.t(ep["testo"].strip()), ""]
        if (ep.get("fonte") or "").strip():
            pre += ["::: {.fonte}", f"— {progetto.t(ep['fonte'].strip())}", ":::", ""]
    post = []
    if (L.get("ringraziamenti") or "").strip():
        post += ["# Ringraziamenti {.unnumbered epub:type=acknowledgments}", "", progetto.t(L["ringraziamenti"].strip()), ""]
    if (L.get("biografia_autore") or "").strip():
        post += ["# Nota sull’autore {.unnumbered .biografia epub:type=appendix}", "", progetto.t(L["biografia_autore"].strip()), ""]
    titoli = altri_titoli(progetto)
    if titoli:
        post += ["# Dello stesso autore {.unnumbered epub:type=appendix}", ""] + [f"- *{t}*" for t in titoli] + [""]
    return "\n".join(pre) + "\n", ("\n".join(post) + "\n") if post else ""


def _identificativo(progetto: Progetto) -> str:
    f = progetto.cartella_lavoro("ebook") / "identificativo.txt"
    if f.exists():
        return leggi_testo(f).strip()
    ident = f"urn:uuid:{uuid.uuid4()}"
    scrivi_testo(f, ident + "\n")
    return ident


def _accessibilita(epub: Path, ha_immagini: bool, alt_completi: bool, lingua: str) -> None:
    """Aggiunge i metadati schema.org di accessibilità (EPUB Accessibility 1.1) al pacchetto OPF.
    Non dichiara conformità WCAG: quella richiede una verifica che la skill non esegue."""
    with zipfile.ZipFile(epub) as z:
        voci = {n: z.read(n) for n in z.namelist()}
        info = {n: z.getinfo(n) for n in z.namelist()}
    opf_nome = next(n for n in voci if n.endswith(".opf"))
    opf = voci[opf_nome].decode("utf-8")
    modi = ["textual"] + (["visual"] if ha_immagini else [])
    meta = [f'<meta property="schema:accessMode">{m}</meta>' for m in modi]
    meta.append('<meta property="schema:accessModeSufficient">textual</meta>' if (not ha_immagini or alt_completi)
                else '<meta property="schema:accessModeSufficient">textual,visual</meta>')
    caratteristiche = ["structuralNavigation", "tableOfContents", "readingOrder"]
    if ha_immagini and alt_completi:
        caratteristiche.append("alternativeText")
    meta += [f'<meta property="schema:accessibilityFeature">{c}</meta>' for c in caratteristiche]
    meta.append('<meta property="schema:accessibilityHazard">none</meta>')
    sintesi = ("Testo riflessibile con struttura di titoli, indice navigabile e ordine di lettura logico."
               if lingua.startswith("it") else
               "Reflowable text with heading structure, navigable table of contents and logical reading order.")
    if ha_immagini and not alt_completi:
        sintesi += " Alcune immagini non hanno testo alternativo."
    meta.append(f'<meta property="schema:accessibilitySummary">{sintesi}</meta>')
    if "schema:accessMode" not in opf:
        opf = opf.replace("</metadata>", "  " + "\n  ".join(meta) + "\n</metadata>", 1)
    voci[opf_nome] = opf.encode("utf-8")
    tmp = epub.with_suffix(".tmp.epub")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), voci.pop("mimetype"), compress_type=zipfile.ZIP_STORED)
        for nome, dati in voci.items():
            z.writestr(nome, dati, compress_type=zipfile.ZIP_DEFLATED)
    tmp.replace(epub)


def epubcheck(epub: Path, r: Rapporto) -> None:
    java = shutil.which("java")
    try:
        import epubcheck as _ec  # type: ignore
        jar = Path(_ec.__file__).parent / "epubcheck.jar"
    except Exception:
        jar = None
    if not java or not jar or not jar.exists():
        r.avviso("EPUB-CHECK", "EPUBCheck non eseguito",
                 "Servono Java e `pip install epubcheck`; in alternativa validare con Kindle Previewer.")
        return
    out = subprocess.run([java, "-jar", str(jar), str(epub)], capture_output=True, text=True, encoding="utf-8")
    testo = (out.stdout + out.stderr)
    righe = [x for x in testo.splitlines() if re.match(r"^(FATAL|ERROR|WARNING)\(", x)]
    m = re.search(r"Messages:\s*(\d+) fatal[s]?\s*/\s*(\d+) errors?\s*/\s*(\d+) warnings?", testo)
    if out.returncode == 0 and not any(x.startswith(("FATAL", "ERROR")) for x in righe):
        r.ok("EPUB-CHECK", "EPUBCheck: nessun errore", m.group(0) if m else "")
    else:
        r.errore("EPUB-CHECK", "EPUBCheck ha rilevato errori", " | ".join(righe[:6]))
    for w in [x for x in righe if x.startswith("WARNING")][:5]:
        r.avviso("EPUB-WARN", "Avviso EPUBCheck", w)


def genera_ebook(progetto: Progetto, copertina_jpg: Path | None = None) -> tuple[Rapporto, Path]:
    r = Rapporto("Ebook Kindle (EPUB3)")
    lav = progetto.cartella_lavoro("ebook")
    out_dir = progetto.cartella_uscita("ebook")
    pre, post = _md_servizio(progetto)
    f_pre = scrivi_testo(lav / "00-servizio.md", pre)
    f_post = scrivi_testo(lav / "99-servizio.md", post) if post else None
    L, s = progetto.libro, progetto.stile
    meta = {
        "title": progetto.titolo,
        "subtitle": progetto.sottotitolo or None,
        "author": [progetto.autore],
        "lang": f"{progetto.lingua}-{(L.get('regione') or 'IT').upper()}",
        "identifier": [{"scheme": "UUID", "text": _identificativo(progetto)}],
        "publisher": progetto.t(L.get("marchio_editoriale") or "") or progetto.autore,
        "rights": f"© {progetto.anno} {progetto.titolare_diritti}",
        "date": str(progetto.kdp.get("data_uscita") or progetto.anno),
        "description": re.sub(r"<[^>]+>", " ", L.get("descrizione") or "").strip() or None,
        "subject": [k for k in progetto.kdp.get("parole_chiave") or []] or None,
        "toc-title": "Indice",
        "virgolette": progetto.virgolette,
        "numerazione_capitoli": s.get("numerazione_capitoli", "arabi"),
        "etichetta_capitolo": s.get("etichetta_capitolo", "Capitolo"),
        "numeri_in_lettere": NUMERI_IN_LETTERE,
    }
    serie = L.get("serie") or {}
    if serie.get("nome"):
        meta["belongs-to-collection"] = progetto.t(serie["nome"])
        if serie.get("numero"):
            meta["group-position"] = int(serie["numero"])
    meta = {k: v for k, v in meta.items() if v not in (None, "", [])}
    f_meta = salva_yaml(lav / "metadati.yaml", meta)
    css = lav / "epub.css"
    shutil.copy2(TEMPLATE_DIR / "epub.css", css)
    epub = out_dir / f"{progetto.slug}.epub"
    argomenti = [str(f_pre), str(progetto.manoscritto)] + ([str(f_post)] if f_post else []) + [
        "-f", "markdown-smart" if progetto.virgolette == "originali" else "markdown+smart", "-t", "epub3", "-o", str(epub),
        "--metadata-file", str(f_meta), "--css", str(css),
        "--toc", "--toc-depth=1", "--split-level=1",
        "--lua-filter", str(TEMPLATE_DIR / "lua" / "capitoli.lua"),
        "--lua-filter", str(TEMPLATE_DIR / "lua" / "virgolette.lua"),
        f"--resource-path={progetto.sorgente}",
    ]
    if copertina_jpg and Path(copertina_jpg).exists():
        argomenti.append(f"--epub-cover-image={copertina_jpg}")
        r.ok("EPUB-COP", "Copertina incorporata nei metadati dell'EPUB", Path(copertina_jpg).name)
    else:
        r.avviso("EPUB-COP", "EPUB generato senza copertina incorporata",
                 "Generare prima le copertine (`copertine`); su KDP la copertina si carica comunque a parte.")
    esterne = [p for _, p in immagini_markdown(leggi_testo(progetto.manoscritto)) if immagine_esterna(p)]
    if esterne:
        raise ErroreKDP("Immagini con percorso fuori da sorgente/ (assoluto, URL o «..»): " + ", ".join(sorted(set(esterne)))
                        + ". L'EPUB le incorporerebbe: copiarle in sorgente/ e citarle con un percorso relativo.")
    pandoc(*argomenti, cwd=progetto.sorgente)
    md = leggi_testo(progetto.manoscritto)
    immagini = [alt for alt, _ in immagini_markdown(md)]
    alt_completi = all(a.strip() for a in immagini)
    if immagini and not alt_completi:
        r.avviso("EPUB-ALT", f"{sum(1 for a in immagini if not a.strip())} immagini senza testo alternativo",
                 "Aggiungere la descrizione fra parentesi quadre: ![descrizione](file.png)")
    _accessibilita(epub, bool(immagini), alt_completi, progetto.lingua)
    r.ok("EPUB-ACC", "Metadati di accessibilità schema.org aggiunti (nessuna dichiarazione di conformità WCAG)")
    dim = epub.stat().st_size / 1_048_576
    r.info("EPUB-DIM", f"Dimensione EPUB: {dim:.2f} MB", "Incide sul costo di consegna con il piano royalty 70%.")
    epubcheck(epub, r)
    return r, epub
