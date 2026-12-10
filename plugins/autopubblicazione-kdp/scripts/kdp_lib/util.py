"""Funzioni di servizio comuni: percorsi della skill, I/O testuale, Pandoc, hash, rapporti."""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parents[2]
TEMPLATE_DIR = SKILL_DIR / "templates"
FONT_DIR = SKILL_DIR / "assets" / "fonts"
DATI_DIR = SKILL_DIR / "dati"


class ErroreKDP(Exception):
    """Errore bloccante con messaggio leggibile dall'autore."""


# ---------------------------------------------------------------- I/O testuale
def leggi_testo(p: Path) -> str:
    data = Path(p).read_bytes()
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ErroreKDP(f"Codifica non riconosciuta: {p}")


def scrivi_testo(p: Path, testo: str) -> Path:
    """Scrive UTF-8 senza BOM con fine riga LF (pipeline multipiattaforma)."""
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(testo)
    return p


def carica_yaml(p: Path) -> dict:
    return yaml.safe_load(leggi_testo(p)) or {}


def salva_yaml(p: Path, dati: dict) -> Path:
    return scrivi_testo(p, yaml.safe_dump(normalizza_valori(dati), allow_unicode=True, sort_keys=False, width=100))


def salva_json(p: Path, dati) -> Path:
    return scrivi_testo(p, json.dumps(dati, ensure_ascii=False, indent=2, default=str))


def normalizza_valori(x):
    """Converte date e altri tipi YAML non JSON in stringhe ISO, ricorsivamente."""
    if isinstance(x, dict):
        return {k: normalizza_valori(v) for k, v in x.items()}
    if isinstance(x, list):
        return [normalizza_valori(v) for v in x]
    if isinstance(x, (_dt.date, _dt.datetime)):
        return x.isoformat()
    return x


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for blocco in iter(lambda: fh.read(1 << 20), b""):
            h.update(blocco)
    return h.hexdigest()


def oggi() -> str:
    return _dt.date.today().isoformat()


def slug(testo: str, massimo: int = 48) -> str:
    t = unicodedata.normalize("NFKD", testo).encode("ascii", "ignore").decode()
    t = re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-").lower()
    return (t[:massimo].rstrip("-")) or "libro"


def unisci_default(base: dict, sopra: dict) -> dict:
    """Unione ricorsiva: i valori di `sopra` prevalgono; le chiavi mancanti prendono il default."""
    risultato = dict(base)
    for k, v in (sopra or {}).items():
        if isinstance(v, dict) and isinstance(risultato.get(k), dict):
            risultato[k] = unisci_default(risultato[k], v)
        else:
            risultato[k] = v
    return risultato


# ---------------------------------------------------------------- tipografia
def tipografia(testo: str, virgolette: str = "caporali") -> str:
    """Normalizzazione tipografica di stringhe brevi (titoli, colophon, quarta).
    Apostrofi dritti → ’ ; puntini → … ; virgolette doppie dritte → «» o “” secondo stile."""
    if not testo:
        return testo
    t = testo.replace("...", "…")
    t = re.sub(r"(?<=\w)'(?=\w)", "’", t)
    t = re.sub(r"(?<=\w)'", "’", t)            # po' , de'
    if virgolette in ("caporali", "alte"):
        apre, chiude = ("«", "»") if virgolette == "caporali" else ("“", "”")
        parti = t.split('"')
        if len(parti) % 2 == 1 and len(parti) > 1:
            t = "".join(p + (apre if i % 2 == 0 else chiude) if i < len(parti) - 1 else p
                        for i, p in enumerate(parti))
    return t


IMMAGINE_MD = re.compile(r"!\[([^\]]*)\]\(\s*<?([^)>\n]+?)>?(?:\s+[\"'][^)]*[\"'])?\s*\)")


def immagini_markdown(md: str) -> list[tuple[str, str]]:
    """(testo alternativo, percorso) di ogni immagine Markdown, anche con spazi nel percorso."""
    return [(m.group(1), m.group(2).strip()) for m in IMMAGINE_MD.finditer(md)]


_SCHEMA_URL = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")   # http:, file:, data:, C: (unità Windows)


