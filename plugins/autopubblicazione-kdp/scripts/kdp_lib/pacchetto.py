"""Pacchetto finale: MANIFEST con hash SHA-256 di ogni file in uscita/ e archivio zip pronto per l'archiviazione."""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

from .config import Progetto
from .util import Rapporto, leggi_testo, oggi, scrivi_testo, sha256

DESCRIZIONI = {
    ".epub": "Ebook Kindle (EPUB3) da caricare nella pagina Contenuto dell'ebook",
    "-copertina-ebook.jpg": "Copertina ebook (JPEG RGB) da caricare con l'ebook",
    "-interno-flessibile.pdf": "Interno della copertina flessibile (PDF)",
    "-interno-rigida.pdf": "Interno della copertina rigida (PDF)",
    "-copertina-flessibile.pdf": "Copertina avvolgente della flessibile (PDF a 300 dpi, pagina singola)",
    "-copertina-rigida.pdf": "Copertina avvolgente della rigida (PDF a 300 dpi, pagina singola)",
    "-anteprima.png": "Anteprima della copertina (solo controllo visivo, non caricare)",
    "-guide.png": "Anteprima con guide di rifilo, dorso, zone sicure e area codice a barre (non caricare)",
    "scheda-kdp.md": "Scheda di caricamento campo per campo (forma canonica)",
    "scheda-kdp.json": "Scheda di caricamento in forma strutturata",
    "descrizione.html": "Descrizione per la pagina prodotto con i soli tag ammessi",
    "rapporto-verifiche.md": "Esito del quality gate tecnico",
    "OCR-LOOP.md": "Registro delle iterazioni della verifica OCR",
}


def _descrivi(nome: str) -> str:
    for suff, d in DESCRIZIONI.items():
        if nome.endswith(suff):
            return d
    if nome.startswith("OCR-REPORT"):
        return "Rapporto di un'iterazione della verifica OCR"
    if nome.startswith(("aplus-", "social-")):
        return "Immagine promozionale (A+ Content o social)"
    return "File di supporto"


def crea_pacchetto(progetto: Progetto) -> tuple[Rapporto, Path]:
    r = Rapporto("Pacchetto finale")
    uscita = progetto.uscita
    file = sorted(p for p in uscita.rglob("*") if p.is_file() and p.name != "MANIFEST.md")
    righe = [f"# MANIFEST — {progetto.titolo}", "", f"Autore: {progetto.autore}. Generato il {oggi()}.",
             "Hash SHA-256 calcolati sui file presenti in `uscita/` al momento della generazione.", "",
             "| File | Byte | SHA-256 | Descrizione |", "|---|---|---|---|"]
    for p in file:
        rel = p.relative_to(uscita).as_posix()
        righe.append(f"| {rel} | {p.stat().st_size} | `{sha256(p)}` | {_descrivi(p.name)} |")
    scrivi_testo(uscita / "MANIFEST.md", "\n".join(righe) + "\n")
    stato_verifiche = uscita / "verifiche" / "rapporto-verifiche.json"
    errori = 0
    if stato_verifiche.exists():
        for blocco in json.loads(leggi_testo(stato_verifiche)):
            errori += sum(1 for e in blocco["esiti"] if e["livello"] == "ERRORE")
    archivio = progetto.dir / f"pacchetto-{progetto.slug}-{oggi()}.zip"
    with zipfile.ZipFile(archivio, "w", zipfile.ZIP_DEFLATED) as z:
        for p in file + [uscita / "MANIFEST.md"]:
            z.write(p, Path("uscita") / p.relative_to(uscita))
        z.write(progetto.file_cfg, "libro.yaml")
        if progetto.manoscritto.exists():
            z.write(progetto.manoscritto, "sorgente/manoscritto.md")
    r.ok("PAC-MANIFEST", f"MANIFEST con {len(file)} file", "uscita/MANIFEST.md")
    r.ok("PAC-ZIP", f"Archivio {archivio.name} ({archivio.stat().st_size/1_048_576:.1f} MB)")
    if errori:
        r.avviso("PAC-ERRORI", f"Il pacchetto contiene file con {errori} errori di verifica aperti: NON pronto per il caricamento")
    elif not stato_verifiche.exists():
        r.avviso("PAC-NOVERIF", "Verifiche non ancora eseguite: eseguire `kdp.py verifica` prima del caricamento")
    else:
        r.ok("PAC-PRONTO", "Nessun errore di verifica aperto: pacchetto pronto per il caricamento manuale")
    return r, archivio
