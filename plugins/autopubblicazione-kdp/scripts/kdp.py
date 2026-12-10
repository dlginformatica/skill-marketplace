#!/usr/bin/env python3
"""kdp.py — pipeline di autopubblicazione su Amazon KDP (Kindle Direct Publishing).

Uso tipico:
  python kdp.py init   PROGETTO --manoscritto libro.docx      crea il progetto e importa il testo
  python kdp.py tutto  PROGETTO [--ocr]                         esegue l'intera pipeline
  python kdp.py stato  PROGETTO                                 campi mancanti e file prodotti

Comandi singoli: ingerisci, testo, interno, copertine, ebook, prezzi, metadati, promo, verifica, ocr,
pacchetto, geometria, dipendenze. Codice di uscita: 0 nessun errore, 1 errori di verifica, 2 errore bloccante.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from kdp_lib.config import ParametriKDP, Progetto, nuovo_progetto  # noqa: E402
from kdp_lib.util import ErroreKDP, Rapporto, leggi_testo, salva_json, versione_pandoc  # noqa: E402

FORMATI_CARTA = ("flessibile", "rigida")


# ------------------------------------------------------------------ stato del progetto
def _stato(p: Progetto) -> dict:
    f = p.lavoro / "stato.json"
    return json.loads(leggi_testo(f)) if f.exists() else {"pagine": {}, "file": {}}


def _salva_stato(p: Progetto, s: dict) -> None:
    salva_json(p.lavoro / "stato.json", s)


def _rel(p: Progetto, x: Path) -> str:
    try:
        return Path(x).relative_to(p.dir).as_posix()
    except ValueError:
        return str(x)


def _formati(p: Progetto, scelta: str) -> list[str]:
    tutti = [f for f in FORMATI_CARTA if p.formato_attivo(f)]
    return tutti if scelta == "tutti" else [scelta]


# ------------------------------------------------------------------ comandi
def cmd_init(a) -> list[Rapporto]:
    from kdp_lib.ingest import ingerisci
    p = nuovo_progetto(Path(a.progetto))
    if a.titolo:
        p.cfg["libro"]["titolo"] = a.titolo
    parti = (a.autore or "").strip().split()
    if parti:
        p.cfg["libro"]["autore"].update(nome=" ".join(parti[:-1]) or parti[0], cognome=parti[-1] if len(parti) > 1 else "")
    p.salva()
    rapporti = []
    if a.manoscritto:
        rapporti.append(ingerisci(Progetto(p.dir), Path(a.manoscritto)))
    r = Rapporto("Inizializzazione")
    r.ok("INIT", f"Progetto creato in {p.dir}", "Completare libro.yaml con l'autore (vedi SKILL.md, fase 2).")
    return [r] + rapporti


def cmd_ingerisci(a):
    from kdp_lib.ingest import ingerisci
    return [ingerisci(Progetto(a.progetto), Path(a.file))]


def cmd_testo(a):
    from kdp_lib.lint import controlla
    return [controlla(Progetto(a.progetto), correggi=a.correggi)]


def cmd_interno(a):
    from kdp_lib.interno import genera_interno
    p, par = Progetto(a.progetto), ParametriKDP()
    s, out = _stato(p), []
    for f in _formati(p, a.formato):
        r, pdf, n = genera_interno(p, par, f)
        if n:
            s["pagine"][f] = n
            s["file"][f"interno_{f}"] = _rel(p, pdf)
        out.append(r)
    _salva_stato(p, s)
    return out


def cmd_copertine(a):
    from kdp_lib.copertine import copertina_cartacea, copertina_ebook
    p, par = Progetto(a.progetto), ParametriKDP()
    s, out = _stato(p), []
    if a.formato in ("tutti", "ebook"):
        r, jpg = copertina_ebook(p, par)          # serve anche ai materiali promozionali
        s["file"]["copertina_ebook" if p.formato_attivo("ebook") else "fronte_promozione"] = _rel(p, jpg)
        out.append(r)
    for f in ([x for x in FORMATI_CARTA if p.formato_attivo(x)] if a.formato == "tutti" else
              ([a.formato] if a.formato in FORMATI_CARTA else [])):
        n = a.pagine or s["pagine"].get(f)
        if not n:
            raise ErroreKDP(f"Numero di pagine della {f} sconosciuto: eseguire prima `interno` o indicare --pagine")
        r, pdf = copertina_cartacea(p, par, f, int(n))
        if pdf:
            s["file"][f"copertina_{f}"] = _rel(p, pdf)
        out.append(r)
    _salva_stato(p, s)
    return out


def cmd_ebook(a):
    from kdp_lib.ebook import genera_ebook
    p = Progetto(a.progetto)
    s = _stato(p)
    if not p.formato_attivo("ebook"):
        r = Rapporto("Ebook Kindle (EPUB3)")
        r.info("EPUB-OFF", "Formato ebook non attivo in libro.yaml: EPUB non generato")
        return [r]
    cop = p.dir / s["file"]["copertina_ebook"] if s["file"].get("copertina_ebook") else None
    r, epub = genera_ebook(p, cop)
    s["file"]["epub"] = _rel(p, epub)
    s["mb_ebook"] = round(epub.stat().st_size / 1_048_576, 3)
    _salva_stato(p, s)
    return [r]


def cmd_prezzi(a):
    from kdp_lib.prezzi import calcola
    p, par = Progetto(a.progetto), ParametriKDP()
    s = _stato(p)
    r, dati = calcola(p, par, s.get("pagine", {}), s.get("mb_ebook"))
    s["prezzi"] = dati
    _salva_stato(p, s)
    from kdp_lib.util import scrivi_testo
    scrivi_testo(p.cartella_uscita("metadati") / "prezzi-e-royalty.md", "# Prezzi e royalty\n\n" + dati["markdown"] + "\n")
    return [r]


def cmd_metadati(a):
    from kdp_lib.metadati import genera
    p, par = Progetto(a.progetto), ParametriKDP()
    s = _stato(p)
    return [genera(p, par, s.get("file", {}), s.get("prezzi"))]


def cmd_promo(a):
    from kdp_lib.promo import genera_promo
    p, par = Progetto(a.progetto), ParametriKDP()
    s = _stato(p)
    fronte = s["file"].get("copertina_ebook") or s["file"].get("fronte_promozione")
    return [genera_promo(p, par, p.dir / fronte if fronte else None)]


def cmd_verifica(a):
    from kdp_lib.lint import controlla
    from kdp_lib.metadati import valida
    from kdp_lib.prezzi import calcola
    from kdp_lib.verifica import (salva_esiti, verifica_completezza, verifica_copertina, verifica_ebook,
                                  verifica_interno, verifica_testo_dorso)
    p, par = Progetto(a.progetto), ParametriKDP()
    s = _stato(p)
    f = s.get("file", {})
    rapporti = [verifica_completezza(p, par), controlla(p), valida(p, par)[0],
                calcola(p, par, s.get("pagine", {}), s.get("mb_ebook"))[0]]
    for t in ("ebook",) + FORMATI_CARTA:
        rt = verifica_testo_dorso(p, t)
        if rt and (t == "ebook" or p.formato_attivo(t)):
            rapporti.append(rt)
    for t in FORMATI_CARTA:
        if not p.formato_attivo(t):
            continue
        rapporti.append(verifica_interno(p, par, t, p.dir / f[f"interno_{t}"] if f.get(f"interno_{t}") else None))
        rapporti.append(verifica_copertina(p, par, t, p.dir / f[f"copertina_{t}"] if f.get(f"copertina_{t}") else None,
                                           int(s.get("pagine", {}).get(t, 0))))
    if p.formato_attivo("ebook"):
        rapporti.append(verifica_ebook(p, par, p.dir / f["epub"] if f.get("epub") else None,
                                       p.dir / f["copertina_ebook"] if f.get("copertina_ebook") else None))
    if getattr(a, "ocr", False):
        rapporti += cmd_ocr(a)
    out = salva_esiti(p, rapporti)
    r = Rapporto("Rapporto complessivo")
    r.info("VERIFICA", "Rapporto salvato", _rel(p, out))
    return rapporti + [r]


def _intervallo(testo: str | None) -> list[int] | None:
    if not testo:
        return None
    pagine = []
    for parte in testo.split(","):
        if "-" in parte:
            a, b = parte.split("-")
            pagine += list(range(int(a), int(b) + 1))
        else:
            pagine.append(int(parte))
    return pagine


def cmd_ocr(a):
    from kdp_lib.ocr import verifica_ocr
    p = Progetto(a.progetto)
    s = _stato(p)
    out = []
    formato = getattr(a, "formato", "tutti") or "tutti"
    for t in _formati(p, formato if formato in ("tutti",) + FORMATI_CARTA else "tutti"):
        if s["file"].get(f"interno_{t}"):
            out.append(verifica_ocr(p, p.dir / s["file"][f"interno_{t}"], _intervallo(getattr(a, "pagine_ocr", None))))
    return out


def cmd_pacchetto(a):
    from kdp_lib.pacchetto import crea_pacchetto
    r, _ = crea_pacchetto(Progetto(a.progetto))
    return [r]


def cmd_tutto(a):
    rapporti = []
    a.formato = "tutti"
    a.pagine = None
    a.correggi = False
    for passo in (cmd_testo, cmd_interno, cmd_copertine, cmd_ebook, cmd_prezzi, cmd_metadati, cmd_promo,
                  cmd_verifica, cmd_pacchetto):
        rapporti += passo(a)
    return rapporti


def cmd_stato(a):
    p = Progetto(a.progetto)
    s = _stato(p)
    r = Rapporto(f"Stato del progetto «{p.titolo or p.dir.name}»")
    for m in p.mancanti():
        r.avviso("MANCA", f"Da completare: {m}")
    for k, v in s.get("file", {}).items():
        r.info("FILE", k, v)
    for k, v in s.get("pagine", {}).items():
        r.info("PAGINE", f"{k}: {v} pagine")
    return [r]


def cmd_geometria(a):
    from kdp_lib.specifiche import chiave_carta, geometria_copertina
    p, par = Progetto(a.progetto), ParametriKDP()
    cfg = p.kdp[a.formato]
    g = geometria_copertina(par, a.formato, cfg["formato"], int(a.pagine),
                            chiave_carta(cfg.get("inchiostro", "bn"), cfg.get("carta", "crema")), cfg.get("calcolatore"))
    r = Rapporto("Geometria della copertina")
    r.info("GEO", f"{g['larghezza']}×{g['altezza']}\" — dorso {g['dorso']}\" — testo sul dorso: "
                  f"{'sì' if g['testo_dorso_ammesso'] else 'no'}{' — PROVVISORIA' if g['provvisoria'] else ''}")
    return [r]


def cmd_dipendenze(a):
    import importlib
    import shutil as sh
    r = Rapporto("Dipendenze")
    for mod, uso in (("typst", "composizione di interni e copertine"), ("pymupdf", "verifiche PDF e anteprime"),
                     ("PIL", "immagini"), ("yaml", "configurazione"), ("pypandoc", "Pandoc incluso"),
                     ("epubcheck", "validazione EPUB (richiede Java)"), ("rapidfuzz", "metriche OCR veloci")):
        try:
            importlib.import_module(mod)
            r.ok("DEP", f"{mod}: presente", uso)
        except ImportError:
            (r.errore if mod in ("typst", "pymupdf", "PIL", "yaml") else r.avviso)("DEP", f"{mod}: assente", uso)
    r.info("DEP", f"Pandoc: {versione_pandoc()}")
    r.aggiungi("OK" if sh.which("java") else "AVVISO", "DEP", f"Java: {'presente' if sh.which('java') else 'assente'}", "necessario per EPUBCheck")
    r.aggiungi("OK" if sh.which("tesseract") else "AVVISO", "DEP", f"Tesseract: {'presente' if sh.which('tesseract') else 'assente'}", "necessario per la verifica OCR (lingua ita)")
    return [r]


# ------------------------------------------------------------------ interfaccia
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="kdp.py", description="Autopubblicazione su Amazon KDP")
    sub = ap.add_subparsers(dest="comando", required=True)

    def nuovo(nome, fn, aiuto, progetto=True):
        sp = sub.add_parser(nome, help=aiuto)
        if progetto:
            sp.add_argument("progetto", help="cartella del progetto")
        sp.set_defaults(fn=fn)
        return sp

    sp = nuovo("init", cmd_init, "crea un progetto e importa il manoscritto")
    sp.add_argument("--manoscritto"); sp.add_argument("--titolo"); sp.add_argument("--autore")
    sp = nuovo("ingerisci", cmd_ingerisci, "(re)importa il manoscritto"); sp.add_argument("file")
    sp = nuovo("testo", cmd_testo, "controllo tipografico e ortografico"); sp.add_argument("--correggi", action="store_true")
    sp = nuovo("interno", cmd_interno, "compone gli interni PDF"); sp.add_argument("--formato", default="tutti", choices=("tutti",) + FORMATI_CARTA)
    sp = nuovo("copertine", cmd_copertine, "genera le copertine")
    sp.add_argument("--formato", default="tutti", choices=("tutti", "ebook") + FORMATI_CARTA); sp.add_argument("--pagine", type=int)
    nuovo("ebook", cmd_ebook, "genera l'EPUB")
    nuovo("prezzi", cmd_prezzi, "costi di stampa e royalty")
    nuovo("metadati", cmd_metadati, "valida i metadati e genera la scheda KDP")
    nuovo("promo", cmd_promo, "immagini A+ e social")
    sp = nuovo("verifica", cmd_verifica, "quality gate tecnico"); sp.add_argument("--ocr", action="store_true"); sp.add_argument("--pagine-ocr", dest="pagine_ocr")
    sp = nuovo("ocr", cmd_ocr, "verifica OCR degli interni"); sp.add_argument("--formato", default="tutti", choices=("tutti",) + FORMATI_CARTA); sp.add_argument("--pagine-ocr", dest="pagine_ocr")
    nuovo("pacchetto", cmd_pacchetto, "MANIFEST e archivio finale")
    sp = nuovo("tutto", cmd_tutto, "pipeline completa"); sp.add_argument("--ocr", action="store_true"); sp.add_argument("--pagine-ocr", dest="pagine_ocr")
    nuovo("stato", cmd_stato, "campi mancanti e file prodotti")
    sp = nuovo("geometria", cmd_geometria, "dimensioni della copertina")
    sp.add_argument("--formato", default="flessibile", choices=FORMATI_CARTA); sp.add_argument("--pagine", type=int, required=True)
    nuovo("dipendenze", cmd_dipendenze, "controlla le dipendenze", progetto=False)

    a = ap.parse_args(argv)
    for flusso in (sys.stdout, sys.stderr):      # console Windows (cp1252): niente errori di codifica
        try:
            flusso.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    try:
        rapporti = a.fn(a)
    except ErroreKDP as exc:
        print(f"[ERRORE BLOCCANTE] {exc}", file=sys.stderr)
        return 2
    distinti = set()        # in «tutto» alcuni controlli girano in produzione e di nuovo in verifica
    for r in rapporti:
        print(f"\n== {r.titolo} ==")
        r.stampa()
        distinti |= {(e.codice, e.messaggio) for e in r.esiti if e.livello == "ERRORE"}
    print(f"\nErrori: {len(distinti)}")
    return 1 if distinti else 0


if __name__ == "__main__":
    sys.exit(main())