def immagine_esterna(percorso: str) -> str | None:
    """Motivo per cui il percorso di un'immagine esce dalla cartella sorgente/ del progetto, oppure None.

    Il manoscritto è un dato non fidato: un riferimento assoluto, a un URL o con «..» farebbe leggere
    (e incorporare nel libro) file estranei al progetto, o scrivere fuori dalla cartella di lavoro."""
    p = (percorso or "").strip().replace("\\", "/")
    if _SCHEMA_URL.match(p) or p.startswith("//"):
        return "URL o unità esterna"
    if p.startswith("/"):
        return "percorso assoluto"
    if any(seg == ".." for seg in p.split("/")):
        return "percorso che risale fuori dal progetto"
    return None


# ---------------------------------------------------------------- Pandoc
def trova_pandoc() -> str:
    """Preferisce il Pandoc incluso in pypandoc_binary (stessa versione su Windows e Linux)."""
    try:
        import pypandoc  # type: ignore
        percorso = pypandoc.get_pandoc_path()
        if percorso and Path(percorso).exists():
            return str(percorso)
    except Exception:
        pass
    sistema = shutil.which("pandoc")
    if sistema:
        return sistema
    raise ErroreKDP("Pandoc non trovato: eseguire `pip install pypandoc_binary` oppure installare Pandoc.")


def pandoc(*argomenti: str, cwd: Path | None = None) -> str:
    cmd = [trova_pandoc(), *argomenti]
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise ErroreKDP(f"Pandoc ha restituito un errore:\n{r.stderr.strip()}")
    return r.stdout


def versione_pandoc() -> str:
    try:
        return pandoc("--version").splitlines()[0]
    except Exception as exc:  # pragma: no cover
        return f"non disponibile ({exc})"


# ---------------------------------------------------------------- rapporti
LIVELLI = {"OK": 0, "INFO": 1, "AVVISO": 2, "ERRORE": 3}


@dataclass
class Esito:
    livello: str
    codice: str
    messaggio: str
    dettaglio: str = ""


@dataclass
class Rapporto:
    titolo: str
    esiti: list[Esito] = field(default_factory=list)

    def aggiungi(self, livello: str, codice: str, messaggio: str, dettaglio: str = "") -> None:
        assert livello in LIVELLI, livello
        self.esiti.append(Esito(livello, codice, messaggio, dettaglio))

    def ok(self, codice, messaggio, dettaglio=""):
        self.aggiungi("OK", codice, messaggio, dettaglio)

    def info(self, codice, messaggio, dettaglio=""):
        self.aggiungi("INFO", codice, messaggio, dettaglio)

    def avviso(self, codice, messaggio, dettaglio=""):
        self.aggiungi("AVVISO", codice, messaggio, dettaglio)

    def errore(self, codice, messaggio, dettaglio=""):
        self.aggiungi("ERRORE", codice, messaggio, dettaglio)

    @property
    def peggiore(self) -> str:
        if not self.esiti:
            return "OK"
        return max(self.esiti, key=lambda e: LIVELLI[e.livello]).livello

    def conteggi(self) -> dict:
        c = {k: 0 for k in LIVELLI}
        for e in self.esiti:
            c[e.livello] += 1
        return c

    def markdown(self, livello_titolo: int = 2) -> str:
        h = "#" * livello_titolo
        c = self.conteggi()
        righe = [f"{h} {self.titolo}", "",
                 f"Esito complessivo: **{self.peggiore}** — errori {c['ERRORE']}, avvisi {c['AVVISO']}, "
                 f"informazioni {c['INFO']}, controlli superati {c['OK']}.", "",
                 "| Esito | Codice | Controllo | Dettaglio |", "|---|---|---|---|"]
        for e in sorted(self.esiti, key=lambda e: -LIVELLI[e.livello]):
            det = e.dettaglio.replace("|", "\\|").replace("\n", " ")
            mes = e.messaggio.replace("|", "\\|")
            righe.append(f"| {e.livello} | {e.codice} | {mes} | {det} |")
        return "\n".join(righe) + "\n"

    def stampa(self) -> None:
        for e in sorted(self.esiti, key=lambda e: -LIVELLI[e.livello]):
            extra = f" — {e.dettaglio}" if e.dettaglio else ""
            print(f"[{e.livello:6}] {e.codice}: {e.messaggio}{extra}")


def avviso_console(msg: str) -> None:
    print(f"[AVVISO] {msg}", file=sys.stderr)
