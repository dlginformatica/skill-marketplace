"""Progetto editoriale: percorsi, configurazione (libro.yaml) e parametri KDP datati."""
from __future__ import annotations

import datetime as _dt
from pathlib import Path

from .util import (DATI_DIR, TEMPLATE_DIR, ErroreKDP, carica_yaml, normalizza_valori, salva_yaml, slug,
                   tipografia, unisci_default)

GIORNI_VALIDITA_PARAMETRI = 120


class Progetto:
    """Cartella di lavoro di un libro.

    Struttura:
      libro.yaml                 scheda del libro (fonte di verità)
      sorgente/manoscritto.md    forma canonica del testo (+ media/)
      sorgente/originale/        copia intatta del file consegnato dall'autore
      lavoro/                    intermedi di compilazione (rigenerabili)
      uscita/                    file finali per KDP, suddivisi per formato
    """

    def __init__(self, cartella: str | Path):
        self.dir = Path(cartella).expanduser().resolve()
        self.file_cfg = self.dir / "libro.yaml"
        base = carica_yaml(TEMPLATE_DIR / "libro.yaml")
        utente = carica_yaml(self.file_cfg) if self.file_cfg.exists() else {}
        self.cfg = normalizza_valori(unisci_default(base, utente))

    # ---------------------------------------------------------------- percorsi
    @property
    def sorgente(self) -> Path:
        return self.dir / "sorgente"

    @property
    def manoscritto(self) -> Path:
        return self.sorgente / "manoscritto.md"

    @property
    def lavoro(self) -> Path:
        return self.dir / "lavoro"

    @property
    def uscita(self) -> Path:
        return self.dir / "uscita"

    def cartella_uscita(self, nome: str) -> Path:
        p = self.uscita / nome
        p.mkdir(parents=True, exist_ok=True)
        return p

    def cartella_lavoro(self, nome: str) -> Path:
        p = self.lavoro / nome
        p.mkdir(parents=True, exist_ok=True)
        return p

    # ---------------------------------------------------------------- dati del libro
    @property
    def libro(self) -> dict:
        return self.cfg["libro"]

    @property
    def stile(self) -> dict:
        return self.cfg["stile"]

    @property
    def kdp(self) -> dict:
        return self.cfg["kdp"]

    @property
    def virgolette(self) -> str:
        return self.stile.get("virgolette", "caporali")

    def t(self, testo: str) -> str:
        """Applica la normalizzazione tipografica coerente con lo stile del progetto."""
        return tipografia(testo or "", self.virgolette)

    @property
    def titolo(self) -> str:
        return self.t(self.libro.get("titolo", "").strip())

    @property
    def sottotitolo(self) -> str:
        return self.t((self.libro.get("sottotitolo") or "").strip())

    @property
    def autore(self) -> str:
        a = self.libro.get("autore", {}) or {}
        esplicito = (a.get("nome_in_copertina") or "").strip()
        if esplicito:
            return self.t(esplicito)
        return self.t(" ".join(x for x in [(a.get("nome") or "").strip(), (a.get("cognome") or "").strip()] if x))

    @property
    def titolare_diritti(self) -> str:
        return self.t((self.cfg["diritti"].get("titolare") or "").strip() or self.autore)

    @property
    def anno(self) -> int:
        return int(self.libro.get("anno") or _dt.date.today().year)

    @property
    def slug(self) -> str:
        return slug(self.libro.get("titolo") or self.dir.name)

    @property
    def lingua(self) -> str:
        return (self.libro.get("lingua") or "it").lower()

    def formato_attivo(self, formato: str) -> bool:
        if formato == "ebook":
            return bool(self.kdp["ebook"].get("attivo", True))
        return bool(self.kdp[formato].get("attivo", True))

    def salva(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        salva_yaml(self.file_cfg, self.cfg)

    def mancanti(self) -> list[str]:
        """Campi necessari alla pubblicazione ancora vuoti (per la scheda e la verifica)."""
        m = []
        if not self.libro.get("titolo"):
            m.append("libro.titolo")
        if not self.autore:
            m.append("libro.autore")
        if not (self.libro.get("descrizione") or "").strip():
            m.append("libro.descrizione")
        if not self.kdp.get("parole_chiave"):
            m.append("kdp.parole_chiave")
        if not self.kdp.get("categorie"):
            m.append("kdp.categorie")
        if self.formato_attivo("ebook") and not self.kdp["ebook"].get("prezzo_eur_iva_inclusa"):
            m.append("kdp.ebook.prezzo_eur_iva_inclusa")
        if self.formato_attivo("ebook") and self.kdp["ebook"].get("kdp_select") is None:
            m.append("kdp.ebook.kdp_select (decisione dell'autore)")
        for f in ("flessibile", "rigida"):
            if self.formato_attivo(f) and not self.kdp[f].get("prezzo_eur_iva_esclusa"):
                m.append(f"kdp.{f}.prezzo_eur_iva_esclusa")
        if self.formato_attivo("flessibile") or self.formato_attivo("rigida"):
            if not (self.libro.get("quarta_di_copertina") or "").strip():
                m.append("libro.quarta_di_copertina")
        return m


# -------------------------------------------------------------------- parametri KDP
class ParametriKDP:
    """Parametri tecnici ed economici di KDP, verificati alla fonte e datati."""

    def __init__(self, percorso: Path | None = None):
        self.percorso = percorso or (DATI_DIR / "kdp-parametri.yaml")
        if not self.percorso.exists():
            raise ErroreKDP(f"File dei parametri KDP mancante: {self.percorso}")
        self.d = carica_yaml(self.percorso)

    @property
    def data_verifica(self) -> _dt.date:
        return _dt.date.fromisoformat(str(self.d["meta"]["data_verifica"]))

    def giorni_dalla_verifica(self, oggi: _dt.date | None = None) -> int:
        return ((oggi or _dt.date.today()) - self.data_verifica).days

    def obsoleti(self) -> bool:
        return self.giorni_dalla_verifica() > GIORNI_VALIDITA_PARAMETRI

    def __getitem__(self, chiave):
        return self.d[chiave]

    def get(self, chiave, default=None):
        return self.d.get(chiave, default)


def nuovo_progetto(cartella: Path) -> Progetto:
    p = Progetto(cartella)
    for sub in ("sorgente/originale", "lavoro", "uscita"):
        (p.dir / sub).mkdir(parents=True, exist_ok=True)
    if not p.file_cfg.exists():
        p.salva()
    return p


def descrivi_slug(p: Progetto) -> str:
    return slug(p.libro.get("titolo") or p.dir.name)


__all__ = ["Progetto", "ParametriKDP", "nuovo_progetto", "GIORNI_VALIDITA_PARAMETRI", "salva_yaml"]
