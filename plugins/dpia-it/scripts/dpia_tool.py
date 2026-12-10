#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dpia_tool.py — Strumenti per il compilatore della DPIA (skill dpia-it; la versione è la costante VERSIONE, uguale al file VERSIONE della release).

Sottocomandi (tutti con sola libreria standard Python 3.8+):

  init           Crea il fascicolo da template (DPIA_<nome>.md + dpia-stato.md),
                 taglio essenziale/completo, profilo opzionale "it".
  avanzamento    Percentuale di completamento per sezione e punto di ripresa.
  valida         Completezza: sezioni ex art. 35, par. 7, segnaposto residui,
                 campi obbligatori dell'intestazione, valori fuori scala.
  coerenza       Regole di coerenza interna (triage, rischi, art. 36, piano
                 d'azione, durate di conservazione).
  rischi         Livello di rischio G×P con la griglia CNIL, accettabilità,
                 JSON per la mappa, soglia art. 36.
  fonti          Verifica delle citazioni normative contro la base pre-verificata
                 della skill (references/02 e 06).
  riservatezza   Scansione di dati identificativi di persone fisiche.
  registro       Estratto per il registro dei trattamenti (art. 30 GDPR).
  scadenzario    Piano d'azione (6.1) in CSV e calendario ICS.
  confronta      Differenze tematiche tra due versioni della DPIA (art. 35.11).
  log-compliance Profilo "Ufficio IT": conformità della conservazione dei log
                 e proposta di accordo sindacale ex art. 4 l. 300/1970.
  copertura      Modalità C: verifica la mappa di copertura (contenuti C01-C45 di
                 references/08) o la propone (--proponi); --da-template la genera
                 per una DPIA sul template CNIL.
  controlla      Esegue in sequenza valida, coerenza, rischi, fonti, riservatezza
                 (e copertura in Modalità C): quality gate di consegna, rapporto unico.
  analizza       Modalità D: analisi di una DPIA esistente (template o relazione):
                 lista di controllo C01-C45 con evidenze, verifiche normative N01-N24,
                 prescrizioni e suggerimenti; rapporto ANALISI_<nome>.md + JSON.

Modalità C (relazione specialistica a indice libero): il documento è riconosciuto
dalla presenza dell'allegato «Mappa di copertura» o del campo «Metrica del rischio»;
valida, coerenza, rischi, avanzamento e controlla si adattano ai capitoli liberi e
alla metrica dichiarata (CNIL, ENISA, personalizzata: references/09).

Uso rapido:
  python3 dpia_tool.py valida DPIA_nome.md
  python3 dpia_tool.py controlla DPIA_nome.md --json rapporto.json
  python3 dpia_tool.py --help ; python3 dpia_tool.py <sottocomando> --help

Convenzioni: encoding UTF-8 esplicito; "da verificare" e "[FONTE DA VERIFICARE]"
sono lacune dichiarate (conteggiate, non difetti); i segnaposto del template sono
difetti. Codici di uscita: 0 nessun difetto; 1 difetti; 2 errore d'uso.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple

VERSIONE = "7.1"
QUI = Path(__file__).resolve().parent
RADICE_SKILL = QUI.parent
LIVELLI = {1: "Trascurabile", 2: "Limitata", 3: "Significativa", 4: "Massima"}
NOMI_RISCHI = ("Accesso illegittimo", "Modifica indesiderata", "Scomparsa")

# Griglia CNIL usata anche da genera_dpia.py (coppie (probabilità, gravità)).
_VERDE = {(1, 1), (1, 2), (2, 1)}
_GIALLO = {(2, 2), (1, 3), (3, 1)}
_ARANCIO = {(1, 4), (4, 1), (2, 3), (3, 2)}

SEZIONI_ART35_7 = {
    # sezione del template → lettera dell'art. 35, par. 7
    "2.1": "a) descrizione sistematica dei trattamenti e delle finalità",
    "2.2": "a) descrizione sistematica (dati, processi, asset)",
    "3.1": "b) necessità e proporzionalità",
    "3.2": "b) necessità e proporzionalità (diritti degli interessati)",
    "5.1": "c) valutazione dei rischi",
    "5.2": "c) valutazione dei rischi (residui)",
    "5.4": "c) rischi — verifica art. 36",
    "4.1": "d) misure previste per affrontare i rischi",
    "6.1": "d) misure previste (piano d'azione)",
    "6.2": "parere del DPO (art. 35, par. 2)",
    "6.3": "opinione degli interessati (art. 35, par. 9)",
    "6.4": "decisione del titolare",
    "6.5": "riesame (art. 35, par. 11)",
    "1.1": "triage art. 35, par. 3",
    "1.2": "triage elenco Garante",
    "1.3": "triage criteri WP 248",
}
CAMPI_INTESTAZIONE = (
    "Trattamento valutato", "Titolare del trattamento", "Versione del documento",
    "Data", "Redatto da", "Classificazione", "Base metodologica",
)
FASI_PER_SEZIONE = {
    "0": "F7", "1": "F1", "2": "F2", "3": "F3", "4": "F4", "5": "F5", "6": "F6",
}


# --------------------------------------------------------------------------- #
# Utilità di base
# --------------------------------------------------------------------------- #
def leggi(percorso: Path) -> str:
    testo = percorso.read_text(encoding="utf-8-sig")
    return testo.replace("\r\n", "\n")


def scrivi(percorso: Path, testo: str, crlf: bool = False) -> None:
    if crlf:
        testo = testo.replace("\r\n", "\n").replace("\n", "\r\n")
    percorso.write_text(testo, encoding="utf-8", newline="")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().lower()


def pulisci_md(s: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"\*(.+?)\*", r"\1", s)
    s = re.sub(r"`(.+?)`", r"\1", s)
    return s.strip()


def oggi(args) -> dt.date:
    if getattr(args, "oggi", None):
        return dt.date.fromisoformat(args.oggi)
    return dt.date.today()


class Esito:
    """Raccoglie i rilievi di una funzione in forma uniforme."""

    def __init__(self, funzione: str):
        self.funzione = funzione
        self.rilievi: List[Dict] = []
        self.info: Dict = {}

    def aggiungi(self, livello: str, codice: str, messaggio: str,
                 sezione: str = "", riga: int = 0) -> None:
        self.rilievi.append({
            "livello": livello,  # DIFETTO | AVVISO | LACUNA | INFO
            "codice": codice, "messaggio": messaggio,
            "sezione": sezione, "riga": riga,
        })

    def difetti(self) -> List[Dict]:
        return [r for r in self.rilievi if r["livello"] == "DIFETTO"]

    def avvisi(self) -> List[Dict]:
        return [r for r in self.rilievi if r["livello"] == "AVVISO"]

    def lacune(self) -> List[Dict]:
        return [r for r in self.rilievi if r["livello"] == "LACUNA"]

    def come_dict(self) -> Dict:
        return {
            "funzione": self.funzione,
            "n_difetti": len(self.difetti()),
            "n_avvisi": len(self.avvisi()),
            "n_lacune": len(self.lacune()),
            "rilievi": self.rilievi,
            "info": self.info,
        }

    def stampa(self) -> None:
        d, a, l = len(self.difetti()), len(self.avvisi()), len(self.lacune())
        print(f"== {self.funzione}: {d} difetti, {a} avvisi, {l} lacune")
        for r in self.rilievi:
            if r["livello"] == "INFO":
                continue
            dove = f" [{r['sezione']}]" if r["sezione"] else ""
            riga = f" (riga {r['riga']})" if r["riga"] else ""
            print(f"  {r['livello']:7} {r['codice']:<12}{dove}{riga}: {r['messaggio']}")


# --------------------------------------------------------------------------- #
# Modello del documento
# --------------------------------------------------------------------------- #
class Documento:
    """Vista strutturata di una DPIA in Markdown (template della skill)."""

    def __init__(self, testo: str, origine: str = ""):
        self.testo = testo
        self.origine = origine
        self.righe = testo.split("\n")
        self.sezioni = self._indicizza()

    # Indice: numero di sezione ("5.2", "6", "0", "D") → (titolo, inizio, fine)
    def _indicizza(self) -> Dict[str, Tuple[str, int, int]]:
        indici = []
        for i, r in enumerate(self.righe):
            m = re.match(r"^(#{2,3})\s+(.*)$", r)
            if m:
                titolo = m.group(2).strip()
                n = re.match(r"^(\d+(?:\.\d+)?)[.\s]", titolo)
                if n:
                    chiave = n.group(1)
                elif re.match(r"^Allegat[oi]\s+([A-Z])\b", titolo, re.I):
                    chiave = re.match(r"^Allegat[oi]\s+([A-Z])\b", titolo, re.I).group(1).upper()
                elif re.match(r"^Allegat", titolo, re.I):
                    chiave = "ALLEGATI"
                elif re.match(r"^([A-Z])[.)]\s", titolo):
                    chiave = re.match(r"^([A-Z])[.)]\s", titolo).group(1)
                else:
                    chiave = norm(titolo)[:40]
                indici.append((chiave, titolo, i))
        sezioni = {}
        for k, (chiave, titolo, inizio) in enumerate(indici):
            fine = indici[k + 1][2] if k + 1 < len(indici) else len(self.righe)
            if chiave in sezioni:
                continue
            sezioni[chiave] = (titolo, inizio, fine)
        # le sezioni "N" (livello 2) devono contenere le "N.x": estendi la fine
        for chiave in list(sezioni):
            if "." not in chiave and chiave.isdigit():
                figli = [v for c, v in sezioni.items() if c.startswith(chiave + ".")]
                if figli:
                    titolo, inizio, fine = sezioni[chiave]
                    sezioni[chiave] = (titolo, inizio, max([fine] + [f[2] for f in figli]))
        return sezioni

    def ha(self, chiave: str) -> bool:
        return chiave in self.sezioni

    def corpo(self, chiave: str) -> List[Tuple[int, str]]:
        if chiave not in self.sezioni:
            return []
        _, inizio, fine = self.sezioni[chiave]
        return [(i, self.righe[i]) for i in range(inizio + 1, fine)]

    def testo_sezione(self, chiave: str) -> str:
        return "\n".join(r for _, r in self.corpo(chiave))

    def tabelle(self, chiave: str) -> List[Dict]:
        """Tabelle Markdown della sezione: {'riga': n, 'intestazione': [...], 'righe': [[...]]}"""
        risultato = []
        blocco = []
        inizio_blocco = 0
        for i, r in self.corpo(chiave) + [(-1, "")]:
            if r.lstrip().startswith("|"):
                if not blocco:
                    inizio_blocco = i
                blocco.append(r)
            else:
                if blocco:
                    risultato.append(self._parsa_tabella(blocco, inizio_blocco))
                    blocco = []
        return risultato

    @staticmethod
    def _parsa_tabella(blocco: List[str], riga: int) -> Dict:
        celle = []
        for r in blocco:
            if re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", r):
                continue
            celle.append([c.strip() for c in r.strip().strip("|").split("|")])
        if not celle:
            return {"riga": riga, "intestazione": [], "righe": []}
        return {"riga": riga, "intestazione": celle[0], "righe": celle[1:]}

    def intestazione(self) -> Dict[str, str]:
        """Prima tabella Campo/Valore del documento (prima della sezione 0)."""
        limite = min([v[1] for v in self.sezioni.values()] or [len(self.righe)])
        blocco = [r for r in self.righe[:limite] if r.lstrip().startswith("|")]
        if not blocco:
            return {}
        tab = self._parsa_tabella(blocco, 0)
        campi = {}
        for riga in tab["righe"]:
            if len(riga) >= 2:
                campi[pulisci_md(riga[0])] = pulisci_md(riga[1])
        return campi

    def titolo(self) -> str:
        for r in self.righe:
            if r.startswith("# "):
                return r[2:].strip()
        return ""


def carica_documento(percorso: str) -> Documento:
    p = Path(percorso)
    if not p.exists():
        sys.exit(f"Errore: file non trovato: {p}")
    return Documento(leggi(p), str(p))


# --------------------------------------------------------------------------- #
# Segnaposto del template
# --------------------------------------------------------------------------- #
def segnaposto_template() -> List[str]:
    """Tutti i token fra parentesi quadre presenti nel template della skill."""
    token = set()
    for nome in ("dpia-template.md", "profilo-it-inventario-log.md", "valutazione-necessita.md"):
        tpl = RADICE_SKILL / "templates" / nome
        if tpl.exists():
            for m in re.finditer(r"\[([^\]\n]{1,400})\]", leggi(tpl)):
                token.add(m.group(0))
    token.update({"[...]", "[sì/no]", "[gg/mm/aaaa]", "[v. x.y]", "[testo integrale]"})
    return sorted(token, key=len, reverse=True)


RE_INTERNO = re.compile(r"dpia_tool|genera_dpia|log-compliance|\bskill\b|\bFas[ei] [0-7]\b|\bF[0-7]\b(?= [—-])|"
                        r"\w+\.(?:json|csv|ics)\b|\bscripts/|\btemplates/|\breferences/|quality gate|"
                        r"`(?:init|avanzamento|valida|coerenza|rischi|fonti|riservatezza|registro|scadenzario|confronta|controlla|copertura|analizza)`", re.I)
RE_LACUNA = re.compile(r"\[(?:da verificare[^\]]*|FONTE DA VERIFICARE[^\]]*)\]", re.I)
RE_DA_VERIFICARE = re.compile(r"da verificare", re.I)


def trova_segnaposto(doc: Documento) -> List[Tuple[int, str]]:
    token = segnaposto_template()
    trovati = []
    for i, r in enumerate(doc.righe):
        if r.startswith("#"):
            continue
        for t in token:
            if t in r:
                trovati.append((i + 1, t))
        # token generici del tipo "[...]" con puntini o "[xxx]" senza spazi? solo i puntini
        for m in re.finditer(r"\[[^\]\n]*\.\.\.[^\]\n]*\]", r):
            if (i + 1, m.group(0)) not in trovati and not RE_LACUNA.match(m.group(0)):
                trovati.append((i + 1, m.group(0)))
    # segnaposto multilinea del template (es. il testo-guida di 6.3 che si chiude alla riga seguente)
    for m in re.finditer(r"\[[^\]]{0,400}\.\.\.[^\]]{0,400}\]", doc.testo):
        if "\n" in m.group(0):
            riga1 = doc.testo.count("\n", 0, m.start()) + 1
            trovati.append((riga1, m.group(0).split("\n")[0][:60] + "…]"))
    # deduplica
    visti = set()
    out = []
    for t in trovati:
        if t not in visti:
            visti.add(t)
            out.append(t)
    return out


def sezione_di_riga(doc: Documento, riga1: int) -> str:
    """Chiave di sezione più specifica che contiene la riga (1-based)."""
    migliore = ""
    for chiave, (_, inizio, fine) in doc.sezioni.items():
        if inizio < riga1 - 1 < fine:
            if len(chiave) > len(migliore) or not migliore:
                migliore = chiave
    return migliore


# --------------------------------------------------------------------------- #
# Estrazione di sì/no e dei valori G/P
# --------------------------------------------------------------------------- #
def si_no(cella: str) -> Optional[bool]:
    c = norm(pulisci_md(cella))
    if not c:
        return None
    if re.match(r"^(si|sì|s\b|ricorre|yes|x\b)", c):
        return True
    if re.match(r"^(no\b|non ricorre|n\b)", c):
        return False
    if "non so" in c or "da verificare" in c:
        return None
    if c.startswith("parz") or c.startswith("in via prudenziale"):
        return True
    return None


def valore_scala(cella: str) -> Optional[int]:
    """Primo intero della cella; None se assente. Non limita a 1-4 (serve per i controlli)."""
    c = pulisci_md(cella)
    m = re.match(r"^\s*\[?\s*(\d+)", c)
    if m:
        return int(m.group(1))
    m = re.search(r"\b([1-4])\b", c)
    return int(m.group(1)) if m else None


def estrai_rischi(doc: Documento) -> List[Dict]:
    """Legge le tabelle 5.1 e 5.2 e restituisce i tre rischi con g, p, g_res, p_res."""
    rischi = {n: {"nome": n} for n in NOMI_RISCHI}
    for tab in doc.tabelle("5.1"):
        for riga in tab["righe"]:
            if len(riga) < 7:
                continue
            nome = _nome_rischio(riga[0])
            if nome:
                rischi[nome]["g"] = valore_scala(riga[-2])
                rischi[nome]["p"] = valore_scala(riga[-1])
                rischi[nome]["riga_5_1"] = tab["riga"]
    for tab in doc.tabelle("5.2"):
        for riga in tab["righe"]:
            if len(riga) < 5:
                continue
            nome = _nome_rischio(riga[0])
            if nome:
                rischi[nome]["accettabile"] = pulisci_md(riga[1])
                rischi[nome]["misure_aggiuntive"] = pulisci_md(riga[2])
                rischi[nome]["g_res"] = valore_scala(riga[3])
                rischi[nome]["p_res"] = valore_scala(riga[4])
    return [rischi[n] for n in NOMI_RISCHI]


def _nome_rischio(cella: str) -> Optional[str]:
    c = norm(pulisci_md(cella))
    if c.startswith("accesso"):
        return "Accesso illegittimo"
    if c.startswith("modifica"):
        return "Modifica indesiderata"
    if c.startswith("scomparsa"):
        return "Scomparsa"
    return None


def livello_rischio(p: int, g: int) -> Tuple[str, str]:
    """Zona della mappa e giudizio di accettabilità suggerito."""
    if (p, g) in _VERDE:
        return "verde", "accettabile"
    if (p, g) in _GIALLO:
        return "giallo", "accettabile con monitoraggio"
    if (p, g) in _ARANCIO:
        return "arancio", "da ridurre con misure pianificate"
    return "rosso", "non accettabile"


# --------------------------------------------------------------------------- #
# Funzione 1 — init
# --------------------------------------------------------------------------- #
def cmd_init(args) -> int:
    tpl = RADICE_SKILL / "templates" / "dpia-template.md"
    if not tpl.exists():
        sys.exit(f"Errore: template non trovato: {tpl}")
    testo = leggi(tpl)
    nome = args.nome.strip()
    slug = re.sub(r"[^A-Za-z0-9]+", "-", unicodedata.normalize("NFKD", nome)).strip("-")[:60]
    data = oggi(args).strftime("%d/%m/%Y")
    sostituzioni = {
        "# [TITOLO] — ": f"# {nome} — ",
        "| Trattamento valutato | [nome del trattamento] |": f"| Trattamento valutato | {nome} |",
        "| Titolare del trattamento | [denominazione, sede, contatti] |":
            f"| Titolare del trattamento | {args.titolare or '[denominazione, sede, contatti]'} |",
        "| Versione del documento | [v. x.y] |": "| Versione del documento | v. 0.1 (bozza) |",
        "| Data | [gg/mm/aaaa] |": f"| Data | {data} |",
        "| Redatto da | [ruolo — non nominativi salvo necessità] |":
            f"| Redatto da | {args.redatto_da or '[ruolo — non nominativi salvo necessità]'} |",
        "| DPO (se designato) | [contatti istituzionali] |":
            f"| DPO (se designato) | {args.dpo or 'non designato / [contatti istituzionali]'} |",
        "| Classificazione | USO INTERNO |": f"| Classificazione | {args.classificazione} |",
    }
    for vecchio, nuovo in sostituzioni.items():
        testo = testo.replace(vecchio, nuovo)
    if args.taglio == "essenziale":
        testo = _taglio_essenziale(testo)
    if args.profilo == "it":
        inv = RADICE_SKILL / "templates" / "profilo-it-inventario-log.md"
        if inv.exists():
            allegato = leggi(inv).strip()
            testo = testo.replace(
                "C. Fonti e riferimenti normativi citati.",
                "C. Fonti e riferimenti normativi citati.\nD. Inventario dei log e conformità "
                "della conservazione (profilo \"Ufficio IT\", v. sotto).\n\n" + allegato,
            )
    out_dir = Path(args.out) if args.out else Path(".")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / f"DPIA_{slug}.md"
    if dest.exists() and not args.forza:
        sys.exit(f"Errore: {dest} esiste già (usa --forza per sovrascrivere).")
    scrivi(dest, testo, crlf=args.crlf)
    stato = out_dir / "dpia-stato.md"
    if not stato.exists() or args.forza:
        scrivi(stato, _stato_iniziale(nome, dest.name, args), crlf=args.crlf)
    print(f"[ok] Fascicolo creato: {dest}")
    print(f"[ok] Stato di lavoro: {stato}")
    print(f"     Taglio: {args.taglio}; profilo: {args.profilo or 'nessuno'}; data: {data}")
    e = Esito("init")
    e.info = {"file_dpia": str(dest), "file_stato": str(stato), "taglio": args.taglio,
              "profilo": args.profilo, "data": data}
    _json_out(args, e)
    return 0


def _taglio_essenziale(testo: str) -> str:
    """Taglio essenziale: le sezioni 4.2 e 4.3 sono sostituite da un'unica tabella."""
    inizio = testo.find("### 4.2 Misure generali di sistema")
    fine = testo.find("## 5. Valutazione dei rischi")
    if inizio == -1 or fine == -1:
        return testo
    sostituto = (
        "### 4.2 Misure generali di sistema e organizzative rilevanti per i rischi emersi\n"
        "[Taglio essenziale: elencare solo le misure pertinenti ai rischi della sezione 5.]\n"
        "| Misura | Attuazione (o motivo di assenza) | Valutazione | Correttivi |\n"
        "|---|---|---|---|\n"
        "| [...] | [...] | [...] | [...] |\n\n"
    )
    return testo[:inizio] + sostituto + testo[fine:]


def _stato_iniziale(nome: str, file_dpia: str, args) -> str:
    righe = [
        f"# dpia-stato.md — {nome}",
        f"**File DPIA:** {file_dpia} | **Creato:** {oggi(args).isoformat()} | "
        f"**Taglio:** {args.taglio} | **Profilo:** {args.profilo or 'nessuno'}",
        "", "| Fase | Stato | Note |", "|---|---|---|",
        "| F0 Inquadramento | in corso | |", "| F1 Triage | non avviata | |",
        "| F2 Contesto | non avviata | |", "| F3 Principi | non avviata | |",
        "| F4 Misure | non avviata | |", "| F5 Rischi | non avviata | |",
        "| F6 Validazione | non avviata | |", "| F7 Generazione | non avviata | |",
        "", "## Risposte raccolte", "(la skill aggiorna questa sezione a ogni fase)", "",
    ]
    return "\n".join(righe)


# --------------------------------------------------------------------------- #
# Funzione 2 — avanzamento
# --------------------------------------------------------------------------- #
def cmd_avanzamento(args) -> int:
    doc = carica_documento(args.md)
    if e_relazione(doc):
        return avanzamento_relazione(doc, Relazione(doc), args)
    e = Esito("avanzamento")
    segn = trova_segnaposto(doc)
    per_sezione: Dict[str, Dict] = {}
    for chiave, (titolo, inizio, fine) in sorted(doc.sezioni.items(), key=lambda kv: kv[1][1]):
        if "." in chiave or not chiave[0].isdigit():
            pass
        righe = doc.corpo(chiave)
        testo = "\n".join(r for _, r in righe)
        celle_totali = celle_piene = 0
        for tab in doc.tabelle(chiave):
            for riga in tab["righe"]:
                for cella in riga:
                    celle_totali += 1
                    if cella and not re.fullmatch(r"\[[^\]]*\]", cella):
                        celle_piene += 1
        n_segn = sum(1 for (r1, _) in segn if inizio < r1 - 1 < fine)
        n_lacune = len(RE_DA_VERIFICARE.findall(testo))
        n_parole = len(re.findall(r"\w+", testo))
        if celle_totali:
            pct = round(100 * celle_piene / celle_totali)
        else:
            pct = 100 if (n_parole > 20 and n_segn == 0) else (0 if n_segn or n_parole < 5 else 60)
        if n_segn and pct == 100:
            pct = 90
        per_sezione[chiave] = {
            "titolo": titolo, "completamento_pct": pct, "segnaposto": n_segn,
            "lacune": n_lacune, "parole": n_parole, "celle": f"{celle_piene}/{celle_totali}",
        }
    # solo sezioni numerate di livello 3 (o 2 senza figli) per il totale
    foglie = {k: v for k, v in per_sezione.items()
              if k[0].isdigit() and not any(o.startswith(k + ".") for o in per_sezione)}
    totale = round(sum(v["completamento_pct"] for v in foglie.values()) / max(1, len(foglie)))
    # punto di ripresa: prima sezione incompleta
    ripresa = next((k for k, v in sorted(foglie.items(), key=lambda kv: kv[1]["titolo"])
                    if v["completamento_pct"] < 100), None)
    stato = Path(args.md).parent / "dpia-stato.md"
    fase_stato = ""
    if stato.exists():
        for r in leggi(stato).split("\n"):
            if "| in corso" in r:
                fase_stato = r.strip("| ").split("|")[0].strip()
                break
    e.info = {
        "completamento_totale_pct": totale, "sezioni": per_sezione,
        "punto_di_ripresa": ripresa and f"{ripresa} — {per_sezione[ripresa]['titolo']}",
        "fase_in_corso_da_stato": fase_stato, "segnaposto_totali": len(segn),
        "lacune_totali": len(RE_DA_VERIFICARE.findall(doc.testo)),
    }
    print(f"== avanzamento: {totale}% complessivo — "
          f"{len(segn)} segnaposto residui, {e.info['lacune_totali']} lacune dichiarate")
    print(f"{'Sezione':<8}{'%':>5}  {'segn.':>5}  {'lacune':>6}  Titolo")
    for k, v in sorted(per_sezione.items(), key=lambda kv: doc.sezioni[kv[0]][1]):
        if not k[0].isdigit():
            continue
        print(f"{k:<8}{v['completamento_pct']:>4}%  {v['segnaposto']:>5}  {v['lacune']:>6}  {v['titolo'][:70]}")
    if ripresa:
        fase = FASI_PER_SEZIONE.get(ripresa.split(".")[0], "")
        print(f"Punto di ripresa: sezione {ripresa} ({fase}) — {per_sezione[ripresa]['titolo']}")
    if fase_stato:
        print(f"Fase in corso secondo dpia-stato.md: {fase_stato}")
    _json_out(args, e)
    return 0


# --------------------------------------------------------------------------- #
# Funzione 3 — valida
# --------------------------------------------------------------------------- #
def valida(doc: Documento) -> Esito:
    e = Esito("valida")
    # 3a. intestazione
    campi = doc.intestazione()
    if not campi:
        e.aggiungi("DIFETTO", "V-INTEST", "Tabella di intestazione (Campo/Valore) assente", "intestazione")
    for c in CAMPI_INTESTAZIONE:
        v = campi.get(c, "")
        if c not in campi:
            e.aggiungi("DIFETTO", "V-CAMPO", f"Campo obbligatorio assente: {c}", "intestazione")
        elif not v or re.fullmatch(r"\[[^\]]*\]", v):
            e.aggiungi("DIFETTO", "V-VUOTO", f"Campo obbligatorio vuoto o segnaposto: {c}", "intestazione")
    if "Data" in campi and campi["Data"] and not re.search(r"\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}", campi["Data"]):
        e.aggiungi("AVVISO", "V-DATA", f"Data non riconosciuta: «{campi['Data']}» (atteso gg/mm/aaaa)", "intestazione")
    # 3b. sezioni dell'art. 35, par. 7
    for sez, descr in SEZIONI_ART35_7.items():
        if not doc.ha(sez):
            e.aggiungi("DIFETTO", "V-SEZIONE", f"Sezione {sez} assente — {descr}", sez)
        elif len(re.findall(r"\w+", doc.testo_sezione(sez))) < 8:
            e.aggiungi("DIFETTO", "V-VUOTA", f"Sezione {sez} presente ma vuota — {descr}", sez)
    if not doc.ha("0"):
        e.aggiungi("AVVISO", "V-SINTESI", "Sezione 0 (sintesi direzionale) assente", "0")
    # 3c. segnaposto del template
    for riga1, tok in trova_segnaposto(doc):
        e.aggiungi("DIFETTO", "V-SEGNAP", f"Segnaposto del template non compilato: {tok}",
                   sezione_di_riga(doc, riga1), riga1)
    # 3d. lacune dichiarate (non difetti)
    n_lac = 0
    for i, r in enumerate(doc.righe):
        for m in RE_DA_VERIFICARE.finditer(r):
            n_lac += 1
    if n_lac:
        e.aggiungi("LACUNA", "V-LACUNE", f"{n_lac} occorrenze di «da verificare»/[FONTE DA VERIFICARE]: "
                   "lacune dichiarate da chiudere prima della firma", "", 0)
    # 3e. valori fuori scala
    for r in estrai_rischi(doc):
        for k in ("g", "p", "g_res", "p_res"):
            v = r.get(k)
            if v is not None and not 1 <= v <= 4:
                e.aggiungi("DIFETTO", "V-SCALA", f"{r['nome']}: valore {k.upper()}={v} fuori dalla scala CNIL 1-4",
                           "5.1" if k in ("g", "p") else "5.2")
        if doc.ha("5.1") and (r.get("g") is None or r.get("p") is None):
            e.aggiungi("DIFETTO", "V-GP", f"{r['nome']}: gravità o probabilità iniziale non valorizzata (1-4)", "5.1")
        if doc.ha("5.2") and (r.get("g_res") is None or r.get("p_res") is None):
            e.aggiungi("DIFETTO", "V-GPRES", f"{r['nome']}: gravità o probabilità residua non valorizzata (1-4)", "5.2")
    # 3f. esito del triage dichiarato
    t1 = doc.testo_sezione("1") if doc.ha("1") else ""
    if not re.search(r"Esito del triage", t1, re.I):
        e.aggiungi("DIFETTO", "V-ESITO", "Riga «Esito del triage:» assente nella sezione 1", "1")
    # 3g. riferimenti a strumenti interni: il documento consegnato non parla del processo che lo ha prodotto
    for i, r in enumerate(doc.righe):
        if r.startswith("#"):
            continue
        m = RE_INTERNO.search(r)
        if m:
            e.aggiungi("DIFETTO", "V-INTERNO", f"Riferimento a strumenti o file di lavoro nel documento: «{m.group(0)}» — "
                       "il testo consegnato non deve citare script, funzioni, fasi, skill o file di lavoro",
                       sezione_di_riga(doc, i + 1), i + 1)
    # 3h. Allegato A (estratto del registro) compilato, non rinviato
    if doc.ha("A"):
        ta = doc.testo_sezione("A")
        if not doc.tabelle("A") and (len(re.findall(r"\w+", ta)) < 60 or re.search(r"da predisporre|da compilare|vedere il file|file esterno", ta, re.I)):
            e.aggiungi("AVVISO", "V-ALLA", "Allegato A: estratto del registro non compilato nel documento (incollare le sette voci dell'art. 30)", "A")
    # 3i. avvertenza finale
    if not re.search(r"non costituisce parere legale", doc.testo, re.I):
        e.aggiungi("AVVISO", "V-AVVERT", "Avvertenza finale (non costituisce parere legale; responsabilità del titolare) assente")
    e.info = {"intestazione": campi, "n_sezioni": len(doc.sezioni), "n_parole": len(re.findall(r"\w+", doc.testo))}
    return e


def cmd_valida(args) -> int:
    doc = carica_documento(args.md)
    e = valida_relazione(doc, Relazione(doc)) if e_relazione(doc) else valida(doc)
    e.stampa()
    _json_out(args, e)
    return 1 if e.difetti() else 0


# --------------------------------------------------------------------------- #
# Funzione 4 — coerenza
# --------------------------------------------------------------------------- #
def _conta_si(doc: Documento, sez: str, colonna_ricorre: int = 1) -> Tuple[List[str], List[str], List[str]]:
    si, no, incerti = [], [], []
    for tab in doc.tabelle(sez):
        for riga in tab["righe"]:
            if len(riga) <= colonna_ricorre:
                continue
            etichetta = pulisci_md(riga[0])[:60]
            v = si_no(riga[colonna_ricorre])
            if v is True:
                si.append(etichetta)
            elif v is False:
                no.append(etichetta)
            else:
                incerti.append(etichetta)
    return si, no, incerti


def esito_triage_dichiarato(doc: Documento) -> Optional[str]:
    t = doc.testo_sezione("1") if doc.ha("1") else doc.testo
    m = re.search(r"Esito del triage\**:?\**\s*\**\s*([^\n]+)", t, re.I)
    if not m:
        return None
    frase = norm(m.group(1))
    if "non richiest" in frase or "non necessar" in frase or "non obbligator" in frase:
        return "NON RICHIESTA"
    if "raccomandat" in frase and "obbligatoria" not in frase.split("raccomandat")[0]:
        return "RACCOMANDATA"
    if "obbligatoria" in frase or "richiesta" in frase or "necessaria" in frase:
        return "OBBLIGATORIA"
    return None


def coerenza(doc: Documento, data_riferimento: Optional[dt.date] = None) -> Esito:
    e = Esito("coerenza")
    # C1 — triage
    si_a, _, inc_a = _conta_si(doc, "1.1")
    si_b, _, inc_b = _conta_si(doc, "1.2")
    si_c, _, inc_c = _conta_si(doc, "1.3")
    tip7_sola = False
    tipologie_si = []
    for et in si_b:
        m = re.match(r"^\[?(\d{1,2})", et)
        if m:
            tipologie_si.append(int(m.group(1)))
    if tipologie_si == [7] and len(si_c) == 0:
        tip7_sola = True
    if si_a or (tipologie_si and not tip7_sola) or len(si_c) >= 2:
        atteso = "OBBLIGATORIA"
    elif len(si_c) == 1 or tip7_sola:
        atteso = "RACCOMANDATA"
    else:
        atteso = "NON RICHIESTA"
    dichiarato = esito_triage_dichiarato(doc)
    e.info["triage"] = {"art35_3_si": si_a, "tipologie_si": tipologie_si, "criteri_si": si_c,
                        "incerti": inc_a + inc_b + inc_c, "atteso": atteso, "dichiarato": dichiarato}
    if dichiarato is None:
        e.aggiungi("DIFETTO", "C-ESITO", "Esito del triage non riconoscibile (obbligatoria/raccomandata/non richiesta)", "1")
    elif dichiarato != atteso:
        if dichiarato == "OBBLIGATORIA" and atteso == "RACCOMANDATA":
            e.aggiungi("AVVISO", "C-TRIAGE", f"Esito dichiarato OBBLIGATORIA con un solo criterio WP 248 ricorrente"
                       f"{' (tipologia 7 senza altro criterio)' if tip7_sola else ''}: ammesso a giudizio del "
                       "titolare (WP 248, pag. 11) ma la motivazione va esplicitata", "1")
        else:
            e.aggiungi("DIFETTO", "C-TRIAGE", f"Esito del triage dichiarato «{dichiarato}» ma dalle tabelle 1.1-1.3 "
                       f"risulta «{atteso}» (art. 35.3 sì: {len(si_a)}; tipologie sì: {tipologie_si}; "
                       f"criteri WP 248 sì: {len(si_c)})", "1")
    if tip7_sola and dichiarato == "OBBLIGATORIA":
        e.aggiungi("DIFETTO", "C-TIP7", "Tipologia 7 (tecnologie innovative) ricorre da sola senza alcun criterio WP 248: "
                   "la tipologia 7 richiede almeno un altro criterio (provv. 467/2018, all. 1, n. 7)", "1.2")
    if inc_a + inc_b + inc_c:
        e.aggiungi("LACUNA", "C-INCERTI", f"{len(inc_a + inc_b + inc_c)} righe di triage con esito non sì/no "
                   "(da verificare, parziale): trattate prudenzialmente come ricorrenti", "1")
    # C2 — residui ≤ iniziali
    rischi = estrai_rischi(doc)
    soglia36 = False
    for r in rischi:
        g, p, gr, pr = r.get("g"), r.get("p"), r.get("g_res"), r.get("p_res")
        if None in (g, p, gr, pr):
            continue
        if gr > g:
            e.aggiungi("DIFETTO", "C-GRES", f"{r['nome']}: gravità residua {gr} > gravità iniziale {g}", "5.2")
        if pr > p:
            e.aggiungi("DIFETTO", "C-PRES", f"{r['nome']}: probabilità residua {pr} > probabilità iniziale {p}", "5.2")
        if gr >= 3 and pr >= 3:
            soglia36 = True
        acc = norm(r.get("accettabile", ""))
        zona, _ = livello_rischio(min(max(p, 1), 4), min(max(g, 1), 4))
        if zona == "rosso" and acc.startswith("si") and "con" not in acc and "riserva" not in acc:
            e.aggiungi("AVVISO", "C-ACCETT", f"{r['nome']}: rischio iniziale in zona rossa (G{g}/P{p}) dichiarato "
                       "accettabile senza riserve", "5.2")
        if gr == g and pr == p and r.get("misure_aggiuntive") and len(r["misure_aggiuntive"]) > 15 \
                and not re.search(r"nessuna", norm(r["misure_aggiuntive"])):
            e.aggiungi("AVVISO", "C-INVAR", f"{r['nome']}: misure aggiuntive indicate ma G/P residui identici agli iniziali", "5.2")
    # C3 — art. 36
    t54 = doc.testo_sezione("5.4") if doc.ha("5.4") else ""
    m = re.search(r"non attenuabile\**\s*:\s*\**\s*(s[iì]|no)\b", t54, re.I)
    flag54 = None if not m else m.group(1).lower().startswith("s")
    e.info["art36"] = {"soglia_raggiunta_dai_residui": soglia36, "dichiarato_in_5_4": flag54}
    if doc.ha("5.4"):
        if flag54 is None:
            e.aggiungi("DIFETTO", "C-ART36", "Sezione 5.4: manca la dichiarazione «Rischio residuo elevato non attenuabile: sì/no»", "5.4")
        elif soglia36 and flag54 is False:
            e.aggiungi("DIFETTO", "C-ART36", "Sezione 5.4 dichiara «no» ma almeno un rischio residuo ha G≥3 e P≥3: "
                       "verificare l'obbligo di consultazione preventiva (art. 36, par. 1)", "5.4")
        elif not soglia36 and flag54 is True:
            e.aggiungi("AVVISO", "C-ART36", "Sezione 5.4 dichiara «sì» ma nessun rischio residuo raggiunge G≥3 e P≥3: "
                       "motivare il ricorso all'art. 36 o correggere", "5.4")
    # C4 — misure aggiuntive di 5.2 presenti nel piano 6.1
    piano = []          # righe della tabella principale del piano (intestazione «Misura…»)
    testo_piano_parti = []  # testo di tutte le tabelle di 6.1 (anche adempimenti paralleli)
    for tab in doc.tabelle("6.1"):
        principale = bool(tab["intestazione"]) and norm(tab["intestazione"][0]).startswith("misura")
        for riga in tab["righe"]:
            if riga and riga[0]:
                testo_piano_parti.append(pulisci_md(riga[0]))
                if principale:
                    piano.append(riga)
    righe_piano = [norm(x) for x in testo_piano_parti]
    orfane = []
    for r in rischi:
        for mis in _spezza_misure(r.get("misure_aggiuntive", "")):
            if not _misura_presente(mis, righe_piano):
                orfane.append((r["nome"], mis))
    for nome, mis in orfane:
        e.aggiungi("DIFETTO", "C-ORFANA", f"{nome}: misura aggiuntiva «{mis[:70]}» non ritrovata nel piano d'azione 6.1", "6.1")
    # C5 — piano d'azione: responsabile, termine, avanzamento
    for riga in piano:
        if len(riga) < 6:
            e.aggiungi("AVVISO", "C-PIANO", f"Riga del piano con {len(riga)} colonne (attese 6): «{pulisci_md(riga[0])[:50]}»", "6.1")
            continue
        if not riga[1] or re.fullmatch(r"\[[^\]]*\]", riga[1]):
            e.aggiungi("DIFETTO", "C-RESP", f"Misura senza responsabile: «{pulisci_md(riga[0])[:60]}»", "6.1")
        if not riga[2] or re.fullmatch(r"\[[^\]]*\]", riga[2]):
            e.aggiungi("DIFETTO", "C-TERMINE", f"Misura senza termine: «{pulisci_md(riga[0])[:60]}»", "6.1")
        av = norm(riga[5])
        if av and not re.match(r"^(non avviat|in corso|completat)", av):
            e.aggiungi("AVVISO", "C-AVANZ", f"Avanzamento non standard «{riga[5][:30]}» (attesi: non avviato / in corso / completato)", "6.1")
    # C6 — tabella dei dati: durate e giustificazioni
    for tab in doc.tabelle("2.2"):
        if not tab["intestazione"] or "conservazione" not in norm(" ".join(tab["intestazione"])):
            continue
        for riga in tab["righe"]:
            if len(riga) < 5:
                continue
            cat = pulisci_md(riga[0])[:50]
            durata, giust = norm(riga[3]), norm(riga[4])
            if not durata or re.fullmatch(r"\[[^\]]*\]", riga[3]):
                e.aggiungi("DIFETTO", "C-DURATA", f"Categoria «{cat}»: durata di conservazione assente", "2.2")
            elif re.search(r"illimitat|per sempre|indefinit|non definit|permanent", durata) and len(giust) < 25:
                e.aggiungi("DIFETTO", "C-DURATA", f"Categoria «{cat}»: conservazione «{riga[3][:30]}» senza giustificazione "
                           "adeguata (art. 5, par. 1, lett. e)", "2.2")
            if not re.search(r"\w", giust) or re.fullmatch(r"\[[^\]]*\]", riga[4]):
                e.aggiungi("DIFETTO", "C-GIUST", f"Categoria «{cat}»: giustificazione della durata assente", "2.2")
    # C7 — 6.3 opinione degli interessati
    t63 = norm(doc.testo_sezione("6.3")) if doc.ha("6.3") else ""
    if t63 and not re.search(r"raccolt|consultat|motiv|non raccolta per", t63):
        e.aggiungi("DIFETTO", "C-ART35-9", "Sezione 6.3: né raccolta dell'opinione né motivazione documentata della mancata consultazione", "6.3")
    # C8 — 6.4 decisione
    t64 = norm(doc.testo_sezione("6.4")) if doc.ha("6.4") else ""
    if t64 and not re.search(r"valida|respinge|respinta", t64):
        e.aggiungi("DIFETTO", "C-DECIS", "Sezione 6.4: decisione del titolare (valida / valida a condizione / respinge) non riconoscibile", "6.4")
    # C9 — sintesi direzionale coerente con l'esito
    t0 = norm(doc.testo_sezione("0")) if doc.ha("0") else ""
    if t0 and dichiarato:
        if dichiarato == "OBBLIGATORIA" and "non richiest" in t0:
            e.aggiungi("DIFETTO", "C-SINTESI", "Sintesi direzionale parla di DPIA non richiesta ma il triage è OBBLIGATORIA", "0")
        if dichiarato == "NON RICHIESTA" and "obbligatoria" in t0 and "non obbligatoria" not in t0:
            e.aggiungi("DIFETTO", "C-SINTESI", "Sintesi direzionale parla di DPIA obbligatoria ma il triage è NON RICHIESTA", "0")
    # C10 — riesame presente
    t65 = doc.testo_sezione("6.5") if doc.ha("6.5") else ""
    if doc.ha("6.5") and not re.search(r"\d{1,2}/\d{1,2}/\d{4}|\d+\s*mes|\d{4}|anno|variazion|evento", t65, re.I):
        e.aggiungi("AVVISO", "C-RIESAME", "Sezione 6.5: data o evento del riesame non indicato", "6.5")
    e.info["rischi"] = rischi
    e.info["n_misure_piano"] = len(piano)
    return e


def _spezza_misure(testo: str) -> List[str]:
    testo = pulisci_md(testo)
    if not testo or norm(testo) in ("nessuna", "-", "—", "n/a"):
        return []
    parti = re.split(r";|\n|(?<=\))\s*,\s*(?=[A-ZÀ-Ü])", testo)
    out = []
    for p in parti:
        p = re.sub(r"\([^)]*\)", "", p).strip(" .")
        if len(p) >= 12:
            out.append(p)
    return out


_STOP = set("""di del della dei delle degli dello da dal dalla dei dalle dallo a al alla ai alle allo e ed o
con per su in nel nella nei nelle nello un una uno il lo la i gli le che non si è e' ogni tutti tutte sui
sulle sulla sul tra fra ad come anche solo entro prima dopo cui se""".split())


def _parole_chiave(s: str) -> set:
    return {w for w in re.findall(r"[a-zà-ü0-9]{4,}", norm(s)) if w not in _STOP}


def _misura_presente(misura: str, righe_piano: List[str]) -> bool:
    """Una misura è presente se UNA riga del piano condivide almeno metà delle sue parole chiave
    (confronto riga per riga: il confronto sul testo intero del piano produce falsi negativi)."""
    chiavi = _parole_chiave(misura)
    if not chiavi:
        return True
    soglia = 0.5 if len(chiavi) > 3 else (len(chiavi) - 1) / len(chiavi) if len(chiavi) > 1 else 1.0
    for riga in righe_piano:
        presenti = sum(1 for k in chiavi if k in riga or k[:-1] in riga)
        if presenti / len(chiavi) >= soglia:
            return True
    return False


def cmd_coerenza(args) -> int:
    doc = carica_documento(args.md)
    if e_relazione(doc):
        rel = Relazione(doc)
        metrica, _, _ = metrica_del_documento(doc, rel)
        e = coerenza_relazione(doc, rel, metrica, rischi_relazione(doc, rel, metrica, stampa=False))
    else:
        e = coerenza(doc)
    e.stampa()
    _json_out(args, e)
    return 1 if e.difetti() else 0


# --------------------------------------------------------------------------- #
# Funzione 5 — rischi
# --------------------------------------------------------------------------- #
def cmd_rischi(args) -> int:
    doc = carica_documento(args.md)
    if e_relazione(doc):
        rel = Relazione(doc)
        metrica, err, _ = metrica_del_documento(doc, rel)
        for m in err:
            print(f"  [metrica] {m}")
        e = rischi_relazione(doc, rel, metrica)
        for r in e.rilievi:
            if r["livello"] in ("DIFETTO", "AVVISO"):
                print(f"  {r['livello']} {r['codice']}: {r['messaggio']}")
        if args.json_mappa:
            if metrica and metrica.nome == "CNIL":
                dati = {"rischi": [{k: v[k] for k in ("nome", "g", "p", "g_res", "p_res") if k in v} for v in e.info.get("rischi", [])]}
                Path(args.json_mappa).write_text(json.dumps(dati, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"[ok] JSON per genera_dpia.py --rischi: {args.json_mappa}")
            else:
                print("[avviso] La mappa 4x4 di genera_dpia.py è definita per la metrica CNIL: JSON non prodotto")
        _json_out(args, e)
        return 1 if e.difetti() else 0
    e = Esito("rischi")
    rischi = estrai_rischi(doc)
    righe_out = []
    soglia = []
    for r in rischi:
        g, p = r.get("g"), r.get("p")
        if g is None or p is None:
            e.aggiungi("DIFETTO", "R-GP", f"{r['nome']}: G/P iniziali non valorizzati", "5.1")
            continue
        if not (1 <= g <= 4 and 1 <= p <= 4):
            e.aggiungi("DIFETTO", "R-SCALA", f"{r['nome']}: G{g}/P{p} fuori scala", "5.1")
            continue
        zona, giudizio = livello_rischio(p, g)
        voce = {"nome": r["nome"], "g": g, "p": p, "zona_iniziale": zona, "giudizio_iniziale": giudizio,
                "indice_iniziale": g * p}
        gr, pr = r.get("g_res"), r.get("p_res")
        if gr is not None and pr is not None and 1 <= gr <= 4 and 1 <= pr <= 4:
            zr, gi = livello_rischio(pr, gr)
            voce.update({"g_res": gr, "p_res": pr, "zona_residua": zr, "giudizio_residuo": gi,
                         "indice_residuo": gr * pr, "riduzione_pct": round(100 * (1 - (gr * pr) / (g * p)))})
            if gr >= 3 and pr >= 3:
                soglia.append(r["nome"])
        righe_out.append(voce)
    e.info["rischi"] = righe_out
    e.info["soglia_art36"] = soglia
    print("== rischi (griglia CNIL: verde/giallo/arancio/rosso; indice = G×P)")
    print(f"{'Rischio':<24}{'Iniziale':<14}{'Zona':<9}{'Residuo':<12}{'Zona':<9}{'Riduz.':>6}  Giudizio suggerito")
    for v in righe_out:
        ini = f"G{v['g']}/P{v['p']} ({v['indice_iniziale']})"
        if "g_res" in v:
            res = f"G{v['g_res']}/P{v['p_res']} ({v['indice_residuo']})"
            print(f"{v['nome']:<24}{ini:<14}{v['zona_iniziale']:<9}{res:<12}{v['zona_residua']:<9}"
                  f"{v['riduzione_pct']:>5}%  {v['giudizio_residuo']}")
        else:
            print(f"{v['nome']:<24}{ini:<14}{v['zona_iniziale']:<9}{'—':<12}{'—':<9}{'':>6}  {v['giudizio_iniziale']}")
    if soglia:
        e.aggiungi("AVVISO", "R-ART36", f"Soglia art. 36 raggiunta dai rischi residui: {', '.join(soglia)} — "
                   "valutare la consultazione preventiva del Garante prima di iniziare il trattamento")
        print(f"Soglia art. 36 raggiunta: {', '.join(soglia)}")
    else:
        print("Soglia art. 36 (G≥3 e P≥3 residui): non raggiunta")
    if args.json_mappa:
        dati = {"rischi": [{k: v[k] for k in ("nome", "g", "p", "g_res", "p_res") if k in v} for v in righe_out]}
        Path(args.json_mappa).write_text(json.dumps(dati, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[ok] JSON per genera_dpia.py --rischi: {args.json_mappa}")
    for r in e.rilievi:
        if r["livello"] == "DIFETTO":
            print(f"  DIFETTO {r['codice']}: {r['messaggio']}")
    _json_out(args, e)
    return 1 if e.difetti() else 0


# --------------------------------------------------------------------------- #
# Funzione 6 — fonti
# --------------------------------------------------------------------------- #
def base_fonti() -> Dict:
    """Riferimenti pre-verificati estratti da references/02 e 06."""
    base = {"gdpr_art": set(), "codice_art": set(), "provv": set(), "docweb": set(),
            "leggi": set(), "altri": set(), "testo": ""}
    testi = []
    for nome in ("02_normativa-italia.md", "06_profilo-it-conservazione-log.md"):
        p = RADICE_SKILL / "references" / nome
        if p.exists():
            testi.append(leggi(p))
    testo = "\n".join(testi)
    base["testo"] = norm(testo)
    for m in re.finditer(r"artt?\.\s*((?:\d+(?:-\w+)?(?:\s*,\s*|\s*-\s*|\s*e\s*)?)+)", testo):
        for n in re.findall(r"\d+(?:-[a-z]+)?", m.group(1)):
            if "-" in n:
                base["codice_art"].add(n)
            else:
                base["gdpr_art"].add(n)
                base["codice_art"].add(n)
    for m in re.finditer(r"n\.\s*(\d{1,4})\s*(?:del|dell'|/)\s*(?:\d{1,2}\s+\w+\s+)?(\d{4})", testo):
        base["provv"].add(f"{m.group(1)}/{m.group(2)}")
    for m in re.finditer(r"(\d{1,4})/(\d{4})", testo):
        base["provv"].add(f"{m.group(1)}/{m.group(2)}")
    for m in re.finditer(r"doc\.\s*web\s*n?\.?\s*(\d{6,8})", testo, re.I):
        base["docweb"].add(m.group(1))
    for m in re.finditer(r"(?:D\.?\s?Lgs\.?|decreto legislativo|legge|l\.|D\.P\.C\.M\.|D\.L\.)\s*(?:n\.\s*)?(\d{1,4})[/\s](\d{4})", testo, re.I):
        base["leggi"].add(f"{m.group(1)}/{m.group(2)}")
    for m in re.finditer(r"(\d{1,2}\s+\w+\s+(\d{4}))\s*,?\s*n\.\s*(\d{1,4})", testo):
        base["leggi"].add(f"{m.group(3)}/{m.group(2)}")
    return base


def estrai_citazioni(doc: Documento) -> List[Dict]:
    cit = []
    for i, r in enumerate(doc.righe):
        # articoli GDPR / Codice
        for m in re.finditer(r"artt?\.\s*(\d+(?:-[a-z]+)?)(?:\s*,\s*(?:par\.|c\.|comma)\s*\d+)?[^.;|)]{0,60}?"
                             r"(GDPR|Regolamento|RGPD|Codice|D\.?\s?Lgs\.?\s*196|l\.\s*300|Statuto|AI Act|c\.c\.|c\.p\.p\.)",
                             r, re.I):
            cit.append({"tipo": "articolo", "valore": m.group(1), "contesto": m.group(2), "riga": i + 1, "testo": m.group(0)[:90]})
        for m in re.finditer(r"provv(?:edimento|\.)[^.;|\n]{0,40}?n\.\s*(\d{1,4})\s*(?:/|del\s+(?:\d{1,2}\s+\w+\s+)?)(\d{4})", r, re.I):
            cit.append({"tipo": "provvedimento", "valore": f"{m.group(1)}/{m.group(2)}", "riga": i + 1, "testo": m.group(0)[:90]})
        for m in re.finditer(r"doc\.\s*web\s*n?\.?\s*(\d{6,8})", r, re.I):
            cit.append({"tipo": "docweb", "valore": m.group(1), "riga": i + 1, "testo": m.group(0)})
        for m in re.finditer(r"(?:D\.?\s?Lgs\.?|decreto legislativo|legge|\bl\.|D\.P\.C\.M\.|D\.L\.)\s*(?:n\.\s*)?(\d{1,4})/(\d{4})", r, re.I):
            cit.append({"tipo": "legge", "valore": f"{m.group(1)}/{m.group(2)}", "riga": i + 1, "testo": m.group(0)})
        for m in re.finditer(r"(?:D\.?\s?Lgs\.?|decreto legislativo|legge|\bl\.|D\.L\.)\s*(\d{1,2}\s+\w+\s+(\d{4}))\s*,?\s*n\.\s*(\d{1,4})", r, re.I):
            cit.append({"tipo": "legge", "valore": f"{m.group(3)}/{m.group(2)}", "riga": i + 1, "testo": m.group(0)[:90]})
    return cit


def fonti(doc: Documento) -> Esito:
    e = Esito("fonti")
    base = base_fonti()
    citazioni = estrai_citazioni(doc)
    esiti = []
    for c in citazioni:
        stato = "DA VERIFICARE"
        if c["tipo"] == "articolo":
            ctx = norm(c.get("contesto", ""))
            n = c["valore"]
            if ctx.startswith(("gdpr", "regolamento", "rgpd")):
                if "-" in n:
                    stato = "DA VERIFICARE"
                elif not 1 <= int(n) <= 99:
                    stato = "INESISTENTE"
                    e.aggiungi("DIFETTO", "F-GDPR", f"Riga {c['riga']}: «{c['testo']}» — il GDPR ha 99 articoli", sezione_di_riga(doc, c["riga"]), c["riga"])
                else:
                    stato = "VERIFICATA" if n in base["gdpr_art"] else "ESISTENTE (contenuto da verificare)"
            elif ctx.startswith(("codice", "d.lgs", "d lgs", "dlgs")):
                if "-" in n or n.isdigit():
                    stato = "VERIFICATA" if n in base["codice_art"] else "DA VERIFICARE"
            elif ctx.startswith(("l. 300", "statuto")):
                stato = "VERIFICATA" if n == "4" else "DA VERIFICARE"
            elif ctx.startswith("ai act"):
                stato = "VERIFICATA" if n in ("27",) else "DA VERIFICARE"
            else:
                stato = "DA VERIFICARE"
        elif c["tipo"] == "provvedimento":
            stato = "VERIFICATA" if c["valore"] in base["provv"] else "DA VERIFICARE"
        elif c["tipo"] == "docweb":
            stato = "VERIFICATA" if c["valore"] in base["docweb"] else "DA VERIFICARE"
        elif c["tipo"] == "legge":
            stato = "VERIFICATA" if c["valore"] in base["leggi"] else "DA VERIFICARE"
        c["stato"] = stato
        esiti.append(c)
    # deduplica per (tipo, valore, stato)
    riepilogo: Dict[Tuple, Dict] = {}
    for c in esiti:
        k = (c["tipo"], c["valore"], c.get("contesto", ""), c["stato"])
        riepilogo.setdefault(k, {"tipo": c["tipo"], "valore": c["valore"], "contesto": c.get("contesto", ""),
                                 "stato": c["stato"], "righe": [], "esempio": c["testo"]})
        riepilogo[k]["righe"].append(c["riga"])
    da_verificare = [v for v in riepilogo.values() if v["stato"] == "DA VERIFICARE"]
    gia_marcate = len(re.findall(r"\[FONTE DA VERIFICARE\]", doc.testo))
    for v in da_verificare:
        righe_marcate = [r for r in v["righe"] if "[FONTE DA VERIFICARE]" in doc.righe[r - 1]]
        liv = "LACUNA" if righe_marcate else "AVVISO"
        e.aggiungi(liv, "F-NONBASE", f"{v['tipo']} {v['valore']} {('(' + v['contesto'] + ')') if v['contesto'] else ''} "
                   f"non presente nella base pre-verificata — righe {v['righe'][:6]}"
                   f"{'' if righe_marcate else ' — da marcare [FONTE DA VERIFICARE] o verificare'}",
                   sezione_di_riga(doc, v["righe"][0]), v["righe"][0])
    e.info = {"n_citazioni": len(esiti), "riepilogo": list(riepilogo.values()),
              "n_verificate": sum(1 for v in riepilogo.values() if v["stato"] == "VERIFICATA"),
              "n_esistenti_non_in_base": sum(1 for v in riepilogo.values() if v["stato"].startswith("ESISTENTE")),
              "n_da_verificare": len(da_verificare), "n_inesistenti": sum(1 for v in riepilogo.values() if v["stato"] == "INESISTENTE"),
              "marcatori_presenti": gia_marcate}
    return e


def cmd_fonti(args) -> int:
    doc = carica_documento(args.md)
    e = fonti(doc)
    e.stampa()
    i = e.info
    print(f"Citazioni: {i['n_citazioni']} occorrenze, {len(i['riepilogo'])} distinte — verificate {i['n_verificate']}, "
          f"esistenti non in base {i['n_esistenti_non_in_base']}, da verificare {i['n_da_verificare']}, inesistenti {i['n_inesistenti']}")
    if args.marca:
        righe = list(doc.righe)
        for r in e.rilievi:
            if r["codice"] == "F-NONBASE" and r["livello"] == "AVVISO":
                for n in [x for x in re.findall(r"\d+", r["messaggio"].split("righe")[-1])]:
                    k = int(n) - 1
                    if 0 <= k < len(righe) and "[FONTE DA VERIFICARE]" not in righe[k]:
                        righe[k] = righe[k].rstrip() + " [FONTE DA VERIFICARE]"
        dest = Path(args.marca)
        scrivi(dest, "\n".join(righe))
        print(f"[ok] Copia marcata: {dest}")
    _json_out(args, e)
    return 1 if e.difetti() else 0


# --------------------------------------------------------------------------- #
# Funzione 7 — riservatezza
# --------------------------------------------------------------------------- #
RE_CF = re.compile(r"\b[A-Z]{6}\d{2}[A-EHLMPRST]\d{2}[A-Z]\d{3}[A-Z]\b")
RE_IBAN = re.compile(r"\bIT\s?\d{2}\s?[A-Z]\s?(?:\d{4}\s?){4}\d{3}\b|\bIT\d{2}[A-Z]\d{22}\b")
RE_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
RE_TEL = re.compile(r"(?<![\d/])(?:\+39\s?)?(?:3\d{2}|0\d{1,3})[\s.\-]?\d{6,7}\b(?![\d/])")
RE_TITOLO_NOME = re.compile(r"\b(?:Sig\.ra|Sig\.|Sig|Dott\.ssa|Dott\.|Dr\.|Ing\.|Avv\.|Prof\.ssa|Prof\.|Rag\.|Geom\.)\s+"
                            r"([A-ZÀ-Ü][a-zà-ü]+(?:\s+[A-ZÀ-Ü][a-zà-ü]+){1,2})")
RE_NATO = re.compile(r"\bnat[oa]\s+(?:a|il)\b[^.\n|]{0,60}", re.I)
RE_TARGA = re.compile(r"\b[A-Z]{2}\s?\d{3}\s?[A-Z]{2}\b")
DOMINI_ESEMPIO = (".example", "example.", ".test", ".invalid", ".local")


def riservatezza(doc: Documento, nomi_noti: Optional[List[str]] = None) -> Esito:
    e = Esito("riservatezza")
    for i, r in enumerate(doc.righe):
        if r.startswith("#"):
            continue
        riga1 = i + 1
        sez = sezione_di_riga(doc, riga1)
        for m in RE_CF.finditer(r):
            e.aggiungi("DIFETTO", "P-CF", f"Codice fiscale: {m.group(0)}", sez, riga1)
        for m in RE_IBAN.finditer(r):
            e.aggiungi("DIFETTO", "P-IBAN", f"IBAN: {m.group(0)}", sez, riga1)
        for m in RE_EMAIL.finditer(r):
            v = m.group(0)
            if any(d in v.lower() for d in DOMINI_ESEMPIO):
                continue
            if re.match(r"^(dpo|rpd|privacy|info|segreteria|protocollo|urp|pec|amministrazione|ufficio|hr|it|helpdesk|noreply|no-reply)[\w.-]*@", v, re.I):
                e.aggiungi("AVVISO", "P-EMAIL", f"Indirizzo e-mail istituzionale (ammesso se di ruolo): {v}", sez, riga1)
            else:
                e.aggiungi("DIFETTO", "P-EMAIL", f"Indirizzo e-mail riferibile a persona fisica: {v}", sez, riga1)
        for m in RE_TEL.finditer(r):
            e.aggiungi("DIFETTO", "P-TEL", f"Numero di telefono: {m.group(0).strip()}", sez, riga1)
        for m in RE_TITOLO_NOME.finditer(r):
            e.aggiungi("DIFETTO", "P-NOME", f"Titolo seguito da nome di persona: {m.group(0)}", sez, riga1)
        for m in RE_NATO.finditer(r):
            e.aggiungi("DIFETTO", "P-NASCITA", f"Dati di nascita: «{m.group(0).strip()[:50]}»", sez, riga1)
        if RE_TARGA.search(r) and re.search(r"\btarga\b", r, re.I) and not re.search(r"\b(es\.|esempio|formato)\b", r, re.I):
            e.aggiungi("AVVISO", "P-TARGA", f"Possibile targa reale: {RE_TARGA.search(r).group(0)}", sez, riga1)
        for n in nomi_noti or []:
            if n and n.lower() in r.lower():
                e.aggiungi("DIFETTO", "P-NOMENOTO", f"Nome dall'elenco fornito: {n}", sez, riga1)
    e.info = {"n_righe": len(doc.righe), "nomi_noti": len(nomi_noti or [])}
    return e


def cmd_riservatezza(args) -> int:
    doc = carica_documento(args.md)
    nomi = []
    if args.nomi:
        nomi = [r.strip() for r in leggi(Path(args.nomi)).split("\n") if r.strip() and not r.startswith("#")]
    e = riservatezza(doc, nomi)
    e.stampa()
    print("Nota: scansione euristica (codice fiscale, IBAN, e-mail, telefoni, titolo+nome, dati di nascita, targhe, "
          "elenco nomi opzionale). Non sostituisce la rilettura umana; i ruoli sono ammessi, i nominativi no (principio 7).")
    _json_out(args, e)
    return 1 if e.difetti() else 0


# --------------------------------------------------------------------------- #
# Funzione 8 — registro
# --------------------------------------------------------------------------- #
def cmd_registro(args) -> int:
    doc = carica_documento(args.md)
    campi = doc.intestazione()
    t21 = doc.testo_sezione("2.1")

    def voce(etichetta: str) -> str:
        m = re.search(rf"[-*]\s*\**{etichetta}\**\s*[:—-]\s*(.+?)(?=\n[-*]\s|\n\n|\Z)", t21, re.I | re.S)
        return pulisci_md(re.sub(r"\s+", " ", m.group(1))) if m else "[da compilare]"

    finalita = voce("Finalit[àa]")
    titolare = voce("Titolare") if voce("Titolare") != "[da compilare]" else campi.get("Titolare del trattamento", "[da compilare]")
    responsabili = voce("Responsabili ex art\\. 28[^:]*")
    dati_rows, destinatari, durate, interessati = [], [], [], []
    for tab in doc.tabelle("2.2"):
        if tab["intestazione"] and "conservazione" in norm(" ".join(tab["intestazione"])):
            for r in tab["righe"]:
                if len(r) >= 5:
                    dati_rows.append([pulisci_md(c) for c in r[:5]])
                    interessati.append(pulisci_md(r[1]))
                    destinatari.append(pulisci_md(r[2]))
                    durate.append(f"{pulisci_md(r[0])}: {pulisci_md(r[3])}")
    trasferimenti = "[da compilare]"
    for tab in doc.tabelle("3.2"):
        for r in tab["righe"]:
            if r and "extra" in norm(r[0]) and len(r) >= 2:
                trasferimenti = pulisci_md(r[1])
    misure = []
    for sez in ("4.1", "4.2", "4.3"):
        for tab in doc.tabelle(sez):
            for r in tab["righe"]:
                if len(r) >= 2 and r[1] and not re.search(r"assente|non presente|non attuat|no\b", norm(r[1])[:25]):
                    misure.append(f"{pulisci_md(r[0])}: {pulisci_md(r[1])[:120]}")
    nome = campi.get("Trattamento valutato", doc.titolo())
    data = oggi(args).strftime("%d/%m/%Y")
    righe = [
        f"# Estratto del registro dei trattamenti (art. 30, par. 1 GDPR) — {nome[:80]}",
        f"**Fonte:** DPIA «{doc.titolo()[:80]}» ({Path(args.md).name}) | **Generato il:** {data} | "
        f"**Classificazione:** {campi.get('Classificazione', 'USO INTERNO')}",
        "",
        "| Campo (art. 30, par. 1) | Contenuto |", "|---|---|",
        f"| a) Titolare, contatti, DPO | {titolare}; DPO: {campi.get('DPO (se designato)', '[da compilare]')} |",
        f"| b) Finalità del trattamento | {finalita} |",
        f"| c) Categorie di interessati | {'; '.join(sorted(set(x for x in interessati if x))) or '[da compilare]'} |",
        f"| c) Categorie di dati personali | {'; '.join(r[0] for r in dati_rows) or '[da compilare]'} |",
        f"| d) Categorie di destinatari | {'; '.join(sorted(set(x for x in destinatari if x))) or '[da compilare]'} |",
        f"| e) Trasferimenti verso paesi terzi o organizzazioni internazionali | {trasferimenti} |",
        f"| f) Termini ultimi per la cancellazione | {'; '.join(durate) or '[da compilare]'} |",
        f"| g) Descrizione generale delle misure di sicurezza (art. 32) | {'; '.join(misure[:12]) or '[da compilare]'}"
        f"{' (elenco abbreviato: v. sezione 4 della DPIA)' if len(misure) > 12 else ''} |",
        f"| Responsabili del trattamento (art. 28) | {responsabili} |",
        f"| Riferimento alla DPIA | {Path(args.md).name}, versione {campi.get('Versione del documento', '')}, del {campi.get('Data', '')} |",
        "",
        "*Estratto derivato dalla DPIA: va riportato nel registro "
        "del titolare (o del responsabile, art. 30, par. 2) e tenuto aggiornato con la DPIA.*",
    ]
    if dati_rows:
        righe += ["", "## Dettaglio delle categorie di dati", "",
                  "| Categoria di dati | Interessati | Destinatari | Durata di conservazione | Giustificazione |", "|---|---|---|---|---|"]
        righe += ["| " + " | ".join(r) + " |" for r in dati_rows]
    dest = Path(args.out) if args.out else Path(args.md).with_name(f"REGISTRO_{Path(args.md).stem.replace('DPIA_', '')}.md")
    scrivi(dest, "\n".join(righe) + "\n", crlf=args.crlf)
    print(f"[ok] Estratto per il registro: {dest} ({len(dati_rows)} categorie di dati, {len(misure)} misure)")
    return 0


# --------------------------------------------------------------------------- #
# Funzione 9 — scadenzario
# --------------------------------------------------------------------------- #
MESI_IT = {"gennaio": 1, "febbraio": 2, "marzo": 3, "aprile": 4, "maggio": 5, "giugno": 6, "luglio": 7,
           "agosto": 8, "settembre": 9, "ottobre": 10, "novembre": 11, "dicembre": 12}


def interpreta_termine(testo: str, base: dt.date) -> Tuple[Optional[dt.date], str]:
    """Data assoluta dal termine del piano; ritorna (data, modo)."""
    t = pulisci_md(testo)
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", t)
    if m:
        try:
            return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))), "data esplicita"
        except ValueError:
            pass
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", t)
    if m:
        try:
            return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))), "data esplicita"
        except ValueError:
            pass
    m = re.search(r"\b(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)\s+(\d{4})", t, re.I)
    if m:
        mese = MESI_IT[m.group(1).lower()]
        anno = int(m.group(2))
        ultimo = (dt.date(anno + (mese == 12), (mese % 12) + 1, 1) - dt.timedelta(days=1))
        return ultimo, "mese indicato (fine mese)"
    m = re.search(r"(\d+)\s*(giorn|settiman|mes|ann)", t, re.I)
    if m:
        n = int(m.group(1))
        u = m.group(2).lower()
        giorni = n if u.startswith("giorn") else n * 7 if u.startswith("settiman") else n * 30 if u.startswith("mes") else n * 365
        return base + dt.timedelta(days=giorni), f"relativo alla data del documento (+{giorni} giorni)"
    if re.search(r"trimestre", t, re.I):
        return base + dt.timedelta(days=90), "trimestre (+90 giorni)"
    if re.search(r"prima dell'avvio|prima dell'inizio|prima dell'attivazione", t, re.I):
        return None, "prima dell'avvio (data non determinabile)"
    return None, "non interpretabile"


