"""Controllo tipografico e ortografico di base per testi italiani (manoscritto.md).

Distingue correzioni sicure (applicabili con --correggi: forme univocamente errate)
da segnalazioni che richiedono il giudizio dell'autore. Nessuna correzione stilistica
viene applicata senza richiesta: il testo appartiene all'autore.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .config import Progetto
from .util import Rapporto, leggi_testo, scrivi_testo


@dataclass
class Regola:
    codice: str
    schema: re.Pattern
    messaggio: str
    sostituzione: object = None      # stringa o funzione: solo per correzioni sicure
    livello: str = "AVVISO"


def _acc(m: re.Match) -> str:
    return m.group(0)[:-1] + "é"


REGOLE = [
    Regola("ORT-E-APO", re.compile(r"\bE['’](?=\s|$)"), "«E'» al posto di «È»", "È"),
    Regola("ORT-ACC-E", re.compile(r"\b(?:perch|poich|affinch|bench|finch|purch|giacch|sicch|cosicch|nonch|allorch|ventitr|trentatr|quarantatr|cinquantatr|sessantatr|settantatr|ottantatr|novantatr)è\b", re.I),
           "accento grave dove serve l'acuto (perché, affinché, ventitré…)", _acc),
    Regola("ORT-NE", re.compile(r"\bnè\b"), "«nè» al posto di «né»", "né"),
    Regola("ORT-PO", re.compile(r"\bpò\b"), "«pò» al posto di «po'»", "po’"),
    Regola("ORT-QUALE", re.compile(r"\b[Qq]ual['’](?=è|era)"), "«qual'è/qual'era» senza apostrofo: «qual è»",
           lambda m: m.group(0)[:-1] + " "),
    Regola("TIP-SPAZI", re.compile(r"(?<=\S)  +(?=\S)"), "spazi multipli fra parole", " "),
    Regola("TIP-SPAZIO-PUNT", re.compile(r"(?<=\w) +(?=[,.;:!?](?:\s|$))"), "spazio prima della punteggiatura", ""),
    Regola("TIP-PUNTINI", re.compile(r"\.{4,}"), "più di tre puntini di sospensione", "…"),
    Regola("TIP-RIPETIZIONE", re.compile(r"\b(\w{2,})\s+\1\b", re.I), "parola ripetuta consecutivamente"),
    Regola("TIP-SEGNAPOSTO", re.compile(r"\[(?:FONTE DA VERIFICARE|DA VERIFICARE|TODO|XXX)\]|\bTODO\b|\bXXX\b"),
           "segnaposto redazionale rimasto nel testo", None, "ERRORE"),
]


def _righe_testo(md: str):
    """Restituisce (numero_riga, testo) escludendo blocchi di codice e righe di sole immagini."""
    in_codice = False
    for n, riga in enumerate(md.split("\n"), 1):
        if riga.strip().startswith("```"):
            in_codice = not in_codice
            continue
        if in_codice or riga.strip().startswith("!["):
            continue
        yield n, riga


def controlla(progetto: Progetto, correggi: bool = False) -> Rapporto:
    r = Rapporto("Controllo tipografico e ortografico del manoscritto")
    md = leggi_testo(progetto.manoscritto)
    righe = md.split("\n")
    corrette = 0
    for regola in REGOLE:
        if regola.livello == "OK":
            continue
        occorrenze = []
        for n, riga in _righe_testo(md):
            for m in regola.schema.finditer(riga):
                occorrenze.append((n, m.group(0), riga[max(0, m.start() - 25): m.end() + 25]))
        if not occorrenze:
            continue
        esempi = "; ".join(f"r.{n}: «…{ctx.strip()}…»" for n, _, ctx in occorrenze[:4])
        if correggi and regola.sostituzione is not None:
            for i, riga in enumerate(righe):
                if not riga.strip().startswith(("```", "![")):
                    nuova = regola.schema.sub(regola.sostituzione, riga)
                    if nuova != riga:
                        righe[i] = nuova
                        corrette += 1
            r.info(regola.codice, f"{regola.messaggio}: {len(occorrenze)} occorrenze corrette", esempi)
        else:
            sicura = " (correggibile con --correggi)" if regola.sostituzione is not None else ""
            r.aggiungi(regola.livello, regola.codice, f"{regola.messaggio}: {len(occorrenze)} occorrenze{sicura}", esempi)

    testo = "\n".join(t for _, t in _righe_testo(md))
    # coerenza delle virgolette
    dritte, curve, caporali = testo.count('"'), testo.count("“") + testo.count("”"), testo.count("«") + testo.count("»")
    tipi = sum(1 for x in (dritte, curve, caporali) if x)
    if progetto.virgolette == "caporali" and curve and not caporali:
        if correggi:
            for i, riga in enumerate(righe):
                if not riga.strip().startswith(("```", "![")):
                    nuova = riga.replace("“", "«").replace("”", "»")
                    if nuova != riga:
                        righe[i] = nuova
                        corrette += 1
            r.info("TIP-VIRG-STILE", f"{curve} virgolette alte “ ” convertite in caporali « » secondo lo stile scelto")
        else:
            r.avviso("TIP-VIRG-STILE", f"Il testo usa virgolette alte “ ” ({curve}) ma lo stile scelto è «caporali»",
                     "Conversione uniforme con --correggi (le virgolette dritte sono già convertite in composizione).")
    if tipi > 1:
        r.avviso("TIP-VIRG", "Virgolette di tipi diversi nel testo",
                 f"dritte {dritte}, alte {curve}, caporali {caporali}; lo stile scelto è «{progetto.virgolette}». "
                 "Le virgolette dritte sono convertite automaticamente in composizione; le altre restano come scritte.")
    for n, riga in _righe_testo(md):
        if riga.count("«") != riga.count("»"):
            r.info("TIP-CAPORALI", "Caporali non bilanciati in un paragrafo (può essere un dialogo su più paragrafi)",
                   f"r.{n}: «…{riga[:60].strip()}…»")
            break
    lineette = {"–": testo.count("–"), "—": testo.count("—"), " - ": testo.count(" - ")}
    if sum(1 for v in lineette.values() if v) > 1:
        r.info("TIP-LINEETTE", "Lineette di lunghezza diversa usate per gli incisi",
               ", ".join(f"«{k.strip()}» {v}" for k, v in lineette.items() if v) + " — uniformare secondo lo stile della casa.")
    for n, riga in _righe_testo(md):
        parole = len(riga.split())
        if parole > 400:
            r.info("TIP-PAR-LUNGO", f"Paragrafo di {parole} parole", f"r.{n}: verificare che non manchino a capo")
        if riga.isupper() and len(riga.split()) >= 3 and not riga.startswith("#"):
            r.info("TIP-MAIUSC", "Riga interamente in maiuscolo: potrebbe essere un titolo non marcato", f"r.{n}: {riga[:60]}")
    # sezioni quasi identiche (errori di montaggio o contenuti ripetuti)
    sezioni = [x for x in re.split(r"(?m)^#\s+", md) if x.strip()]
    impronte = []
    for sez in sezioni:
        titolo_sez = sez.split("\n", 1)[0].strip()
        parole = re.findall(r"\w+", sez.lower())
        impronte.append((titolo_sez, {" ".join(parole[i:i + 6]) for i in range(max(len(parole) - 5, 0))}))
    coppie = []
    for i in range(len(impronte)):
        for j in range(i + 1, len(impronte)):
            a, b = impronte[i][1], impronte[j][1]
            if len(a) > 30 and len(b) > 30:
                jac = len(a & b) / len(a | b)
                if jac >= 0.6:
                    coppie.append((impronte[i][0], impronte[j][0], jac))
    if coppie:
        r.avviso("TIP-DUPLICATI", f"{len(coppie)} coppie di sezioni quasi identiche",
                 "; ".join(f"«{a[:30]}» ≈ «{b[:30]}» ({j:.0%})" for a, b, j in coppie[:5]) +
                 " — verificare che non sia un errore di montaggio: i contenuti ripetuti possono essere "
                 "considerati contenuti deludenti dalle linee guida KDP.")
    if correggi and corrette:
        scrivi_testo(progetto.manoscritto, "\n".join(righe))
        r.info("TIP-SALVATO", f"{corrette} righe corrette e salvate in sorgente/manoscritto.md",
               "L'originale resta in sorgente/originale/.")
    if not r.esiti:
        r.ok("TIP-OK", "Nessuna anomalia rilevata")
    return r
