"""Testi di servizio condivisi fra cartaceo ed ebook: colophon, numeri in lettere, mesi, quarta."""
from __future__ import annotations

import datetime as _dt

from .config import Progetto

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
        "settembre", "ottobre", "novembre", "dicembre"]

NUMERI_IN_LETTERE = ["uno", "due", "tre", "quattro", "cinque", "sei", "sette", "otto", "nove", "dieci",
                     "undici", "dodici", "tredici", "quattordici", "quindici", "sedici", "diciassette",
                     "diciotto", "diciannove", "venti", "ventuno", "ventidue", "ventitré", "ventiquattro",
                     "venticinque", "ventisei", "ventisette", "ventotto", "ventinove", "trenta",
                     "trentuno", "trentadue", "trentatré", "trentaquattro", "trentacinque", "trentasei",
                     "trentasette", "trentotto", "trentanove", "quaranta"]

ORDINALI = {1: "Prima", 2: "Seconda", 3: "Terza", 4: "Quarta", 5: "Quinta", 6: "Sesta",
            7: "Settima", 8: "Ottava", 9: "Nona", 10: "Decima"}

CLAUSOLA_FINZIONE = ("Questo libro è un’opera di fantasia. Nomi, personaggi, luoghi ed eventi sono frutto "
                     "dell’immaginazione dell’autore o sono usati in modo fittizio; ogni somiglianza con "
                     "persone reali, vive o defunte, o con fatti realmente accaduti è puramente casuale.")

CLAUSOLA_DIRITTI = ("Tutti i diritti sono riservati. Nessuna parte di questa pubblicazione può essere "
                    "riprodotta, archiviata in un sistema di recupero o trasmessa, in qualsiasi forma o con "
                    "qualsiasi mezzo, senza l’autorizzazione scritta del titolare dei diritti, salvo i casi "
                    "consentiti dalla legge.")


def riga_edizione(progetto: Progetto) -> str:
    n = int(progetto.libro.get("edizione") or 1)
    oggi = _dt.date.today()
    data = progetto.kdp.get("data_uscita") or ""
    try:
        d = _dt.date.fromisoformat(str(data)) if data else oggi
    except ValueError:
        d = oggi
    nome = ORDINALI.get(n, f"{n}ª")
    return f"{nome} edizione: {MESI[d.month - 1]} {d.year}"


def colophon(progetto: Progetto, formato: str) -> list[str]:
    """Righe del colophon (pagina dei diritti). `formato`: ebook | flessibile | rigida."""
    L = progetto.libro
    righe = []
    titolo = progetto.titolo + (f". {progetto.sottotitolo}" if progetto.sottotitolo else "")
    righe.append(f"{progetto.autore}, {titolo}")
    righe.append(f"© {progetto.anno} {progetto.titolare_diritti}")
    righe.append(progetto.t(CLAUSOLA_DIRITTI))
    righe.append(riga_edizione(progetto))
    if formato in ("flessibile", "rigida"):
        isbn = (progetto.kdp.get("isbn", {}) or {}).get(formato, "")
        if isbn:
            righe.append(f"ISBN {isbn}")
    marchio = (L.get("marchio_editoriale") or "").strip()
    if marchio:
        righe.append(progetto.t(marchio))
    credito = (progetto.cfg["copertina"].get("credito_immagine") or "").strip()
    if credito:
        righe.append(progetto.t(credito))
    for c in L.get("collaboratori") or []:
        nome = " ".join(x for x in [c.get("nome", ""), c.get("cognome", "")] if x)
        if nome and c.get("ruolo"):
            righe.append(progetto.t(f"{c['ruolo']}: {nome}"))
    if L.get("finzione", True) and (L.get("genere") in ("narrativa", "ragazzi", "poesia", None)):
        righe.append(CLAUSOLA_FINZIONE)
    for extra in progetto.cfg["diritti"].get("note_colophon") or []:
        righe.append(progetto.t(extra))
    return [r for r in righe if r.strip()]


def altri_titoli(progetto: Progetto) -> list[str]:
    return [progetto.t(x) for x in (progetto.libro.get("altri_titoli") or []) if str(x).strip()]