def cmd_scadenzario(args) -> int:
    doc = carica_documento(args.md)
    campi = doc.intestazione()
    base = None
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", campi.get("Data", ""))
    if m:
        base = dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    base = base or oggi(args)
    riferimento = oggi(args)
    righe = []
    for tab in doc.tabelle("6.1"):
        for r in tab["righe"]:
            if len(r) < 6 or not r[0]:
                continue
            data, modo = interpreta_termine(r[2], base)
            avanz = pulisci_md(r[5])
            stato = "completata" if norm(avanz).startswith("completat") else (
                "SCADUTA" if data and data < riferimento else "in programma")
            righe.append({
                "misura": pulisci_md(r[0]), "responsabile": pulisci_md(r[1]), "termine_testo": pulisci_md(r[2]),
                "termine_data": data.isoformat() if data else "", "interpretazione": modo,
                "difficolta": pulisci_md(r[3]), "costo": pulisci_md(r[4]), "avanzamento": avanz, "stato": stato,
            })
    if not righe:
        print("[avviso] Nessuna misura trovata nella tabella 6.1.")
        return 1
    righe.sort(key=lambda x: (x["termine_data"] == "", x["termine_data"]))
    stem = Path(args.md).stem.replace("DPIA_", "")
    out_dir = Path(args.out) if args.out else Path(args.md).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"SCADENZARIO_{stem}.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(righe)
    ics_path = out_dir / f"SCADENZARIO_{stem}.ics"
    ics = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//dpia-it//dpia_tool {VERSIONE}//IT", "CALSCALE:GREGORIAN"]
    marca = dt.datetime.combine(riferimento, dt.time(8, 0)).strftime("%Y%m%dT%H%M%S")
    for k, r in enumerate(righe):
        if not r["termine_data"]:
            continue
        d = dt.date.fromisoformat(r["termine_data"])
        uid = hashlib.sha1(f"{stem}{k}{r['misura']}".encode("utf-8")).hexdigest()[:20]
        ics += ["BEGIN:VEVENT", f"UID:{uid}@dpia-it", f"DTSTAMP:{marca}",
                f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}",
                f"DTEND;VALUE=DATE:{(d + dt.timedelta(days=1)).strftime('%Y%m%d')}",
                "SUMMARY:" + _ics_escape(f"DPIA {stem} — {r['misura'][:70]}"),
                "DESCRIPTION:" + _ics_escape(f"Responsabile: {r['responsabile']}. Termine: {r['termine_text'] if 'termine_text' in r else r['termine_testo']}. "
                                             f"Difficoltà {r['difficolta']}; costo {r['costo']}. Avanzamento: {r['avanzamento']}."),
                "BEGIN:VALARM", "TRIGGER:-P7D", "ACTION:DISPLAY", "DESCRIPTION:Scadenza piano d'azione DPIA fra 7 giorni", "END:VALARM",
                "END:VEVENT"]
    ics.append("END:VCALENDAR")
    ics_path.write_text("\r\n".join(ics) + "\r\n", encoding="utf-8", newline="")
    scadute = [r for r in righe if r["stato"] == "SCADUTA"]
    senza_data = [r for r in righe if not r["termine_data"]]
    print(f"== scadenzario: {len(righe)} misure; {len(scadute)} scadute al {riferimento.isoformat()}; "
          f"{len(senza_data)} senza data determinabile; data base del documento {base.isoformat()}")
    print(f"{'Termine':<12}{'Stato':<13}{'Responsabile':<28}Misura")
    for r in righe:
        print(f"{r['termine_data'] or '—':<12}{r['stato']:<13}{r['responsabile'][:26]:<28}{r['misura'][:60]}")
    print(f"[ok] CSV: {csv_path}\n[ok] ICS: {ics_path}")
    if args.json:
        Path(args.json).write_text(json.dumps({"misure": righe, "scadute": len(scadute), "senza_data": len(senza_data)},
                                              ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if scadute else 0


def _ics_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


# --------------------------------------------------------------------------- #
# Funzione 10 — confronta
# --------------------------------------------------------------------------- #
def cmd_confronta(args) -> int:
    a = carica_documento(args.vecchia)
    b = carica_documento(args.nuova)
    righe = [f"# Confronto fra versioni della DPIA — riesame ex art. 35, par. 11 GDPR",
             f"**Versione precedente:** {Path(args.vecchia).name} ({a.intestazione().get('Versione del documento', '?')}, {a.intestazione().get('Data', '?')})  ",
             f"**Versione nuova:** {Path(args.nuova).name} ({b.intestazione().get('Versione del documento', '?')}, {b.intestazione().get('Data', '?')})  ",
             f"**Generato il:** {oggi(args).isoformat()}", ""]
    # intestazione
    ia, ib = a.intestazione(), b.intestazione()
    diff_int = [(k, ia.get(k, ""), ib.get(k, "")) for k in sorted(set(ia) | set(ib)) if ia.get(k, "") != ib.get(k, "")]
    righe += ["## Intestazione", ""]
    if diff_int:
        righe += ["| Campo | Prima | Dopo |", "|---|---|---|"] + [f"| {k} | {x[:80]} | {y[:80]} |" for k, x, y in diff_int]
    else:
        righe.append("Nessuna variazione.")
    # sezioni
    righe += ["", "## Sezioni", "", "| Sezione | Esito | Variazione (parole) | Somiglianza |", "|---|---|---|---|"]
    chiavi = sorted(set(a.sezioni) | set(b.sezioni), key=lambda k: (not k[0].isdigit(), k))
    modificate = aggiunte = rimosse = invariate = 0
    for k in chiavi:
        if not (k[0].isdigit() or k == "ALLEGATI" or len(k) == 1):
            continue
        ta, tb = a.testo_sezione(k) if a.ha(k) else None, b.testo_sezione(k) if b.ha(k) else None
        n_a = len(re.findall(r"\w+", ta or ""))
        n_b = len(re.findall(r"\w+", tb or ""))
        if ta is None:
            righe.append(f"| {k} | AGGIUNTA | +{n_b} | — |")
            aggiunte += 1
        elif tb is None:
            righe.append(f"| {k} | RIMOSSA | −{n_a} | — |")
            rimosse += 1
        else:
            na, nb = norm(ta), norm(tb)
            if na == nb:
                invariate += 1
                continue
            s = difflib.SequenceMatcher(None, na, nb).ratio()
            righe.append(f"| {k} | MODIFICATA | {n_b - n_a:+d} | {s:.0%} |")
            modificate += 1
    righe.append(f"\nSezioni invariate: {invariate}; modificate: {modificate}; aggiunte: {aggiunte}; rimosse: {rimosse}.")
    # rischi
    ra, rb = {r["nome"]: r for r in estrai_rischi(a)}, {r["nome"]: r for r in estrai_rischi(b)}
    righe += ["", "## Rischi (gravità/probabilità iniziali → residue)", "", "| Rischio | Prima | Dopo | Variazione |", "|---|---|---|---|"]
    var_rischi = 0
    for n in NOMI_RISCHI:
        x, y = ra[n], rb[n]
        fx = f"G{x.get('g')}/P{x.get('p')} → G{x.get('g_res')}/P{x.get('p_res')}"
        fy = f"G{y.get('g')}/P{y.get('p')} → G{y.get('g_res')}/P{y.get('p_res')}"
        cambiato = fx != fy
        var_rischi += cambiato
        righe.append(f"| {n} | {fx} | {fy} | {'variato' if cambiato else 'invariato'} |")
    # piano d'azione
    def misure(d: Documento) -> Dict[str, List[str]]:
        out = {}
        for tab in d.tabelle("6.1"):
            for r in tab["righe"]:
                if r and r[0]:
                    out[norm(pulisci_md(r[0]))[:80]] = [pulisci_md(c) for c in r]
        return out
    ma, mb = misure(a), misure(b)
    nuove = [mb[k][0] for k in mb if k not in ma]
    tolte = [ma[k][0] for k in ma if k not in mb]
    cambiate = [mb[k][0] for k in mb if k in ma and mb[k] != ma[k]]
    righe += ["", "## Piano d'azione (6.1)", "",
              f"Misure nel piano: {len(ma)} → {len(mb)}. Nuove: {len(nuove)}; rimosse: {len(tolte)}; modificate: {len(cambiate)}."]
    for et, lista in (("Nuove", nuove), ("Rimosse", tolte), ("Modificate", cambiate)):
        if lista:
            righe += [f"\n**{et}:**"] + [f"- {m[:120]}" for m in lista]
    # esiti
    ea, eb = esito_triage_dichiarato(a), esito_triage_dichiarato(b)
    righe += ["", "## Esiti", "", f"- Triage: {ea} → {eb} ({'variato' if ea != eb else 'invariato'})"]
    for k, et in (("6.4", "Decisione del titolare"), ("5.4", "Verifica art. 36")):
        va, vb = norm(a.testo_sezione(k)), norm(b.testo_sezione(k))
        righe.append(f"- {et}: {'variata' if va != vb else 'invariata'}")
    righe += ["", "## Giudizio di rilevanza per il riesame", ""]
    if var_rischi or ea != eb or nuove or tolte:
        righe.append("Le variazioni toccano rischi, triage o piano d'azione: il riesame è **sostanziale** e la DPIA "
                     "aggiornata va nuovamente sottoposta al parere del DPO e alla decisione del titolare (art. 35, par. 2 e 11).")
    elif modificate:
        righe.append("Le variazioni sono testuali e non toccano rischi, triage o piano: riesame **formale**; "
                     "verificare comunque che la data e la versione dell'intestazione siano aggiornate.")
    else:
        righe.append("Nessuna variazione di contenuto rilevata.")
    dest = Path(args.out) if args.out else Path(args.nuova).with_name(f"CONFRONTO_{Path(args.vecchia).stem}_vs_{Path(args.nuova).stem}.md")
    scrivi(dest, "\n".join(righe) + "\n", crlf=args.crlf)
    print("\n".join(righe))
    print(f"\n[ok] Confronto salvato: {dest}")
    return 0


# --------------------------------------------------------------------------- #
# Funzione 11 — log-compliance (profilo "Ufficio IT")
# --------------------------------------------------------------------------- #
CATEGORIE_LOG = ("ads", "posta", "navigazione", "videosorveglianza", "dossier-sanitario", "perimetro",
                 "nis2", "traffico-fornitore", "applicativo", "sistema", "rete", "altro")


def durata_giorni(testo: str) -> Tuple[Optional[int], str]:
    t = norm(pulisci_md(testo))
    if not t or re.fullmatch(r"\[[^\]]*\]", t):
        return None, "assente"
    if re.search(r"indefinit|illimitat|per sempre|non definit|nessun limite|permanent", t):
        return None, "indefinita"
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(ore|ora|h\b|giorn|gg|settiman|mes|ann)", t)
    if m:
        n = float(m.group(1).replace(",", "."))
        u = m.group(2)
        if u.startswith(("ore", "ora", "h")):
            return max(1, int(round(n / 24))) if n > 24 else 1, "ore convertite in giorni (≤24h = 1)"
        if u.startswith(("giorn", "gg")):
            return int(n), "giorni"
        if u.startswith("settiman"):
            return int(n * 7), "settimane ×7"
        if u.startswith("mes"):
            return int(n * 30), "mesi ×30"
        return int(n * 365), "anni ×365"
    m = re.search(r"\d+", t)
    if m:
        return int(m.group(0)), "numero interpretato come giorni"
    return None, "non interpretabile"


def valuta_log(riga: Dict) -> Dict:
    """Applica le regole della sezione D di references/06 a una riga dell'inventario."""
    cat = norm(riga.get("categoria", "")).replace(" ", "-")
    giorni, modo = durata_giorni(riga.get("durata", ""))
    controllo = si_no(riga.get("controllo", "")) is True
    strumento_lavoro = si_no(riga.get("strumento_lavoro", "")) is True
    gar = norm(riga.get("garanzie", ""))
    ha_garanzie = bool(re.search(r"accordo|autorizzazion", gar))
    base_norma = norm(riga.get("base", ""))
    esito, rif, azione = "NON VALUTABILE", "", ""
    accordo = False

    def set_(e, r, a):
        nonlocal esito, rif, azione
        esito, rif, azione = e, r, a

    if cat not in CATEGORIE_LOG:
        set_("NON VALUTABILE", "—", f"Categoria «{riga.get('categoria', '')}» non ammessa: usare una fra {', '.join(CATEGORIE_LOG)}")
        return _esito_log(riga, esito, rif, azione, giorni, modo, accordo)
    if cat == "ads":
        if giorni is None:
            set_("DIFFORME", "B1 provv. 27.11.2008, punto 2 lett. f)", "Fissare una durata non inferiore a 6 mesi (180 giorni) e documentarla")
        elif giorni < 180:
            set_("DIFFORME", "B1 provv. 27.11.2008, punto 2 lett. f)", f"Durata {giorni} giorni sotto il minimo di 6 mesi: portare ad almeno 180 giorni")
        else:
            set_("CONFORME", "B1 provv. 27.11.2008, punto 2 lett. e)", "Verificare completezza, inalterabilità e verifica annuale dell'operato (lett. e)")
    elif cat == "posta":
        if giorni is None and modo == "indefinita":
            set_("DIFFORME", "B2 provv. 6.6.2024 n. 364; art. 5.1.e GDPR", "Durata indefinita: fissare un termine (orientativo ≤ 21 giorni) o acquisire le garanzie art. 4, c. 1")
            accordo = True
        elif giorni is None:
            set_("NON VALUTABILE", "B2 provv. 6.6.2024 n. 364", "Indicare la durata in giorni")
        elif giorni <= 21:
            set_("CONFORME", "B2 provv. 6.6.2024 n. 364, par. 3", "Mantenere entro 21 giorni; informativa ex art. 4, c. 3")
        elif ha_garanzie:
            set_("CONFORME CON CONDIZIONI", "B2 provv. 6.6.2024 n. 364; B4 art. 4, c. 1, l. 300/1970", f"Durata {giorni} giorni oltre il limite orientativo: coperta da {gar}; documentare le condizioni tecniche (accountability)")
        else:
            set_("DIFFORME", "B2 provv. 6.6.2024 n. 364; B10 provv. Garante 12.12.2024 n. 771, 29.4.2025 n. 243, 9.10.2025 n. 613", f"Durata {giorni} giorni > 21 senza accordo sindacale né autorizzazione: ridurre o attivare le garanzie art. 4, c. 1")
            accordo = True
    elif cat == "navigazione":
        aggregato = re.search(r"aggregat|anonim|collettiv", norm(riga.get("contenuto", "") + " " + riga.get("finalita", "")))
        if aggregato:
            set_("CONFORME", "B3 Linee guida 1.3.2007, par. 5.2 lett. a)", "Log aggregati/anonimi: mantenere l'impossibilità di identificazione immediata")
        elif giorni is None:
            set_("DIFFORME" if modo == "indefinita" else "NON VALUTABILE", "B3 Linee guida 1.3.2007, par. 6.2", "Fissare una durata predeterminata e motivata; cancellazione automatica (rotazione dei log)")
            accordo = modo == "indefinita" and not ha_garanzie
        elif giorni <= 21:
            set_("CONFORME CON CONDIZIONI", "B3 Linee guida 1.3.2007, par. 6.1-6.2; documento di indirizzo 6.6.2024 per analogia", "Graduazione dei controlli (prima aggregati); disciplinare interno; informativa")
        elif ha_garanzie:
            set_("CONFORME CON CONDIZIONI", "B3 Linee guida 1.3.2007; B4 art. 4, c. 1, l. 300/1970", f"Durata {giorni} giorni coperta da {gar}: documentare la finalità specifica e la graduazione dei controlli")
        else:
            set_("DIFFORME", "B3 Linee guida 1.3.2007, par. 6.2; B10 provv. Garante 29.4.2025 n. 243 e 9.10.2025 n. 613", f"Log individuali conservati {giorni} giorni senza garanzie art. 4: ridurre, aggregare o attivare accordo/autorizzazione")
            accordo = True
    elif cat == "videosorveglianza":
        if giorni is None:
            set_("DIFFORME" if modo == "indefinita" else "NON VALUTABILE", "B9 provv. 8.4.2010, par. 3.4", "Fissare la durata: di regola 24 ore; oltre 72 ore con argomentazione rafforzata")
        elif giorni <= 1:
            set_("CONFORME", "B9 provv. 8.4.2010, par. 3.4", "Nessuna azione; verificare cancellazione automatica")
        elif giorni <= 3:
            set_("CONFORME CON CONDIZIONI", "B9 FAQ Garante 2020 n. 5; Linee guida EDPB 3/2019, par. 121", "Motivare la conservazione oltre le 24 ore (festività, chiusure, rischiosità)")
        elif giorni <= 7:
            if re.search(r"sicurezza urbana|d\.?l\.? 11/2009|comun", base_norma):
                set_("CONFORME CON CONDIZIONI", "B9 provv. 8.4.2010; art. 6, c. 8, D.L. 11/2009", "Sette giorni ammessi per la sicurezza urbana comunale: richiamare la norma nell'informativa e nella DPIA")
            else:
                set_("CONFORME CON CONDIZIONI", "B9 provv. 8.4.2010, par. 3.4; FAQ 2020 n. 5", f"Durata {giorni} giorni: argomentazione rafforzata su legittimità e necessità (soprattutto oltre 72 ore)")
        else:
            if base_norma and not re.fullmatch(r"\[[^\]]*\]", base_norma):
                set_("CONFORME CON CONDIZIONI", "B9 provv. 8.4.2010, par. 3.4; norma indicata nella colonna Base", f"Durata {giorni} giorni oltre la settimana: ammessa solo in forza della norma specifica indicata («{riga.get('base', '')[:40]}»), da verificare")
            else:
                set_("DIFFORME", "B9 provv. 8.4.2010, par. 3.4; FAQ 2020 n. 5", f"Durata {giorni} giorni oltre la settimana senza norma specifica: ridurre a ≤ 7 giorni (di regola 24-72 ore)")
    elif cat == "dossier-sanitario":
        if giorni is None or giorni < 730:
            set_("DIFFORME", "B12 Linee guida dossier sanitario 2015, all. A, par. 7 lett. b)", f"Durata {giorni if giorni is not None else 'assente'}: il minimo è 24 mesi (730 giorni)")
        else:
            set_("CONFORME", "B12 Linee guida dossier sanitario 2015", "Verificare i campi minimi del log (incaricato, data/ora, postazione, paziente, operazione) e l'audit log")
    elif cat == "perimetro":
        if giorni is None or giorni < 730:
            set_("DIFFORME", "B11 D.P.C.M. 81/2021, all. B, misura 3.6.1", f"Durata {giorni if giorni is not None else 'assente'}: il minimo è 24 mesi (730 giorni)")
        else:
            set_("CONFORME", "B11 D.P.C.M. 81/2021, all. B", "Mantenere la conservazione sicura e centralizzata e il documento di dettaglio sulle politiche dei log")
    elif cat == "nis2":
        if giorni is None:
            set_("DIFFORME", "B8 determinazione ACN 164179/2025, PR.PS-04", "Definire e documentare la tempistica di conservazione in base alla valutazione del rischio (ID.RA-05)")
        else:
            set_("CONFORME CON CONDIZIONI", "B8 determinazione ACN 164179/2025, PR.PS-04", f"Durata {giorni} giorni definita: documentare il legame con la valutazione del rischio e le procedure")
    elif cat == "traffico-fornitore":
        tipo = norm(riga.get("contenuto", "") + " " + riga.get("servizio", ""))
        if not re.search(r"fornitor|operator|telco|comunicazion", norm(riga.get("servizio", "") + " " + base_norma)):
            set_("NON VALUTABILE", "B6 art. 132 Codice", "Categoria riservata ai fornitori di servizi di comunicazione elettronica accessibili al pubblico: non applicabile a un datore di lavoro")
        else:
            atteso = 730 if "telefon" in tipo else 30 if "senza risposta" in tipo else 365
            if giorni == atteso:
                set_("CONFORME", "B6 art. 132 Codice", "Verificare l'eventuale estensione a 72 mesi ex art. 24 l. 167/2017 per i reati ivi previsti")
            else:
                set_("DIFFORME", "B6 art. 132 Codice", f"Durata {giorni} giorni; attesa {atteso} giorni per questo tipo di traffico")
    else:  # applicativo, sistema, rete, altro
        if giorni is None and modo == "indefinita":
            set_("DIFFORME", "art. 5, par. 1, lett. e) GDPR (limitazione della conservazione)", "Durata indefinita: fissare una durata finita e motivata, con cancellazione automatica")
        elif giorni is None:
            set_("NON VALUTABILE", "art. 5, par. 1, lett. e) GDPR", "Indicare la durata in giorni")
        else:
            set_("CONFORME CON CONDIZIONI", "art. 5, par. 1, lett. e) GDPR (limitazione della conservazione)", f"Durata {giorni} giorni: motivarla nella tabella dei dati (sezione 2.2)")
    # regola trasversale sull'art. 4
    if controllo and not strumento_lavoro and not ha_garanzie and cat not in ("traffico-fornitore",):
        if esito != "DIFFORME":
            esito = "DIFFORME"
        rif = (rif + "; " if rif else "") + "B4 art. 4, c. 1, l. 300/1970; B5 art. 114 Codice"
        azione = (azione + ". " if azione else "") + "Possibilità di controllo a distanza senza accordo sindacale né autorizzazione ITL: attivare le garanzie dell'art. 4, c. 1 (proposta di accordo generata)"
        accordo = True
    elif controllo and strumento_lavoro and not ha_garanzie:
        if esito == "CONFORME":
            esito = "CONFORME CON CONDIZIONI"
        rif = (rif + "; " if rif else "") + "B4 art. 4, c. 2-3"
        azione = (azione + ". " if azione else "") + "Strumento di lavoro (c. 2): lecito senza accordo, ma con informativa ex c. 3 e conservazione limitata al necessario tecnico"
    return _esito_log(riga, esito, rif, azione, giorni, modo, accordo)


def _esito_log(riga, esito, rif, azione, giorni, modo, accordo) -> Dict:
    return {"servizio": riga.get("servizio", ""), "categoria": riga.get("categoria", ""),
            "durata_giorni": giorni, "interpretazione_durata": modo, "esito": esito,
            "riferimento": rif, "azione": azione, "richiede_accordo_art4": accordo}


def leggi_inventario(percorso: Path) -> List[Dict]:
    """Legge l'inventario da CSV (;) o dalla prima tabella Markdown con colonna «Servizio»."""
    testo = leggi(percorso)
    righe = []
    if percorso.suffix.lower() == ".csv":
        rd = csv.DictReader(testo.splitlines(), delimiter=";")
        for r in rd:
            righe.append({norm(k): (v or "").strip() for k, v in r.items()})
    else:
        tabelle = []
        blocco, inizio = [], 0
        for i, r in enumerate(testo.split("\n") + [""]):
            if r.lstrip().startswith("|"):
                if not blocco:
                    inizio = i
                blocco.append(r)
            elif blocco:
                tabelle.append(Documento._parsa_tabella(blocco, inizio))
                blocco = []
        for tab in tabelle:
            if tab["intestazione"] and norm(tab["intestazione"][0]).startswith("servizio"):
                chiavi = [norm(c) for c in tab["intestazione"]]
                for r in tab["righe"]:
                    if len(r) >= 5 and r[0] and not re.fullmatch(r"\[[^\]]*\]", r[0]):
                        righe.append({chiavi[i]: r[i] for i in range(min(len(chiavi), len(r)))})
                break
    mappa = {"servizio": "servizio", "categoria": "categoria", "contenuto": "contenuto", "finalita": "finalita",
             "durata": "durata", "controllo": "controllo", "strumento": "strumento_lavoro", "garanzie": "garanzie",
             "base": "base", "accesso": "accesso"}
    out = []
    for r in righe:
        voce = {}
        for k, v in r.items():
            for prefisso, nome in mappa.items():
                if k.startswith(prefisso):
                    voce[nome] = v
        out.append(voce)
    return out


def cmd_log_compliance(args) -> int:
    inv = leggi_inventario(Path(args.inventario))
    if not inv:
        sys.exit("Errore: nessuna riga di inventario trovata (tabella con prima colonna «Servizio» o CSV con ';').")
    esiti = [valuta_log(r) for r in inv]
    conteggio = {}
    for e_ in esiti:
        conteggio[e_["esito"]] = conteggio.get(e_["esito"], 0) + 1
    print(f"== log-compliance: {len(esiti)} servizi — " + ", ".join(f"{k}: {v}" for k, v in sorted(conteggio.items())))
    print("(convenzioni: 1 mese = 30 giorni, 1 anno = 365 giorni; riferimenti B1-B12 in references/06)")
    print(f"{'Servizio':<34}{'Cat.':<18}{'Giorni':>6}  {'Esito':<24}Riferimento / azione")
    for e_ in esiti:
        g = e_["durata_giorni"] if e_["durata_giorni"] is not None else "—"
        print(f"{e_['servizio'][:32]:<34}{e_['categoria'][:16]:<18}{str(g):>6}  {e_['esito']:<24}{e_['riferimento'][:60]}")
        if e_["azione"]:
            print(f"{'':<84}→ {e_['azione'][:150]}")
    servizi_accordo = [e_ for e_ in esiti if e_["richiede_accordo_art4"]]
    def senza_codici(s: str) -> str:  # nel documento restano gli estremi, non i codici interni B1-B12
        return re.sub(r"\bB\d{1,2}\s+", "", s)
    righe_md = ["**Esito della verifica di conformità della conservazione dei log** "
                f"(verifica del {oggi(args).strftime('%d/%m/%Y')}; convenzioni: 1 mese = 30 giorni, 1 anno = 365 giorni)", "",
                "| Servizio | Categoria | Durata (giorni) | Esito | Riferimento | Azione richiesta |", "|---|---|---|---|---|---|"]
    for e_ in esiti:
        g = e_["durata_giorni"] if e_["durata_giorni"] is not None else "—"
        righe_md.append(f"| {e_['servizio']} | {e_['categoria']} | {g} | **{e_['esito']}** | {senza_codici(e_['riferimento'])} | {senza_codici(e_['azione']).replace('(proposta di accordo generata)', '(bozza di accordo predisposta)')} |")
    righe_md += ["", f"**Servizi che richiedono le garanzie dell'art. 4, comma 1, l. 300/1970:** "
                 + (", ".join(s["servizio"] for s in servizi_accordo) if servizi_accordo else "nessuno") + "."]
    if conteggio.get("DIFFORME"):
        righe_md += ["", "Gli esiti DIFFORME sono superati dalle misure del piano d'azione indicate nella sezione 6.1: "
                     "[per ciascun servizio difforme, indicare la misura corrispondente]."]
    out_dir = Path(args.out) if args.out else Path(args.inventario).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    esito_path = out_dir / "ESITO_log-compliance.md"
    scrivi(esito_path, "\n".join(righe_md) + "\n", crlf=args.crlf)
    print(f"[ok] Esito in Markdown: {esito_path}")
    if servizi_accordo:
        tpl = RADICE_SKILL / "templates" / "accordo-sindacale-art4.md"
        if tpl.exists():
            t = leggi(tpl)
            righe_tab = []
            for s in servizi_accordo:
                r = next((x for x in inv if x.get("servizio") == s["servizio"]), {})
                righe_tab.append(f"| {s['servizio']} | {r.get('contenuto', '[contenuto del log]')} | {r.get('finalita', '[finalità]')} | "
                                 f"{r.get('durata', '[giorni]')} (da negoziare) | [motivazione tecnica] |")
            t = t.replace("| [servizio dall'inventario, Allegato D della DPIA] | [contenuto del log] | [finalità] | [giorni] | [perché proprio quella durata] |",
                          "\n".join(righe_tab))
            t = t.replace("| Datore di lavoro | [denominazione, sede] |", f"| Datore di lavoro | {args.datore or '[denominazione, sede]'} |")
            t = t.replace("[gg/mm/aaaa, luogo]", f"{oggi(args).strftime('%d/%m/%Y')}, [luogo]")
            acc_path = out_dir / "BOZZA_accordo-sindacale-art4.md"
            scrivi(acc_path, t, crlf=args.crlf)
            print(f"[ok] Bozza di accordo sindacale ex art. 4, c. 1, l. 300/1970 per {len(servizi_accordo)} servizi: {acc_path}")
    if args.json:
        Path(args.json).write_text(json.dumps({"esiti": esiti, "conteggio": conteggio}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if conteggio.get("DIFFORME") else 0


# --------------------------------------------------------------------------- #
# Modalità C — relazione specialistica: capitoli, metrica, rischi, copertura
# (riferimenti: references/08_matrice-copertura.md, references/09_metriche-rischio.md)
# --------------------------------------------------------------------------- #
RE_PARTE = re.compile(r"^Parte\s+([IVXLC]+)\b", re.I)
CAMPO_METRICA = "Metrica del rischio"
STATI_COPERTURA = ("coperto", "parziale", "assente", "non applicabile")
MATRICE_IDS = [f"C{i:02d}" for i in range(1, 46)]
# classi di ripiego se references/08 non è leggibile (fonte di verità: il file)
_CLASSI_RIPIEGO = {"C09": "C", "C10": "C", "C15": "R", "C21": "C", "C22": "C", "C23": "C", "C25": "C",
                   "C26": "C", "C27": "R", "C37": "R", "C38": "C", "C43": "R", "C44": "R", "C45": "R"}
# mappa dei contenuti sulle sezioni del template della Modalità A (copertura --da-template)
MAPPA_TEMPLATE_A = {
    "C01": ["Intestazione", "2.1"], "C02": ["1.1", "1.2", "1.3"], "C03": ["2.1"], "C04": ["2.2"],
    "C05": ["2.2"], "C06": ["2.2"], "C07": ["2.2"], "C08": ["2.2"], "C09": ["2.1"], "C10": ["2.1"],
    "C11": ["3.1"], "C12": ["3.1"], "C13": ["3.1"], "C14": ["3.1"], "C15": ["3.1"], "C16": ["3.1"],
    "C17": ["3.2"], "C18": ["3.2"], "C19": ["3.2"], "C20": ["3.2"], "C21": ["3.1"], "C22": ["3.2"],
    "C23": ["3.2"], "C24": ["5.4"], "C25": ["3.2"], "C26": ["3.2"], "C27": ["4.1"], "C28": ["5.1"],
    "C29": ["5.1"], "C30": ["5.1"], "C31": ["5.1"], "C32": ["5.1"], "C33": ["5.2", "5.4"],
    "C34": ["4.1", "4.2", "4.3"], "C35": ["6.1"], "C36": ["5.2"], "C37": ["4.3"], "C38": ["6.2"],
    "C39": ["6.3"], "C40": ["6.4"], "C41": ["6.5"], "C42": ["Intestazione"], "C43": ["0"],
    "C44": ["0"], "C45": ["6.4"],
}


def e_relazione(doc: Documento) -> bool:
    """Una DPIA in Modalità C ha la mappa di copertura o il campo «Metrica del rischio»
    e non la struttura numerata del template CNIL (5.1 + 6.4)."""
    if re.search(r"^#{1,4}\s+.*Mappa di copertura", doc.testo, re.M | re.I):
        return True
    campi = doc.intestazione()
    return CAMPO_METRICA in campi and not (doc.ha("5.1") and doc.ha("6.4"))


class Relazione:
    """Indice dei capitoli di una relazione con chiavi «II.7», «3.2» o «"Titolo"»."""

    def __init__(self, doc: Documento):
        self.doc = doc
        self.capitoli: Dict[str, Dict] = {}   # chiave → {titolo, inizio, fine, fine_propria, livello, parte}
        self.ordine: List[str] = []
        self.alias: Dict[str, str] = {}       # '"titolo"' → chiave numerica
        self._indicizza()

    def _indicizza(self) -> None:
        righe = self.doc.righe
        teste = []   # (chiave, titolo, riga, livello, parte, e_capitolo)
        parte = None
        for i, r in enumerate(righe):
            m = re.match(r"^(#{1,4})\s+(.*)$", r)
            if not m:
                continue
            liv = len(m.group(1))
            titolo = pulisci_md(m.group(2).strip())
            if liv == 1:
                mp = RE_PARTE.match(titolo)
                parte = mp.group(1).upper() if mp else None
                teste.append(("#" + titolo, titolo, i, 1, parte, False))
                continue
            n = re.match(r"^(\d+(?:\.\d+)*)[.)]?\s+(.*)$", titolo)
            if n:
                chiave = (parte + "." if parte else "") + n.group(1)
                teste.append((chiave, titolo, i, liv, parte, True))
                self.alias['"' + n.group(2).strip() + '"'] = chiave
            else:
                teste.append(('"' + titolo + '"', titolo, i, liv, parte, True))
        for k, (chiave, titolo, inizio, liv, pt, cap) in enumerate(teste):
            if not cap:
                continue
            fine = len(righe)
            fine_propria = teste[k + 1][2] if k + 1 < len(teste) else len(righe)
            for j in range(k + 1, len(teste)):
                if teste[j][3] <= liv:
                    fine = teste[j][2]
                    break
            if chiave in self.capitoli:
                continue
            self.capitoli[chiave] = {"titolo": titolo, "inizio": inizio, "fine": fine,
                                     "fine_propria": fine_propria, "livello": liv, "parte": pt}
            self.ordine.append(chiave)

    def risolvi(self, riferimento: str) -> Optional[str]:
        r = riferimento.strip()
        if not r or r in ("—", "-", "–"):
            return None
        if r in self.capitoli:
            return r
        if r.startswith('"') and r in self.alias:
            return self.alias[r]
        if not r.startswith('"'):
            # tolleranza: «II.7.» o «7» con parte unica
            r2 = r.rstrip(".")
            if r2 in self.capitoli:
                return r2
            cand = [c for c in self.capitoli if c.endswith("." + r2)]
            if len(cand) == 1:
                return cand[0]
        else:
            # confronto senza maiuscole/accenti
            n = norm(r.strip('"'))
            for a, c in self.alias.items():
                if norm(a.strip('"')) == n:
                    return c
            for c, v in self.capitoli.items():
                if norm(v["titolo"]) == n:
                    return c
        return None

    def testo(self, chiave: str, proprio: bool = False) -> str:
        c = self.capitoli.get(chiave)
        if not c:
            return ""
        fine = c["fine_propria"] if proprio else c["fine"]
        return "\n".join(self.doc.righe[c["inizio"] + 1:fine])

    def parole(self, chiave: str) -> int:
        return len(re.findall(r"\w+", re.sub(r"\[[^\]]*\]", "", self.testo(chiave))))

    def capitolo_di_riga(self, riga0: int) -> str:
        migliore = ""
        for c, v in self.capitoli.items():
            if v["inizio"] <= riga0 < v["fine"]:
                if not migliore or v["inizio"] >= self.capitoli[migliore]["inizio"]:
                    migliore = c
        return migliore

    def tabelle_tutte(self) -> List[Dict]:
        """Tutte le tabelle del documento con riga iniziale, capitolo e didascalia (riga non vuota precedente)."""
        out, blocco, inizio = [], [], 0
        righe = self.doc.righe
        for i, r in enumerate(righe + [""]):
            if r.lstrip().startswith("|"):
                if not blocco:
                    inizio = i
                blocco.append(r)
            elif blocco:
                tab = Documento._parsa_tabella(blocco, inizio)
                j = inizio - 1
                while j >= 0 and not righe[j].strip():
                    j -= 1
                tab["didascalia"] = righe[j].strip() if j >= 0 else ""
                tab["capitolo"] = self.capitolo_di_riga(inizio)
                out.append(tab)
                blocco = []
        return out

    def tabella_mappa(self) -> Optional[Dict]:
        for tab in self.tabelle_tutte():
            it = [norm(c) for c in tab["intestazione"]]
            if len(it) >= 4 and it[0] == "id" and it[1].startswith("contenut") and it[2].startswith("capitol") and it[3].startswith("stato"):
                return tab
        return None

    def tabella_metrica(self) -> Optional[Dict]:
        for tab in self.tabelle_tutte():
            it = [norm(c) for c in tab["intestazione"]]
            if len(it) >= 2 and it[0].startswith("parametro") and it[1].startswith("valore"):
                if any(norm(r[0]).startswith("metrica") for r in tab["righe"] if r):
                    return tab
        return None


def leggi_mappa(tab: Dict) -> List[Dict]:
    righe = []
    for r in tab["righe"]:
        if len(r) < 4:
            continue
        idc = pulisci_md(r[0]).upper()
        if not re.fullmatch(r"C\d{2}", idc):
            continue
        capitoli = [c.strip() for c in pulisci_md(r[2]).split(",") if c.strip()]
        righe.append({"id": idc, "contenuto": pulisci_md(r[1]), "capitoli": capitoli,
                      "stato": norm(pulisci_md(r[3])), "note": pulisci_md(r[4]) if len(r) > 4 else "", "riga": tab["riga"]})
    return righe


# ---- metriche ---------------------------------------------------------------- #
class Metrica:
    def __init__(self, nome: str, prob: List[Tuple[int, str]], grav: List[Tuple[int, str]],
                 comb: str, matrice: Optional[Dict[int, List[str]]] = None,
                 soglie: Optional[List[Tuple[str, int, int]]] = None,
                 livelli: Optional[Dict[str, str]] = None, elevato=None, fonte: str = ""):
        self.nome, self.prob, self.grav, self.comb = nome, prob, grav, comb
        self.matrice, self.soglie, self.livelli, self.fonte = matrice or {}, soglie or [], livelli or {}, fonte
        el = set(elevato) if elevato else set()
        if el and isinstance(next(iter(el)), tuple):
            self.elevato_coppie, self.elevato_etichette = el, set()
        else:
            self.elevato_coppie, self.elevato_etichette = None, {norm(x) for x in el}

    @property
    def max_p(self) -> int:
        return max(n for n, _ in self.prob)

    @property
    def max_g(self) -> int:
        return max(n for n, _ in self.grav)

    def livello(self, p: int, g: int) -> str:
        if self.comb == "matrice":
            riga = self.matrice.get(p)
            if not riga or g - 1 >= len(riga):
                return "?"
            return riga[g - 1]
        v = p * g if self.comb == "prodotto" else p + g
        for et, lo, hi in self.soglie:
            if lo <= v <= hi:
                return et
        return "?"

    def e_elevato(self, p: int, g: int) -> bool:
        if self.elevato_coppie is not None:
            return (p, g) in self.elevato_coppie
        return norm(self.livello(p, g)) in {norm(x) for x in self.elevato_etichette}

    def giudizio(self, etichetta: str) -> str:
        for k, v in self.livelli.items():
            if norm(k) == norm(etichetta):
                return v
        return ""

    def valore(self, cella: str, asse: str) -> Optional[int]:
        """Numero o descrittore della scala; None se non riconoscibile."""
        c = norm(pulisci_md(cella))
        if not c:
            return None
        scala = self.prob if asse == "p" else self.grav
        m = re.match(r"^\[?\s*(\d+)", c)
        if m:
            return int(m.group(1))
        for n, et in sorted(scala, key=lambda x: -len(x[1])):
            if c.startswith(norm(et)) or c == norm(et):
                return n
        return None

    def descrizione(self) -> str:
        return (f"{self.nome}: probabilità {self.max_p} livelli, gravità {self.max_g} livelli, "
                f"combinazione {self.comb}, elevato = "
                + ("G≥3 e P≥3" if self.elevato_coppie is not None else ", ".join(sorted(self.elevato_etichette))))


def metrica_cnil() -> Metrica:
    zone = {}
    for p in range(1, 5):
        zone[p] = [livello_rischio(p, g)[0] for g in range(1, 5)]
    return Metrica("CNIL", [(i, LIVELLI[i]) for i in range(1, 5)], [(i, LIVELLI[i]) for i in range(1, 5)],
                   "matrice", zone,
                   livelli={"verde": "accettabile", "giallo": "accettabile con monitoraggio",
                            "arancio": "da ridurre con misure pianificate", "rosso": "non accettabile"},
                   elevato={(p, g) for p in (3, 4) for g in (3, 4)},
                   fonte="CNIL PIA 1-3 (2018); zone della skill")


def metrica_enisa() -> Metrica:
    return Metrica("ENISA", [(1, "Basso"), (2, "Medio"), (3, "Alto")],
                   [(1, "Basso"), (2, "Medio"), (3, "Alto"), (4, "Molto alto")], "matrice",
                   {1: ["basso", "medio", "medio", "medio"], 2: ["medio", "medio", "alto", "alto"],
                    3: ["medio", "alto", "alto", "alto"]},
                   livelli={"basso": "accettabile", "medio": "accettabile con monitoraggio o da ridurre (decisione motivata)",
                            "alto": "non accettabile senza misure ulteriori"},
                   elevato={"alto"}, fonte="ENISA, Handbook on Security of Personal Data Processing, 2017, tab. 1, 3, 6")


def _scala(testo: str) -> List[Tuple[int, str]]:
    out = []
    for parte in re.split(r"[;\n]", pulisci_md(testo)):
        m = re.match(r"^\s*(\d+)\s*[\.\):=-]?\s*(.+?)\s*$", parte)
        if m:
            out.append((int(m.group(1)), m.group(2)))
    return out


def metrica_da_tabella(tab: Dict) -> Tuple[Optional[Metrica], List[str]]:
    """Costruisce la metrica dalla tabella Parametro/Valore; restituisce (metrica, errori)."""
    v = {}
    for r in tab["righe"]:
        if len(r) >= 2:
            v[norm(pulisci_md(r[0]))] = pulisci_md(r[1])
    nome = v.get("metrica", "")
    nn = norm(nome)
    errori: List[str] = []
    if nn.startswith("cnil"):
        base = metrica_cnil()
    elif nn.startswith("enisa"):
        base = metrica_enisa()
    elif nn.startswith("personalizz"):
        base = None
    elif not nn:
        return None, ["riga «Metrica» assente nella tabella Parametro/Valore"]
    else:
        return None, [f"nome della metrica non riconosciuto: «{nome}» (ammessi: CNIL, ENISA, personalizzata)"]
    prob = _scala(v.get("probabilita", "")) if "probabilita" in v else []
    grav = _scala(v.get("gravita", v.get("impatto", ""))) if ("gravita" in v or "impatto" in v) else []
    comb = norm(v.get("combinazione", ""))
    righe_m = {int(k[6:]): [x.strip() for x in val.split(";")] for k, val in v.items() if re.fullmatch(r"riga p\d+", k)}
    if base is not None:
        # metrica nominata: le righe facoltative, se presenti, devono coincidere
        if prob and [n for n, _ in prob] != [n for n, _ in base.prob]:
            errori.append(f"scala di probabilità dichiarata ({len(prob)} livelli) diversa da {base.nome} ({base.max_p}): dichiarare la metrica come personalizzata")
        if grav and [n for n, _ in grav] != [n for n, _ in base.grav]:
            errori.append(f"scala di gravità dichiarata ({len(grav)} livelli) diversa da {base.nome} ({base.max_g}): dichiarare la metrica come personalizzata")
        if comb and comb != "matrice":
            errori.append(f"combinazione «{comb}» diversa da quella di {base.nome} (matrice)")
        for p, riga in righe_m.items():
            attesa = base.matrice.get(p)
            if attesa and [norm(x) for x in riga] != [norm(x) for x in attesa]:
                errori.append(f"riga P{p} ({'; '.join(riga)}) diversa dalla tab. di {base.nome} ({'; '.join(attesa)}): dichiarare la metrica come personalizzata")
        if v.get("fonte"):
            base.fonte = v["fonte"]
        return base, errori
    # personalizzata
    if not prob or not grav:
        errori.append("metrica personalizzata senza scale «Probabilità» e «Gravità» (formato: «1 Basso; 2 Medio; …»)")
        return None, errori
    if not (2 <= len(prob) <= 5 and 2 <= len(grav) <= 5):
        errori.append("le scale ammettono da 2 a 5 livelli per asse")
    soglie, matrice = [], {}
    if comb in ("prodotto", "somma"):
        for parte in re.split(r";", v.get("soglie", "")):
            m = re.match(r"^\s*(\w[\w ]*?)\s*(?:(≤|<=)\s*(\d+)|(≥|>=)\s*(\d+)|(\d+)\s*[-–]\s*(\d+))\s*$", parte.strip())
            if m:
                et = m.group(1).strip()
                if m.group(3):
                    soglie.append((et, 0, int(m.group(3))))
                elif m.group(5):
                    soglie.append((et, int(m.group(5)), 10 ** 6))
                else:
                    soglie.append((et, int(m.group(6)), int(m.group(7))))
        if not soglie:
            errori.append("combinazione per prodotto/somma senza riga «Soglie» interpretabile (es. «basso ≤ 2; medio 3-5; alto ≥ 6»)")
    elif comb == "matrice" or not comb:
        comb = "matrice"
        for n, _ in prob:
            riga = righe_m.get(n)
            if not riga or len(riga) != len(grav):
                errori.append(f"riga «Riga P{n}» assente o con {len(riga) if riga else 0} valori (attesi {len(grav)})")
            else:
                matrice[n] = [norm(x) for x in riga]
    else:
        errori.append(f"combinazione «{comb}» non ammessa (matrice, prodotto, somma)")
    livelli = {}
    for parte in re.split(r";", v.get("livelli di rischio", "")):
        if "=" in parte:
            k, g = parte.split("=", 1)
            livelli[k.strip()] = g.strip()
    elevato = {norm(x) for x in re.split(r"[;,]", v.get("rischio elevato (art. 36)", v.get("rischio elevato", ""))) if x.strip()}
    if not elevato:
        errori.append("riga «Rischio elevato (art. 36)» assente: la soglia dell'art. 36 non sarebbe verificabile")
    if errori:
        return None, errori
    m = Metrica(nome or "personalizzata", prob, grav, comb, matrice, soglie, livelli, elevato, v.get("fonte", ""))
    if not m.e_elevato(m.max_p, m.max_g):
        errori.append("la combinazione con entrambi gli assi al massimo non è «elevato»: metrica incoerente")
        return None, errori
    # avviso informativo: griglia 3x4 dichiarata personalizzata ma diversa da ENISA
    return m, errori


def metrica_del_documento(doc: Documento, rel: Relazione) -> Tuple[Optional[Metrica], List[str], Optional[Dict]]:
    tab = rel.tabella_metrica()
    if tab is None:
        campo = norm(doc.intestazione().get(CAMPO_METRICA, ""))
        if campo.startswith("cnil"):
            return metrica_cnil(), ["tabella Parametro/Valore assente: metrica CNIL desunta dall'intestazione"], None
        if campo.startswith("enisa"):
            return metrica_enisa(), ["tabella Parametro/Valore assente: metrica ENISA desunta dall'intestazione"], None
        return None, ["tabella della metrica (Parametro/Valore con riga «Metrica») assente"], None
    m, err = metrica_da_tabella(tab)
    return m, err, tab


# ---- rischi in forma libera ---------------------------------------------------- #
_RE_COL = {
    "nome": re.compile(r"^(rischio|evento temuto|evento|id|scenario)\b"),
    "g_res": re.compile(r"^(gravita|impatto|danno|g|i|d)\b.*\b(residu|res\b|dopo)"),
    "p_res": re.compile(r"^(probabilita|p)\b.*\b(residu|res\b|dopo)"),
    "g": re.compile(r"^(gravita|impatto|danno|g|i|d)\b"),
    "p": re.compile(r"^(probabilita|p)\b"),
    "livello": re.compile(r"^(livello|rischio residuo|livello residuo|r|zona)\b"),
    "misure": re.compile(r"^misur"),
}


def _colonne_rischi(intestazione: List[str]) -> Dict[str, int]:
    col = {}
    for k, cella in enumerate(intestazione):
        c = norm(pulisci_md(cella))
        for nome in ("nome", "g_res", "p_res", "g", "p", "livello", "misure"):
            if nome in col:
                continue
            if _RE_COL[nome].match(c):
                if nome == "livello" and c.startswith("rischio") and "nome" not in col and "residu" not in c:
                    continue
                col[nome] = k
                break
    return col


def estrai_rischi_relazione(rel: Relazione, metrica: Optional[Metrica]) -> Tuple[List[Dict], List[str]]:
    """Legge le tabelle con intestazioni riconoscibili; unisce stime inerenti e residue per nome."""
    rischi: Dict[str, Dict] = {}
    ordine: List[str] = []
    errori: List[str] = []
    tabelle = []
    for tab in rel.tabelle_tutte():
        col = _colonne_rischi(tab["intestazione"])
        if "nome" not in col or not (("g" in col and "p" in col) or ("g_res" in col and "p_res" in col)):
            continue
        ctx = norm(tab["didascalia"] + " " + rel.capitoli.get(tab["capitolo"], {}).get("titolo", "") + " "
                   + " ".join(r[col["nome"]] for r in tab["righe"] if len(r) > col["nome"]))
        residua = ("g_res" in col) or bool(re.search(r"residu|dopo le misure", ctx))
        tabelle.append((tab, col, residua))
    for tab, col, residua in tabelle:
        for r in tab["righe"]:
            if len(r) <= max(col.values()) or not r[col["nome"]].strip():
                continue
            nome = pulisci_md(r[col["nome"]])
            k = norm(nome)
            if k not in rischi:
                rischi[k] = {"nome": nome, "riga": tab["riga"]}
                ordine.append(k)
            voce = rischi[k]

            def leggi_val(idx, asse, campo):
                if idx is None:
                    return
                cella = r[idx]
                if not cella.strip() or norm(cella) in ("-", "—", "n/a"):
                    return
                val = metrica.valore(cella, asse) if metrica else valore_scala(cella)
                if val is None:
                    errori.append(f"{nome}: valore «{cella[:30]}» non riconoscibile nella scala di {'probabilità' if asse == 'p' else 'gravità'} della metrica")
                voce[campo] = val
            if "g_res" in col:
                leggi_val(col.get("g"), "g", "g"); leggi_val(col.get("p"), "p", "p")
                leggi_val(col["g_res"], "g", "g_res"); leggi_val(col["p_res"], "p", "p_res")
            elif residua:
                leggi_val(col["g"], "g", "g_res"); leggi_val(col["p"], "p", "p_res")
            else:
                leggi_val(col["g"], "g", "g"); leggi_val(col["p"], "p", "p")
            if "livello" in col and col["livello"] < len(r) and r[col["livello"]].strip():
                voce["livello_dichiarato" if (residua or "g_res" in col) else "livello_inerente_dichiarato"] = pulisci_md(r[col["livello"]])
            if "misure" in col and col["misure"] < len(r):
                voce["misure"] = pulisci_md(r[col["misure"]])
    return [rischi[k] for k in ordine], errori


def rischi_relazione(doc: Documento, rel: Relazione, metrica: Optional[Metrica], stampa: bool = True) -> Esito:
    e = Esito("rischi")
    if metrica is None:
        e.aggiungi("DIFETTO", "R-METRICA", "Metrica del rischio non dichiarata o non interpretabile: i livelli non sono verificabili")
        return e
    rischi, errori = estrai_rischi_relazione(rel, metrica)
    for msg in errori:
        e.aggiungi("DIFETTO", "R-VALORE", msg)
    if not rischi:
        e.aggiungi("DIFETTO", "R-TABELLA", "Nessuna tabella dei rischi con intestazioni riconoscibili (Rischio/Evento temuto, Gravità o Impatto, Probabilità)")
        return e
    if len(rischi) < 2:
        e.aggiungi("AVVISO", "R-UNICA", "Una sola riga di rischio: l'allegato 2 WP 248 richiede la stima per ciascun evento temuto "
                   "(accesso illegittimo, modifica indesiderata, perdita)")
    righe_out, elevati = [], []
    for r in rischi:
        voce = {"nome": r["nome"]}
        for pref in ("", "_res"):
            g, p = r.get("g" + pref), r.get("p" + pref)
            if g is None or p is None:
                continue
            if not (1 <= g <= metrica.max_g and 1 <= p <= metrica.max_p):
                e.aggiungi("DIFETTO", "R-SCALA", f"{r['nome']}: G{g}/P{p}{' residui' if pref else ''} fuori dalla scala {metrica.nome} "
                           f"(P 1-{metrica.max_p}, G 1-{metrica.max_g})")
                continue
            liv = metrica.livello(p, g)
            voce.update({"g" + pref: g, "p" + pref: p, "livello" + pref: liv, "elevato" + pref: metrica.e_elevato(p, g)})
        if "g_res" in voce and "g" in voce:
            if voce["g_res"] > voce["g"]:
                e.aggiungi("DIFETTO", "C-GRES", f"{r['nome']}: gravità residua {voce['g_res']} > inerente {voce['g']}")
            if voce["p_res"] > voce["p"]:
                e.aggiungi("DIFETTO", "C-PRES", f"{r['nome']}: probabilità residua {voce['p_res']} > inerente {voce['p']}")
        if "g_res" not in voce and "g" in voce:
            e.aggiungi("AVVISO", "R-RESIDUO", f"{r['nome']}: stima residua assente (la verifica art. 36 usa la stima inerente)")
            voce.update({"g_res": voce["g"], "p_res": voce["p"], "livello_res": voce["livello"], "elevato_res": voce["elevato"], "residua_assunta": True})
        if voce.get("elevato_res"):
            elevati.append(r["nome"])
        dich = r.get("livello_dichiarato")
        if dich and "livello_res" in voce and norm(dich) != norm(voce["livello_res"]) and not norm(dich).startswith(norm(voce["livello_res"])):
            e.aggiungi("AVVISO", "R-LIVELLO", f"{r['nome']}: livello dichiarato «{dich}» diverso da quello calcolato con la metrica {metrica.nome} «{voce['livello_res']}»")
        if "g" not in voce and "g_res" not in voce:
            e.aggiungi("DIFETTO", "R-GP", f"{r['nome']}: gravità o probabilità non valorizzate")
        righe_out.append(voce)
    e.info = {"metrica": metrica.descrizione(), "rischi": righe_out, "soglia_art36": elevati}
    if elevati:
        e.aggiungi("AVVISO", "R-ART36", f"Rischio residuo «elevato» nella metrica {metrica.nome}: {', '.join(elevati)} — "
                   "valutare la consultazione preventiva (art. 36)")
    if stampa:
        print(f"== rischi (metrica {metrica.descrizione()})")
        print(f"{'Rischio':<34}{'Inerente':<16}{'Livello':<10}{'Residuo':<16}{'Livello':<10}Elevato")
        for v in righe_out:
            ini = f"G{v['g']}/P{v['p']}" if "g" in v else "—"
            res = f"G{v['g_res']}/P{v['p_res']}" + ("*" if v.get("residua_assunta") else "") if "g_res" in v else "—"
            print(f"{v['nome'][:32]:<34}{ini:<16}{v.get('livello', '—'):<10}{res:<16}{v.get('livello_res', '—'):<10}{'sì' if v.get('elevato_res') else 'no'}")
        if any(v.get("residua_assunta") for v in righe_out):
            print("* stima residua assente: usata quella inerente")
    return e


# ---- matrice di copertura ------------------------------------------------------ #
def carica_matrice() -> Dict[str, Dict]:
    """Righe della matrice da references/08: id → {contenuto, fonte, classe, minimo, indicatori}."""
    p = RADICE_SKILL / "references" / "08_matrice-copertura.md"
    matrice: Dict[str, Dict] = {}
    if p.exists():
        testo = leggi(p)
        in_sez3 = False
        for r in testo.split("\n"):
            if r.startswith("## "):
                in_sez3 = r.startswith("## 3.")
            if not in_sez3 or not r.startswith("| C"):
                continue
            celle = [c.strip() for c in r.strip().strip("|").split("|")]
            if len(celle) < 6 or not re.fullmatch(r"C\d{2}", celle[0]):
                continue
            classe = celle[3].strip("* ")[:1].upper()
            indicatori = [x.strip() for x in re.findall(r"«([^»]+)»", celle[5])]
            ind = []
            for x in indicatori:
                ind.extend(y.strip() for y in x.split(" / ") if y.strip())
            matrice[celle[0]] = {"contenuto": pulisci_md(celle[1]), "fonte": celle[2], "classe": classe,
                                 "condizione": celle[3], "minimo": celle[4], "indicatori": ind}
    if not matrice:
        for i in MATRICE_IDS:
            matrice[i] = {"contenuto": i, "fonte": "", "classe": _CLASSI_RIPIEGO.get(i, "M"), "condizione": "", "minimo": "", "indicatori": []}
    return matrice


def _indizi_presenti(indicatori: List[str], testo: str) -> List[str]:
    t = norm(testo)
    return [i for i in indicatori if norm(i) in t]


def copertura(doc: Documento, rel: Relazione) -> Esito:
    e = Esito("copertura")
    matrice = carica_matrice()
    tab = rel.tabella_mappa()
    if tab is None:
        e.aggiungi("DIFETTO", "K-MAPPA", "Allegato «Mappa di copertura» assente (tabella ID | Contenuto | Capitoli | Stato | Note)")
        return e
    righe = leggi_mappa(tab)
    visti = {r["id"] for r in righe}
    stati = {"coperto": 0, "parziale": 0, "assente": 0, "non applicabile": 0}
    for idc in MATRICE_IDS:
        if idc not in visti:
            e.aggiungi("DIFETTO", "K-RIGA", f"{idc} ({matrice[idc]['contenuto']}): riga assente dalla mappa di copertura")
    for r in righe:
        idc = r["id"]
        if idc not in matrice:
            e.aggiungi("AVVISO", "K-IGNOTO", f"{idc}: identificativo non presente nella matrice (C01-C45)")
            continue
        classe = matrice[idc]["classe"]
        stato = r["stato"]
        if stato == "da confermare":
            e.aggiungi("DIFETTO", "K-CONFERMA", f"{idc}: stato «da confermare» (proposta non ancora confermata dal compilatore)")
            continue
        if stato not in STATI_COPERTURA:
            e.aggiungi("DIFETTO", "K-STATO", f"{idc}: stato «{r['stato']}» non ammesso (coperto / parziale / assente / non applicabile)")
            continue
        stati[stato] += 1
        if stato in ("coperto", "parziale"):
            if not r["capitoli"] or r["capitoli"] in (["—"], ["-"]):
                e.aggiungi("DIFETTO", "K-CAPITOLO", f"{idc}: stato «{stato}» senza capitoli indicati")
            testo_cap = ""
            for c in r["capitoli"]:
                if c == '"Intestazione"':
                    if not doc.intestazione():
                        e.aggiungi("DIFETTO", "K-CAPITOLO", f"{idc}: riferimento all'intestazione ma tabella di intestazione assente")
                    testo_cap += " " + " ".join(f"{k} {v}" for k, v in doc.intestazione().items())
                    continue
                k = rel.risolvi(c)
                if k is None:
                    e.aggiungi("DIFETTO", "K-CAPITOLO", f"{idc}: capitolo «{c}» non trovato nel documento")
                    continue
                if rel.parole(k) < 8:
                    e.aggiungi("DIFETTO", "K-VUOTO", f"{idc}: capitolo «{c}» ({rel.capitoli[k]['titolo'][:40]}) vuoto o di sole indicazioni")
                testo_cap += " " + rel.capitoli[k]["titolo"] + " " + rel.testo(k)
            ind = matrice[idc]["indicatori"]
            if ind and testo_cap.strip() and not _indizi_presenti(ind, testo_cap):
                e.aggiungi("AVVISO", "K-INDIZI", f"{idc} ({matrice[idc]['contenuto'][:40]}): nessun indicatore lessicale del contenuto "
                           f"nei capitoli {', '.join(r['capitoli'])} — verificare che il contenuto minimo sia presente")
        if stato == "parziale" and len(r["note"]) < 5:
            e.aggiungi("DIFETTO", "K-NOTA", f"{idc}: stato «parziale» senza nota su ciò che manca")
        if stato == "non applicabile":
            if classe != "C":
                e.aggiungi("DIFETTO", "K-NA", f"{idc} ({matrice[idc]['contenuto'][:40]}): «non applicabile» ammesso solo per i contenuti condizionati (classe C); questo è di classe {classe}")
            elif len(r["note"]) < 5:
                e.aggiungi("DIFETTO", "K-NOTA", f"{idc}: «non applicabile» senza motivazione nella colonna Note")
        if classe == "M" and stato in ("parziale", "assente"):
            e.aggiungi("DIFETTO", "K-M", f"{idc} ({matrice[idc]['contenuto'][:50]}): contenuto obbligatorio {stato}"
                       + (f" — {r['note'][:80]}" if r["note"] else ""))
        elif classe == "C" and stato in ("parziale", "assente"):
            e.aggiungi("DIFETTO", "K-C", f"{idc} ({matrice[idc]['contenuto'][:50]}): contenuto condizionato {stato}: coprirlo o dichiararlo non applicabile con motivo")
        elif classe == "R" and stato in ("parziale", "assente"):
            e.aggiungi("AVVISO", "K-R", f"{idc} ({matrice[idc]['contenuto'][:50]}): contenuto raccomandato {stato}")
    # titolare pubblico → parere DPO obbligatorio
    tit = norm(doc.intestazione().get("Titolare del trattamento", ""))
    if re.search(r"\b(autorita|comune|regione|provincia|ministero|agenzia|ente pubblico|universita|azienda sanitaria|asl|ausl|azienda ospedaliera|pubblica amministrazione|citta metropolitana|camera di commercio)\b", tit):
        for r in righe:
            if r["id"] == "C38" and r["stato"] == "non applicabile":
                e.aggiungi("DIFETTO", "K-DPO", "C38: il titolare è un soggetto pubblico (art. 37, par. 1, lett. a): il parere del DPO non può essere «non applicabile»")
    e.info = {"stati": stati, "n_righe": len(righe), "n_matrice": len(matrice)}
    return e


def proponi_mappa(doc: Documento, rel: Relazione) -> List[Dict]:
    """Proposta di mappa di copertura per indicatori e titoli; stato «da confermare»."""
    matrice = carica_matrice()
    out = []
    for idc in MATRICE_IDS:
        voce = matrice[idc]
        punteggi = []
        for k in rel.ordine:
            if rel.capitoli[k]["livello"] == 2 and any(c.startswith(k + ".") for c in rel.ordine):
                continue  # capitolo contenitore: si valutano i figli
            t = rel.testo(k)
            if not t.strip() or re.search(r"mappa di copertura", norm(rel.capitoli[k]["titolo"])):
                continue
            n_ind = len(_indizi_presenti(voce["indicatori"], rel.capitoli[k]["titolo"] + " " + t))
            tit = norm(rel.capitoli[k]["titolo"])
            chiavi_cont = [w for w in re.findall(r"[a-zà-ü]{5,}", norm(voce["contenuto"].split(":")[0].split("(")[0])) if w not in _STOP]
            n_tit = sum(1 for w in chiavi_cont if w[:6] in tit)
            punteggio = n_ind + 3 * n_tit
            if punteggio:
                punteggi.append((punteggio, k))
        punteggi.sort(key=lambda x: -x[0])
        scelti = []
        if punteggi:
            soglia = max(1, punteggi[0][0] * 0.5)
            scelti = [k for s, k in punteggi[:2] if s >= soglia]
        if idc == "C42":
            scelti = ['"Intestazione"'] if doc.intestazione() else []
        out.append({"id": idc, "contenuto": voce["contenuto"], "capitoli": scelti,
                    "stato": "da confermare" if scelti else ("non applicabile" if voce["classe"] == "C" else "assente"),
                    "note": "" if scelti else ("verificare la condizione" if voce["classe"] == "C" else "")})
    return out


def mappa_da_template(doc: Documento) -> List[Dict]:
    matrice = carica_matrice()
    out = []
    for idc in MATRICE_IDS:
        sez = MAPPA_TEMPLATE_A[idc]
        presenti = []
        for s in sez:
            if s == "Intestazione":
                if doc.intestazione():
                    presenti.append('"Intestazione"')
            elif doc.ha(s) and len(re.findall(r"\w+", doc.testo_sezione(s))) >= 8:
                presenti.append(s)
        stato = "coperto" if presenti else ("non applicabile" if matrice[idc]["classe"] == "C" else "assente")
        out.append({"id": idc, "contenuto": matrice[idc]["contenuto"], "capitoli": presenti, "stato": stato,
                    "note": "sezione del template CNIL" if presenti else ""})
    return out


def mappa_markdown(righe: List[Dict]) -> str:
    out = ["## Allegato — Mappa di copertura", "", "| ID | Contenuto | Capitoli | Stato | Note |", "|---|---|---|---|---|"]
    for r in righe:
        out.append(f"| {r['id']} | {r['contenuto']} | {', '.join(r['capitoli']) or '—'} | {r['stato']} | {r['note']} |")
    return "\n".join(out) + "\n"


# ---- valida e coerenza per la relazione ---------------------------------------- #
RE_GUIDA = re.compile(r"\[C\d\d(?:,\s*C\d\d)*\s+[—-]")


def valida_relazione(doc: Documento, rel: Relazione) -> Esito:
    e = Esito("valida")
    campi = doc.intestazione()
    if not campi:
        e.aggiungi("DIFETTO", "V-INTEST", "Tabella di intestazione (Campo/Valore) assente", "intestazione")
    for c in CAMPI_INTESTAZIONE + (CAMPO_METRICA,):
        v = campi.get(c, "")
        if c not in campi:
            e.aggiungi("DIFETTO", "V-CAMPO", f"Campo obbligatorio assente: {c}", "intestazione")
        elif not v or re.fullmatch(r"\[[^\]]*\]", v):
            e.aggiungi("DIFETTO", "V-VUOTO", f"Campo obbligatorio vuoto o segnaposto: {c}", "intestazione")
    if "Data" in campi and campi["Data"] and not re.search(r"\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}", campi["Data"]):
        e.aggiungi("AVVISO", "V-DATA", f"Data non riconosciuta: «{campi['Data']}» (atteso gg/mm/aaaa)", "intestazione")
    metrica, err, tab = metrica_del_documento(doc, rel)
    for m in err:
        e.aggiungi("DIFETTO" if metrica is None else "AVVISO", "M-METRICA", m, tab["capitolo"] if tab else "")
    if metrica and CAMPO_METRICA in campi and campi[CAMPO_METRICA] and not norm(campi[CAMPO_METRICA]).startswith(norm(metrica.nome)[:5]):
        e.aggiungi("AVVISO", "M-NOME", f"Intestazione «{campi[CAMPO_METRICA]}» e tabella della metrica «{metrica.nome}» non coincidono", "intestazione")
    if not rel.capitoli:
        e.aggiungi("DIFETTO", "V-CAPITOLI", "Nessun capitolo (intestazioni ## o ###) nel documento")
    for k in rel.ordine:
        c = rel.capitoli[k]
        if re.search(r"mappa di copertura|^allegat", norm(c["titolo"])):
            continue
        if rel.parole(k) < 8:
            e.aggiungi("DIFETTO", "V-VUOTA", f"Capitolo «{k}» ({c['titolo'][:50]}) vuoto o di sole indicazioni", k, c["inizio"] + 1)
    for riga1, tok in trova_segnaposto(doc):
        e.aggiungi("DIFETTO", "V-SEGNAP", f"Segnaposto non compilato: {tok}", rel.capitolo_di_riga(riga1 - 1), riga1)
    for i, r in enumerate(doc.righe):
        if RE_GUIDA.search(r):
            e.aggiungi("DIFETTO", "V-GUIDA", f"Indicazione di redazione del template lasciata nel testo: «{r[:50]}…»", rel.capitolo_di_riga(i), i + 1)
        if "[stato]" in r:
            e.aggiungi("DIFETTO", "V-SEGNAP", "Segnaposto [stato] nella mappa di copertura", rel.capitolo_di_riga(i), i + 1)
    n_lac = sum(len(RE_DA_VERIFICARE.findall(r)) for r in doc.righe)
    if n_lac:
        e.aggiungi("LACUNA", "V-LACUNE", f"{n_lac} occorrenze di «da verificare»/[FONTE DA VERIFICARE]: lacune dichiarate da chiudere prima della firma")
    for i, r in enumerate(doc.righe):
        if r.startswith("#"):
            continue
        m = RE_INTERNO.search(r)
        if m:
            e.aggiungi("DIFETTO", "V-INTERNO", f"Riferimento a strumenti o file di lavoro nel documento: «{m.group(0)}»", rel.capitolo_di_riga(i), i + 1)
    if not re.search(r"non costituisce parere legale", doc.testo, re.I):
        e.aggiungi("AVVISO", "V-AVVERT", "Avvertenza finale (non costituisce parere legale; responsabilità del titolare) assente")
    e.info = {"intestazione": campi, "n_capitoli": len(rel.capitoli), "n_parole": len(re.findall(r"\w+", doc.testo)),
              "metrica": metrica.descrizione() if metrica else None, "modalita": "C"}
    return e


def _capitoli_per_contenuto(rel: Relazione, idc: str, titoli_alternativi: str) -> List[str]:
    """Chiavi dei capitoli mappati sul contenuto idc; in mancanza di mappa, per titolo."""
    tab = rel.tabella_mappa()
    chiavi = []
    if tab is not None:
        for r in leggi_mappa(tab):
            if r["id"] == idc:
                for c in r["capitoli"]:
                    k = rel.risolvi(c)
                    if k:
                        chiavi.append(k)
    if not chiavi:
        for k in rel.ordine:
            if re.search(titoli_alternativi, norm(rel.capitoli[k]["titolo"])):
                chiavi.append(k)
    return chiavi


def coerenza_relazione(doc: Documento, rel: Relazione, metrica: Optional[Metrica], esito_rischi: Esito) -> Esito:
    e = Esito("coerenza")

    def testo_di(idc, alt):
        return norm("\n".join(rel.testo(k) for k in _capitoli_per_contenuto(rel, idc, alt)))
    # C1 — motivazione dell'obbligo con riferimenti
    t2 = testo_di("C02", r"obbligo|necessita della (dpia|valutazione)|triage|motivazione")
    if t2 and not re.search(r"art\.? ?35|467/2018|wp ?248|elenco del garante|criteri", t2):
        e.aggiungi("DIFETTO", "C-TRIAGE", "Motivazione dell'obbligo di DPIA (C02) senza riferimento all'art. 35, par. 3, all'elenco del Garante o ai criteri WP 248")
    # C2 — art. 36
    elevati = esito_rischi.info.get("soglia_art36", []) if _rischi_ok(esito_rischi) else None
    t36 = testo_di("C24", r"art\.? ?36|consultazione preventiva")
    dich = None
    if t36:
        if re.search(r"non (e |e' |è |si rende |risulta |sussiste |ricorre |appare )?(dovut|necessari|richiest|obbligator)|non sussist|non ricorr|nessun rischio residuo elevato|non raggiung|non e' tenut|non è tenut|non si procede", t36):
            dich = False
        elif re.search(r"(e |e' |è |si rende |risulta |sussiste |ricorre )(dovut|necessari|richiest|obbligator)|si procede alla consultazione|consultazione (e' |è )?(stata )?(avviata|richiesta|effettuata)|rischio residuo elevato (persiste|permane|sussiste)", t36):
            dich = True
    if t36 and dich is None:
        e.aggiungi("DIFETTO", "C-ART36", "Verifica ex art. 36 (C24): dichiarazione «consultazione dovuta / non dovuta» non riconoscibile")
    elif elevati is not None and dich is False and elevati:
        e.aggiungi("DIFETTO", "C-ART36", f"Verifica ex art. 36 dichiara la consultazione non dovuta ma rischi residui «elevati» nella metrica: {', '.join(elevati)}")
    elif elevati is not None and dich is True and not elevati:
        e.aggiungi("AVVISO", "C-ART36", "Verifica ex art. 36 dichiara la consultazione dovuta ma nessun rischio residuo è «elevato» nella metrica: motivare")
    e.info["art36"] = {"elevati": elevati, "dichiarato": dich}
    # C3 — opinione degli interessati
    t39 = testo_di("C39", r"opinione degli interessati|interessati o dei loro rappresentanti|consultazione degli interessati")
    if t39 and not re.search(r"raccolt|consultat|motiv|non (e |e' |è )?stato ritenuto|ragion", t39):
        e.aggiungi("DIFETTO", "C-ART35-9", "Opinione degli interessati (C39): né raccolta né motivazione della mancata consultazione")
    # C4 — decisione del titolare
    t40 = testo_di("C40", r"decisione del titolare|valutazioni del titolare|approvazione")
    if t40 and not re.search(r"approv|valida|respin|sottoscri|firma|adott|preso visione", t40):
        e.aggiungi("DIFETTO", "C-DECIS", "Decisione del titolare (C40) non riconoscibile (approva / approva con condizioni / respinge)")
    # C5 — riesame
    t41 = testo_di("C41", r"riesame|revisione|aggiornamento della dpia")
    if t41 and not re.search(r"annual|anno|mesi|semestr|trimestr|periodic|ogni|variazion|modific|evento|violazion", t41):
        e.aggiungi("AVVISO", "C-RIESAME", "Riesame (C41): periodicità o eventi del riesame non indicati")
    # C6 — piano: tabelle con Misura/Responsabile/Termine
    piano = []
    for tab in rel.tabelle_tutte():
        it = [norm(c) for c in tab["intestazione"]]
        if it and it[0].startswith("misur") and any(c.startswith("responsab") for c in it) and any(c.startswith("termin") or c.startswith("scadenz") for c in it):
            ir = next(i for i, c in enumerate(it) if c.startswith("responsab"))
            itm = next(i for i, c in enumerate(it) if c.startswith("termin") or c.startswith("scadenz"))
            for r in tab["righe"]:
                if len(r) <= max(ir, itm) or not r[0].strip():
                    continue
                piano.append(r)
                if not r[ir].strip() or re.fullmatch(r"\[[^\]]*\]", r[ir]):
                    e.aggiungi("DIFETTO", "C-RESP", f"Misura senza responsabile: «{pulisci_md(r[0])[:60]}»", tab["capitolo"])
                if not r[itm].strip() or re.fullmatch(r"\[[^\]]*\]", r[itm]):
                    e.aggiungi("DIFETTO", "C-TERMINE", f"Misura senza termine: «{pulisci_md(r[0])[:60]}»", tab["capitolo"])
    if not piano:
        t35 = testo_di("C35", r"misure previste|piano d'azione|piano di azione|piano di trattamento")
        if t35:
            e.aggiungi("AVVISO", "C-PIANO", "Misure previste (C35) senza tabella Misura/Responsabile/Termine: responsabili e termini non verificabili")
    e.info["n_misure_piano"] = len(piano)
    return e


def _rischi_ok(e: Esito) -> bool:
    return "rischi" in e.info and not any(r["codice"] in ("R-TABELLA", "R-METRICA") for r in e.rilievi)


def cmd_copertura(args) -> int:
    doc = carica_documento(args.md)
    if args.da_template:
        righe = mappa_da_template(doc)
        md = mappa_markdown(righe)
        if args.out:
            scrivi(Path(args.out), md, crlf=args.crlf)
            print(f"[ok] Mappa di copertura dal template CNIL: {args.out}")
        else:
            print(md)
        return 0
    rel = Relazione(doc)
    if args.proponi:
        righe = proponi_mappa(doc, rel)
        md = mappa_markdown(righe)
        n = sum(1 for r in righe if r["capitoli"])
        if args.out:
            scrivi(Path(args.out), md, crlf=args.crlf)
            print(f"[ok] Proposta di mappa ({n}/{len(righe)} contenuti con capitolo candidato): {args.out}")
        else:
            print(md)
        print("Nota: proposta per indicatori lessicali e titoli; da confermare riga per riga (stato «da confermare»).")
        return 0
    e = copertura(doc, rel)
    e.stampa()
    if e.info.get("stati"):
        s = e.info["stati"]
        print(f"Stati: coperto {s['coperto']}, parziale {s['parziale']}, assente {s['assente']}, non applicabile {s['non applicabile']} "
              f"su {e.info['n_matrice']} contenuti")
    _json_out(args, e)
    return 1 if e.difetti() else 0


def avanzamento_relazione(doc: Documento, rel: Relazione, args) -> int:
    e = Esito("avanzamento")
    segn = {r1 for r1, _ in trova_segnaposto(doc)}
    tot = fatti = 0
    print(f"{'Capitolo':<10}{'Parole':>7}  {'Segn.':>5}  Titolo")
    for k in rel.ordine:
        c = rel.capitoli[k]
        if re.search(r"mappa di copertura", norm(c["titolo"])):
            continue
        n_p = rel.parole(k)
        n_s = sum(1 for r1 in segn if c["inizio"] < r1 - 1 < c["fine_propria"]) + \
            sum(1 for i in range(c["inizio"] + 1, c["fine_propria"]) if RE_GUIDA.search(doc.righe[i]))
        contenitore = any(x.startswith(k + ".") for x in rel.ordine)
        if not contenitore:
            tot += 1
            if n_p >= 8 and n_s == 0:
                fatti += 1
        print(f"{k:<10}{n_p:>7}  {n_s:>5}  {c['titolo'][:70]}")
    tab = rel.tabella_mappa()
    stati = {}
    if tab is not None:
        for r in leggi_mappa(tab):
            stati[r["stato"]] = stati.get(r["stato"], 0) + 1
    pct = round(100 * fatti / tot) if tot else 0
    print(f"Capitoli completati: {fatti}/{tot} ({pct}%); mappa di copertura: " + (", ".join(f"{k} {v}" for k, v in stati.items()) or "assente"))
    e.info = {"capitoli": tot, "completati": fatti, "pct": pct, "mappa": stati}
    _json_out(args, e)
    return 0


# --------------------------------------------------------------------------- #
# Modalità D — analisi di una DPIA esistente (references/10_analisi-dpia.md)
# --------------------------------------------------------------------------- #
VERIFICHE_RIPIEGO = [
    ("N01", "La DPIA precede l'inizio del trattamento o dichiara la sanatoria", "art. 35, par. 1 GDPR; WP 248, cap. III.C", ["C03"], "prescrizione"),
    ("N02", "Obbligo di DPIA motivato con riferimenti puntuali", "art. 35, par. 1, 3 e 4; provv. 467/2018; WP 248, cap. III.B", ["C02"], "prescrizione"),
    ("N03", "Descrizione sistematica del trattamento", "art. 35, par. 7, lett. a); WP 248, all. 2, punto 1", ["C01", "C03", "C04", "C05", "C06", "C07", "C08"], "prescrizione"),
    ("N04", "Necessità e proporzionalità valutate", "art. 35, par. 7, lett. b); WP 248, all. 2, punto 2", ["C11", "C12", "C13", "C14", "C16"], "prescrizione"),
    ("N05", "Diritti degli interessati trattati uno per uno", "WP 248, all. 2, punto 2; artt. 12-21", ["C17", "C18", "C19", "C20"], "prescrizione"),
    ("N06", "Responsabili e trasferimenti", "art. 28; capo V; WP 248, all. 2, punto 2", ["C22", "C23"], "prescrizione"),
    ("N07", "Rischi valutati per evento temuto con metrica dichiarata", "art. 35, par. 7, lett. c); cons. 76 e 90; WP 248, all. 2, punto 3", ["C28", "C29", "C30", "C31", "C32"], "prescrizione"),
    ("N08", "Misure per affrontare i rischi, collegate ai rischi, con piano", "art. 35, par. 7, lett. d); WP 248, all. 2, punto 3", ["C34", "C35", "C36"], "prescrizione"),
    ("N09", "Rischio residuo e verifica della consultazione preventiva", "art. 36, par. 1; WP 248, cap. III.E", ["C33", "C24"], "prescrizione"),
    ("N10", "Parere del DPO", "art. 35, par. 2; art. 37, par. 1, lett. a)", ["C38"], "prescrizione"),
    ("N11", "Opinione degli interessati o motivazione della mancata raccolta", "art. 35, par. 9", ["C39"], "prescrizione"),
    ("N12", "Decisione del titolare e approvazione", "art. 35, par. 1; art. 24", ["C40"], "prescrizione"),
    ("N13", "Riesame disciplinato", "art. 35, par. 11", ["C41"], "prescrizione"),
    ("N14", "Dati particolari e giudiziari identificati con la condizione di liceità", "art. 9, par. 2; art. 10; artt. 2-sexies e 2-octies Codice", ["C05", "C12"], "prescrizione"),
    ("N15", "Lavoratori: garanzie dell'art. 4 l. 300/1970", "art. 4 l. 300/1970; art. 114 Codice; art. 88 GDPR", ["C26"], "prescrizione"),
    ("N16", "Decisioni automatizzate e profilazione", "art. 22; artt. 13, par. 2, lett. f) e 14, par. 2, lett. g)", ["C25"], "prescrizione"),
    ("N17", "Codici di condotta e certificazioni considerati", "art. 35, par. 8; artt. 40 e 42", ["C09"], "suggerimento"),
    ("N18", "Garanzie di dimostrabilità", "art. 5, par. 2; art. 24; art. 30; artt. 33-34", ["C37"], "suggerimento"),
    ("N19", "Intestazione documentale completa", "art. 5, par. 2; art. 24", ["C42"], "suggerimento"),
    ("N20", "Riservatezza del documento", "art. 5, par. 1, lett. c) applicato al documento", [], "suggerimento"),
    ("N21", "Citazioni normative verificabili", "principio della skill: mai fonti inventate", [], "suggerimento"),
    ("N22", "Sintesi direzionale", "CNIL PIA 2; prassi", ["C43"], "suggerimento"),
    ("N23", "Competenze e metodo di lavoro", "art. 24; WP 248, cap. III.D", ["C44"], "suggerimento"),
    ("N24", "Coerenza interna", "criteri del quality gate (coerenza)", [], "prescrizione"),
]
AZIONI_N = {
    "N01": "dichiarare nel documento lo stato del trattamento (in progettazione o già in corso) e, se in corso, la natura di sanatoria della valutazione",
    "N02": "motivare l'obbligo citando le lettere dell'art. 35, par. 3, le tipologie dell'elenco del Garante o i criteri WP 248 che ricorrono, con esito esplicito",
    "N03": "completare la descrizione sistematica: soggetti, natura/ambito/contesto/finalità, ciclo di vita, categorie di dati e di interessati, destinatari, durate di conservazione, asset",
    "N04": "esplicitare per ogni finalità la base giuridica, la minimizzazione, la giustificazione delle durate e le alternative meno invasive esaminate",
    "N05": "trattare ciascun diritto (informazione, accesso e portabilità, rettifica e cancellazione, opposizione e limitazione) con le modalità di esercizio",
    "N06": "trattare i responsabili ex art. 28 e i trasferimenti extra-UE, o dichiararne esplicitamente l'assenza",
    "N07": "dichiarare la metrica (scale, combinazione, soglia) e stimare gravità e probabilità per ciascun evento temuto, mai in blocco",
    "N08": "collegare le misure ai rischi che trattano e completare il piano con responsabile e termine per ogni misura prevista",
    "N09": "indicare il rischio residuo per ciascun rischio, il giudizio di accettabilità e la dichiarazione esplicita sulla consultazione preventiva ex art. 36",
    "N10": "acquisire e riportare il parere del DPO con data (obbligatorio per i soggetti pubblici)",
    "N11": "raccogliere l'opinione degli interessati o dei loro rappresentanti, oppure motivare per iscritto la mancata consultazione",
    "N12": "riportare la decisione del titolare con esito, data e ruolo approvante (o l'atto di approvazione)",
    "N13": "disciplinare il riesame: periodicità, eventi che lo impongono, responsabile",
    "N14": "dichiarare presenza o assenza di dati ex art. 9 e art. 10 e, se presenti, la condizione specifica di liceità",
    "N15": "riferire l'accordo sindacale o l'autorizzazione ex art. 4 l. 300/1970 e l'informazione ai lavoratori ex comma 3",
    "N16": "descrivere logica, effetti e intervento umano per le decisioni automatizzate o la profilazione",
    "N17": "citare i codici di condotta o le certificazioni applicabili, o dichiararne l'assenza",
    "N18": "richiamare la voce del registro, la procedura delle violazioni e le verifiche periodiche",
    "N19": "completare l'intestazione: versione, data, redattori per ruolo, classificazione, base metodologica, metrica",
    "N20": "rimuovere nominativi e dati identificativi non necessari sostituendoli con ruoli e contatti istituzionali",
    "N21": "correggere gli articoli inesistenti e verificare o marcare le citazioni non riscontrate",
    "N22": "aggiungere una sintesi direzionale coerente con il corpo del documento",
    "N23": "indicare ruoli coinvolti, competenze e fonti documentali esaminate",
    "N24": "sanare le incoerenze rilevate dal quality gate (triage e sintesi; rischi residui e art. 36; misure e piano; date)",
}


def carica_verifiche() -> List[Tuple]:
    p = RADICE_SKILL / "references" / "10_analisi-dpia.md"
    out = []
    if p.exists():
        for r in leggi(p).split("\n"):
            if not r.startswith("| N"):
                continue
            c = [x.strip() for x in r.strip().strip("|").split("|")]
            if len(c) < 6 or not re.fullmatch(r"N\d{2}", c[0]):
                continue
            cids = re.findall(r"C\d{2}", c[3])
            liv = "suggerimento" if norm(c[5]).startswith("suggerimento") else "prescrizione"
            out.append((c[0], c[1], c[2], cids, liv))
    return out or VERIFICHE_RIPIEGO


def _evidenza(righe: List[str], inizio: int, fine: int, indicatori: List[str]) -> Tuple[int, str]:
    """Prima riga (1-based) fra inizio e fine che contiene un indicatore; estratto di 120 caratteri."""
    for i in range(inizio, min(fine, len(righe))):
        r = righe[i]
        if not r.strip() or r.startswith("#"):
            continue
        n = norm(r)
        for ind in indicatori:
            k = n.find(norm(ind))
            if k >= 0:
                s = pulisci_md(r).strip()
                a = max(0, k - 40)
                return i + 1, (("…" if a else "") + s[a:a + 120] + ("…" if a + 120 < len(s) else ""))
    return 0, ""


def analizza_documento(doc: Documento) -> Dict:
    matrice = carica_matrice()
    verifiche = carica_verifiche()
    rel = Relazione(doc)
    template_a = doc.ha("5.1") and doc.ha("6.4") and not rel.tabella_mappa()
    campi = doc.intestazione()
    an: Dict = {"formato": "template CNIL (Modalità A)" if template_a else "relazione a indice libero (Modalità C)",
                "titolo": doc.titolo(), "intestazione": campi, "n_parole": len(re.findall(r"\w+", doc.testo))}
    if template_a:
        mappa = {r["id"]: r for r in mappa_da_template(doc)}
        mappa_origine = "derivata dalle sezioni del template CNIL"
        er = Esito("rischi")
        for r in estrai_rischi(doc):
            if r.get("g_res") is not None and r.get("p_res") is not None and r["g_res"] >= 3 and r["p_res"] >= 3:
                er.aggiungi("AVVISO", "R-ART36", f"{r['nome']}: rischio residuo G{r['g_res']}/P{r['p_res']} raggiunge la soglia art. 36")
        esiti = [valida(doc), coerenza(doc), er, fonti(doc), riservatezza(doc)]
        an["metrica"] = "CNIL (template)"
        def testo_cap(ref):
            if ref == '"Intestazione"':
                return " ".join(f"{k} {v}" for k, v in campi.items()), 0, 0
            if ref in doc.sezioni:
                _, a, b = doc.sezioni[ref]
                return doc.testo_sezione(ref), a + 1, b
            return "", 0, 0
    else:
        metrica, err_m, _ = metrica_del_documento(doc, rel)
        an["metrica"] = metrica.descrizione() if metrica else "non dichiarata" + (f" ({err_m[0]})" if err_m else "")
        tab = rel.tabella_mappa()
        if tab is not None:
            mappa = {r["id"]: {"id": r["id"], "capitoli": r["capitoli"], "stato": r["stato"], "note": r["note"]} for r in leggi_mappa(tab)}
            mappa_origine = "dichiarata nel documento (allegato «Mappa di copertura»)"
        else:
            mappa = {r["id"]: {"id": r["id"], "capitoli": r["capitoli"], "stato": ("presunto coperto" if r["stato"] == "da confermare" else r["stato"]), "note": r["note"]} for r in proponi_mappa(doc, rel)}
            mappa_origine = "proposta dallo strumento per indicatori lessicali e titoli (non confermata)"
        er = rischi_relazione(doc, rel, metrica, stampa=False)
        esiti = [valida_relazione(doc, rel), coerenza_relazione(doc, rel, metrica, er), er, fonti(doc), riservatezza(doc)]
        if tab is not None:
            esiti.append(copertura(doc, rel))
        def testo_cap(ref):
            k = rel.risolvi(ref)
            if k == "__intestazione" or ref == '"Intestazione"':
                return " ".join(f"{k2} {v}" for k2, v in campi.items()), 0, 0
            if k is None:
                return "", 0, 0
            c = rel.capitoli[k]
            return c["titolo"] + "\n" + rel.testo(k), c["inizio"] + 1, c["fine"]
    an["mappa_origine"] = mappa_origine
    rilievi = [dict(r, funzione=e.funzione) for e in esiti for r in e.rilievi if r["livello"] != "INFO"]
    an["rilievi"] = rilievi
    codici = {r["codice"] for r in rilievi}
    difetti = {r["codice"] for r in rilievi if r["livello"] == "DIFETTO"}
    # contenuti
    contenuti = []
    stato_c: Dict[str, str] = {}
    for idc in MATRICE_IDS:
        v = matrice[idc]
        m = mappa.get(idc, {"capitoli": [], "stato": "assente", "note": ""})
        st = m["stato"]
        caps = [c for c in m["capitoli"] if c not in ("—", "-")]
        riga, ev = 0, ""
        for c in caps:
            t, a, b = testo_cap(c)
            if not t:
                continue
            if a:
                riga, ev = _evidenza(doc.righe, a, b, v["indicatori"])
            if ev:
                break
        if st in ("coperto", "presunto coperto"):
            esito = "conforme" if (st == "coperto" or ev) else "non valutabile"
            if st == "presunto coperto" and ev:
                esito = "conforme (presunto)"
        elif st == "parziale":
            esito = "parziale"
        elif st == "non applicabile":
            esito = "non applicabile"
        elif st == "da confermare":
            esito = "non valutabile"
        else:
            esito = "non conforme"
        stato_c[idc] = esito
        if esito.startswith("conforme") or esito == "non applicabile":
            rilievo = "—" if esito != "non applicabile" or m.get("note") else "suggerimento: motivare la non applicabilità"
        elif v["classe"] == "M":
            rilievo = "prescrizione"
        elif v["classe"] == "C":
            rilievo = "prescrizione se la condizione ricorre"
        else:
            rilievo = "suggerimento"
        if esito == "non valutabile":
            rilievo = "verificare"
        contenuti.append({"id": idc, "contenuto": v["contenuto"], "classe": v["classe"], "capitoli": caps, "stato": esito,
                          "evidenza": ev, "riga": riga, "note": m.get("note", ""), "rilievo": rilievo})
    an["contenuti"] = contenuti
    # verifiche
    def agg(cids):
        if not cids:
            return None
        s = [stato_c.get(c, "non conforme") for c in cids]
        if all(x.startswith("conforme") or x == "non applicabile" for x in s):
            return "conforme" if any(x.startswith("conforme") for x in s) else "non applicabile"
        if all(x in ("non conforme", "non valutabile") for x in s):
            return "non valutabile" if all(x == "non valutabile" for x in s) else "non conforme"
        return "parziale"
    testo_n = norm(doc.testo)
    verif = []
    for (nid, nome, fonte, cids, liv) in verifiche:
        esito = agg(cids)
        mot = []
        if cids:
            mot.append("; ".join(f"{c} {stato_c.get(c, '?')}" for c in cids))
        if nid == "N01":
            if re.search(r"in (fase di )?progettazione|prima dell'(inizio|avvio)|non (e |e' |è )?ancora (avviat|iniziat|attiv)|avvio previsto", testo_n):
                esito = "conforme"; mot.append("stato del trattamento dichiarato (preventiva)")
            elif re.search(r"gia in corso|gia attiv|sanatoria|trattamento in corso|in esercizio", testo_n):
                esito = "conforme"; mot.append("trattamento già in corso dichiarato")
            else:
                esito = "parziale"; mot.append("lo stato del trattamento (in progettazione / in corso) non è dichiarato")
        if nid == "N02" and "C-TRIAGE" in difetti:
            esito = "non conforme"; mot.append("C-TRIAGE: motivazione senza riferimenti")
        if nid == "N07" and ("R-UNICA" in codici or "R-TABELLA" in difetti or "R-METRICA" in difetti or "M-METRICA" in difetti):
            esito = "non conforme" if ("R-TABELLA" in difetti or "R-METRICA" in difetti or "M-METRICA" in difetti) else ("parziale" if esito == "conforme" else esito)
            mot.append("; ".join(c for c in ("R-UNICA", "R-TABELLA", "R-METRICA", "M-METRICA") if c in codici))
        if nid == "N08" and ({"C-RESP", "C-TERMINE", "C-ORFANA", "C-PIANO"} & codici):
            esito = "parziale" if esito == "conforme" else esito; mot.append("; ".join(sorted({"C-RESP", "C-TERMINE", "C-ORFANA", "C-PIANO"} & codici)))
        if nid == "N09" and ({"C-ART36"} & difetti):
            esito = "non conforme"; mot.append("C-ART36")
        if nid == "N09" and "R-ART36" in codici:
            mot.append("R-ART36: rischio residuo elevato — consultazione preventiva da valutare")
        if nid == "N11" and "C-ART35-9" in difetti:
            esito = "non conforme"; mot.append("C-ART35-9")
        if nid == "N12" and ({"C-DECIS", "C-DECDATA"} & difetti):
            esito = "non conforme"; mot.append("C-DECIS")
        if nid == "N13" and "C-RIESAME" in codici:
            esito = "parziale" if esito == "conforme" else esito; mot.append("C-RIESAME")
        if nid == "N19":
            manc = [r["messaggio"] for r in rilievi if r["codice"] in ("V-CAMPO", "V-VUOTO", "V-INTEST")]
            esito = "non conforme" if any("Versione" in m or "Data" in m or "V-INTEST" in m for m in manc) else ("parziale" if manc else "conforme")
            mot.extend(manc[:4])
        if nid == "N20":
            p = [r for r in rilievi if r["codice"].startswith("P-")]
            esito = "non conforme" if any(r["livello"] == "DIFETTO" for r in p) else ("parziale" if p else "conforme")
            mot.extend(f"{r['codice']}: {r['messaggio'][:80]}" for r in p[:4]) or mot.append("nessun dato identificativo rilevato")
        if nid == "N21":
            f = [r for r in rilievi if r["codice"].startswith("F-")]
            esito = "non conforme" if any(r["codice"] == "F-GDPR" for r in f) else ("parziale" if f else "conforme")
            mot.extend(f"{r['codice']}: {r['messaggio'][:80]}" for r in f[:4]) or mot.append("nessuna citazione anomala")
        if nid == "N24":
            cc = [r for r in rilievi if r["funzione"] == "coerenza"]
            esito = "non conforme" if any(r["livello"] == "DIFETTO" for r in cc) else ("parziale" if cc else "conforme")
            mot.extend(f"{r['codice']}: {r['messaggio'][:80]}" for r in cc[:5]) or mot.append("nessuna incoerenza rilevata")
        if esito is None:
            esito = "non valutabile"
        livello = "—"
        if esito in ("non conforme", "parziale"):
            livello = liv
            if nid in ("N06", "N15", "N16"):
                livello = "prescrizione se la condizione ricorre"
            if nid == "N08" and esito == "parziale" and not any(stato_c.get(c, "") in ("non conforme", "parziale") for c in cids):
                livello = "suggerimento"
            if nid == "N19":
                livello = "prescrizione" if esito == "non conforme" else "suggerimento"
            if nid == "N20":
                livello = "prescrizione" if esito == "non conforme" else "suggerimento"
            if nid == "N21":
                livello = "prescrizione" if esito == "non conforme" else "suggerimento"
            if nid == "N24":
                livello = "prescrizione" if esito == "non conforme" else "suggerimento"
        verif.append({"id": nid, "verifica": nome, "fonte": fonte, "contenuti": cids, "esito": esito,
                      "motivazione": "; ".join(mot), "livello": livello, "azione": AZIONI_N.get(nid, "")})
    an["verifiche"] = verif
    presc, sugg = [], []
    for v in verif:
        if v["livello"].startswith("prescrizione"):
            presc.append(f"{v['id']} {v['verifica']} — esito {v['esito']} ({v['motivazione'] or 'v. lista dei contenuti'}). Fonte: {v['fonte']}. Azione: {v['azione']}"
                         + (" [solo se la condizione ricorre]" if v["livello"].endswith("ricorre") else ""))
        elif v["livello"] == "suggerimento":
            sugg.append(f"{v['id']} {v['verifica']} — esito {v['esito']} ({v['motivazione'] or 'v. lista dei contenuti'}). Azione: {v['azione']}")
    for r in rilievi:
        if r["livello"] == "DIFETTO" and r["codice"] not in ("K-CONFERMA",):
            presc.append(f"{r['codice']} [{r['funzione']}{', ' + r['sezione'] if r['sezione'] else ''}] {r['messaggio']}")
        elif r["livello"] == "AVVISO":
            sugg.append(f"{r['codice']} [{r['funzione']}{', ' + r['sezione'] if r['sezione'] else ''}] {r['messaggio']}")
        elif r["livello"] == "LACUNA":
            sugg.append(f"{r['codice']} {r['messaggio']}")
    an["prescrizioni"] = presc
    an["suggerimenti"] = sugg
    an["in_ordine"] = [f"{v['id']} {v['verifica']}" for v in verif if v["esito"] == "conforme"]
    an["non_in_ordine"] = [f"{v['id']} {v['verifica']} ({v['esito']})" for v in verif if v["esito"] in ("non conforme", "parziale")]
    n_p = sum(1 for v in verif if v["livello"].startswith("prescrizione") and v["esito"] == "non conforme")
    an["giudizio"] = "da rifare nelle parti essenziali" if n_p >= 4 else ("da integrare prima della firma" if presc else "consegnabile (salvo i suggerimenti)")
    an["conteggi"] = {"prescrizioni": len(presc), "suggerimenti": len(sugg), "conformi": len(an["in_ordine"]),
                      "difetti": sum(1 for r in rilievi if r["livello"] == "DIFETTO"), "avvisi": sum(1 for r in rilievi if r["livello"] == "AVVISO")}
    return an


def rapporto_analisi_md(an: Dict, nome: str, data: str) -> str:
    c = an["conteggi"]
    cel = lambda s: str(s or "—").replace("|", "/").replace("\n", " ")
    L = [f"# Analisi della DPIA «{an['titolo'] or nome}»", "", "| Campo | Valore |", "|---|---|",
         f"| Documento analizzato | {cel(an['titolo'] or nome)}; versione {cel(an['intestazione'].get('Versione del documento'))}; data {cel(an['intestazione'].get('Data'))} |",
         f"| Titolare del trattamento | {cel(an['intestazione'].get('Titolare del trattamento'))} |",
         f"| Formato riconosciuto | {an['formato']} |", f"| Metrica del rischio dichiarata | {cel(an['metrica'])} |",
         f"| Data dell'analisi | {data} |", "| Analista | [ruolo, non nominativo] |", "| Classificazione | USO INTERNO |",
         "| Criteri | Matrice di copertura C01-C45; verifiche normative N01-N24; art. 35-36 GDPR; WP 248 rev. 01, all. 2; provv. Garante n. 467/2018 |", "",
         "## 1. Brief", "",
         f"Giudizio automatico: **{an['giudizio']}** — {c['prescrizioni']} prescrizioni, {c['suggerimenti']} suggerimenti, {c['conformi']} verifiche conformi su {len(an['verifiche'])}; quality gate: {c['difetti']} difetti, {c['avvisi']} avvisi. Mappa di copertura {an['mappa_origine']}.",
         "", "[ANALISI: che cosa è il documento e per quale trattamento; giudizio complessivo motivato; i tre punti più rilevanti.]", "",
         "## 2. Lista di controllo dei contenuti", "", "| ID | Contenuto | Cl. | Capitolo | Stato | Evidenza | Rilievo |", "|---|---|---|---|---|---|---|"]
    for x in an["contenuti"]:
        ev = f"«{x['evidenza']}» (riga {x['riga']})" if x["evidenza"] else ("—" if not x["note"] else f"nota: {x['note']}")
        L.append(f"| {x['id']} | {cel(x['contenuto'][:70])} | {x['classe']} | {', '.join(x['capitoli']) or '—'} | {x['stato']} | {cel(ev)} | {x['rilievo']} |")
    L += ["", "## 3. Analisi del testo", "", "[ANALISI: per capitolo o per parte — specificità, motivazione, coerenza, riferimenti, leggibilità; esempi tratti dal testo.]", "",
          "## 4. Conformità normativa", "", "| ID | Verifica | Fonte | Esito | Motivazione |", "|---|---|---|---|---|"]
    for v in an["verifiche"]:
        L.append(f"| {v['id']} | {cel(v['verifica'])} | {cel(v['fonte'])} | {v['esito']} | {cel(v['motivazione'])} |")
    L += ["", "## 5. In ordine / non in ordine", "", "**In ordine.**"] + [f"- {x}" for x in an["in_ordine"]] + ["", "**Non in ordine.**"] + ([f"- {x}" for x in an["non_in_ordine"]] or ["- nessuna verifica non superata"])
    L += ["", "## 6. Suggerimenti", ""] + ([f"{i}. {s}" for i, s in enumerate(an["suggerimenti"], 1)] or ["Nessuno."])
    L += ["", "## 7. Prescrizioni", ""] + ([f"{i}. {s}" for i, s in enumerate(an["prescrizioni"], 1)] or ["Nessuna."])
    L += ["", "## Allegato — Rapporto automatico dello strumento", "", f"Strumento `dpia_tool.py analizza` v{VERSIONE}, {data}. Formato: {an['formato']}; metrica: {cel(an['metrica'])}; mappa {an['mappa_origine']}.", "",
          "| Funzione | Livello | Codice | Sezione | Riga | Rilievo |", "|---|---|---|---|---|---|"]
    for r in an["rilievi"]:
        L.append(f"| {r['funzione']} | {r['livello']} | {r['codice']} | {r['sezione']} | {r['riga'] or ''} | {cel(r['messaggio'])} |")
    L += ["", "*Il presente rapporto è un supporto metodologico e documentale e non costituisce parere legale; la responsabilità della DPIA resta del titolare del trattamento (art. 35, par. 1 GDPR).*", ""]
    return "\n".join(L)


def cmd_analizza(args) -> int:
    doc = carica_documento(args.md)
    an = analizza_documento(doc)
    data = oggi(args).isoformat()
    stem = Path(args.md).stem
    out_dir = Path(args.out) if args.out else Path(args.md).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / f"ANALISI_{stem}.md"
    scrivi(md_path, rapporto_analisi_md(an, stem, data), crlf=args.crlf)
    js_path = out_dir / f"ANALISI_{stem}.json"
    js_path.write_text(json.dumps({"file": Path(args.md).name, "data": data, "versione_strumento": VERSIONE, **an}, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    c = an["conteggi"]
    print(f"== analizza: {an['formato']}; metrica {an['metrica']}; mappa {an['mappa_origine']}")
    print(f"Giudizio automatico: {an['giudizio']} — {c['prescrizioni']} prescrizioni, {c['suggerimenti']} suggerimenti, {c['conformi']}/{len(an['verifiche'])} verifiche conformi")
    for v in an["verifiche"]:
        if v["esito"] in ("non conforme", "parziale"):
            print(f"  {v['esito']:<13} {v['id']} {v['verifica']} [{v['livello']}]")
    print(f"[ok] Rapporto: {md_path}\n[ok] JSON: {js_path}")
    return 0


# --------------------------------------------------------------------------- #
# controlla — quality gate di consegna
# --------------------------------------------------------------------------- #
def cmd_controlla(args) -> int:
    doc = carica_documento(args.md)
    if e_relazione(doc):
        rel = Relazione(doc)
        metrica, _, _ = metrica_del_documento(doc, rel)
        er = rischi_relazione(doc, rel, metrica, stampa=False)
        esiti = [valida_relazione(doc, rel), coerenza_relazione(doc, rel, metrica, er), er, fonti(doc), riservatezza(doc),
                 copertura(doc, rel)]
        modalita = "C (relazione specialistica)"
    else:
        esiti = [valida(doc), coerenza(doc), fonti(doc), riservatezza(doc)]
        # rischi come esito sintetico
        er = Esito("rischi")
        for r in estrai_rischi(doc):
            if None in (r.get("g"), r.get("p")):
                continue
            if r.get("g_res") is not None and r.get("p_res") is not None and r["g_res"] >= 3 and r["p_res"] >= 3:
                er.aggiungi("AVVISO", "R-ART36", f"{r['nome']}: rischio residuo G{r['g_res']}/P{r['p_res']} raggiunge la soglia art. 36")
        esiti.insert(2, er)
        modalita = "A (template CNIL)"
    tot_d = sum(len(e.difetti()) for e in esiti)
    tot_a = sum(len(e.avvisi()) for e in esiti)
    tot_l = sum(len(e.lacune()) for e in esiti)
    print(f"#### QUALITY GATE DI CONSEGNA — {Path(args.md).name} [modalità {modalita}]: {tot_d} difetti, {tot_a} avvisi, {tot_l} lacune")
    for e in esiti:
        e.stampa()
    verdetto = "PRONTA PER LA FIRMA (salvo lacune dichiarate)" if tot_d == 0 else "NON CONSEGNABILE: correggere i difetti"
    print(f"#### Verdetto: {verdetto}")
    if args.json:
        Path(args.json).write_text(json.dumps({
            "file": Path(args.md).name, "data": oggi(args).isoformat(), "versione_strumento": VERSIONE, "modalita": modalita,
            "difetti": tot_d, "avvisi": tot_a, "lacune": tot_l, "verdetto": verdetto,
            "funzioni": [e.come_dict() for e in esiti]}, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        print(f"[ok] Rapporto JSON: {args.json}")
    if args.md_out:
        righe = [f"## Rapporto del quality gate di consegna — {Path(args.md).name}",
                 f"Generato il {oggi(args).isoformat()} con `dpia_tool.py controlla` v{VERSIONE}. "
                 f"Difetti: {tot_d}; avvisi: {tot_a}; lacune: {tot_l}. **{verdetto}**", "",
                 "| Funzione | Livello | Codice | Sezione | Riga | Rilievo |", "|---|---|---|---|---|---|"]
        for e in esiti:
            for r in e.rilievi:
                if r["livello"] != "INFO":
                    righe.append(f"| {e.funzione} | {r['livello']} | {r['codice']} | {r['sezione']} | {r['riga'] or ''} | {r['messaggio'].replace('|', '/')} |")
        scrivi(Path(args.md_out), "\n".join(righe) + "\n", crlf=args.crlf)
        print(f"[ok] Rapporto Markdown: {args.md_out}")
    return 1 if tot_d else 0


# --------------------------------------------------------------------------- #
def _json_out(args, e: Esito) -> None:
    if getattr(args, "json", None):
        Path(args.json).write_text(json.dumps(e.come_dict(), ensure_ascii=False, indent=2, default=str), encoding="utf-8")


def costruisci_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="dpia_tool.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"dpia_tool {VERSIONE}")
    sub = ap.add_subparsers(dest="comando", required=True)

    def comune(p, md=True):
        if md:
            p.add_argument("md", help="File DPIA in Markdown")
        p.add_argument("--json", help="Salva l'esito in JSON", default=None)
        p.add_argument("--oggi", help="Data di riferimento ISO (default: oggi) — per riproducibilità", default=None)
        p.add_argument("--crlf", action="store_true", help="Scrive i file di output con line ending CRLF")

    p = sub.add_parser("init", help="Crea il fascicolo da template")
    p.add_argument("nome", help="Nome sintetico del trattamento")
    p.add_argument("--titolare", default=None)
    p.add_argument("--redatto-da", dest="redatto_da", default=None, help="Ruolo del compilatore (non nominativo)")
    p.add_argument("--dpo", default=None, help="Contatto istituzionale del DPO")
    p.add_argument("--classificazione", default="USO INTERNO")
    p.add_argument("--taglio", choices=("essenziale", "completa"), default="completa")
    p.add_argument("--profilo", choices=("it",), default=None, help="Profilo di compilazione (it = Ufficio IT)")
    p.add_argument("--out", default=None, help="Cartella di destinazione")
    p.add_argument("--forza", action="store_true")
    comune(p, md=False)
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("avanzamento", help="Percentuale di completamento per sezione"); comune(p); p.set_defaults(func=cmd_avanzamento)
    p = sub.add_parser("valida", help="Completezza del documento"); comune(p); p.set_defaults(func=cmd_valida)
    p = sub.add_parser("coerenza", help="Coerenza interna"); comune(p); p.set_defaults(func=cmd_coerenza)
    p = sub.add_parser("rischi", help="Livelli di rischio e soglia art. 36"); comune(p)
    p.add_argument("--json-mappa", dest="json_mappa", default=None, help="Salva il JSON per genera_dpia.py --rischi")
    p.set_defaults(func=cmd_rischi)
    p = sub.add_parser("fonti", help="Verifica delle citazioni"); comune(p)
    p.add_argument("--marca", default=None, help="Salva una copia con [FONTE DA VERIFICARE] sulle citazioni non in base")
    p.set_defaults(func=cmd_fonti)
    p = sub.add_parser("riservatezza", help="Scansione di dati identificativi"); comune(p)
    p.add_argument("--nomi", default=None, help="File di testo con i nomi da cercare (uno per riga)")
    p.set_defaults(func=cmd_riservatezza)
    p = sub.add_parser("registro", help="Estratto per il registro art. 30"); comune(p)
    p.add_argument("--out", default=None); p.set_defaults(func=cmd_registro)
    p = sub.add_parser("scadenzario", help="Piano d'azione in CSV e ICS"); comune(p)
    p.add_argument("--out", default=None); p.set_defaults(func=cmd_scadenzario)
    p = sub.add_parser("confronta", help="Differenze tra due versioni")
    p.add_argument("vecchia"); p.add_argument("nuova"); p.add_argument("--out", default=None)
    comune(p, md=False); p.set_defaults(func=cmd_confronta)
    p = sub.add_parser("log-compliance", help="Profilo Ufficio IT: conformità della conservazione dei log")
    p.add_argument("inventario", help="Inventario dei log (Markdown con tabella «Servizio…» o CSV con ';')")
    p.add_argument("--out", default=None); p.add_argument("--datore", default=None, help="Denominazione del datore di lavoro per la bozza di accordo")
    comune(p, md=False); p.set_defaults(func=cmd_log_compliance)
    p = sub.add_parser("copertura", help="Modalità C: verifica o propone la mappa di copertura (C01-C45)"); comune(p)
    p.add_argument("--proponi", action="store_true", help="Propone la mappa per indicatori lessicali e titoli (stato «da confermare»)")
    p.add_argument("--da-template", dest="da_template", action="store_true", help="Genera la mappa per una DPIA sul template CNIL (Modalità A)")
    p.add_argument("--out", default=None, help="File Markdown di destinazione della mappa proposta")
    p.set_defaults(func=cmd_copertura)
    p = sub.add_parser("analizza", help="Modalità D: analisi di una DPIA esistente (rapporto ANALISI_<nome>.md + JSON)"); comune(p)
    p.add_argument("--out", default=None, help="Cartella di destinazione del rapporto")
    p.set_defaults(func=cmd_analizza)
    p = sub.add_parser("controlla", help="Quality gate di consegna (valida+coerenza+rischi+fonti+riservatezza; +copertura in Modalità C)"); comune(p)
    p.add_argument("--md-out", dest="md_out", default=None, help="Salva il rapporto in Markdown")
    p.set_defaults(func=cmd_controlla)
    return ap


def main(argv=None) -> int:
    ap = costruisci_parser()
    args = ap.parse_args(argv)
    try:
        return args.func(args)
    except SystemExit:
        raise
    except Exception as exc:  # errore d'uso o file malformato
        print(f"Errore: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
