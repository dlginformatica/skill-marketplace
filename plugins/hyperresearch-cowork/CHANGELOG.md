# Changelog — hyperresearch-cowork

## 1.1.0 — 2026-12-07

Prima versione numerata dell'adattamento (la versione di riferimento della pipeline resta 0.13.3). Applica la revisione del 7 dicembre 2026 (B1–B4, SEC1–SEC4).

- **Versioni fissate (B1, SEC2).** `hyperresearch[crawl4ai]==0.13.3` (ultima su PyPI al 2026-12-07) e `uv>=0.5,<1`; anche il ripiego senza crawl4ai è fissato.
- **Metadati (B2).** Licenza (MIT dell'opera di origine), versione, upstream con commit, riga d'identità e blocco «Identità della copia installata».
- **Backup (B3).** Il pacchetto è in `rilasci/1.1.0/` nel catalogo e nella cartella di progetto.
- **Confini (B4).** La description limita l'uso alle ricerche lunghe con archivio persistente e rinvia a `ricerca-internet` o `deep-research` per le altre.
- **Injection (SEC1).** Il principio 4 vale per ogni pagina, PDF e risultato letto da qualunque passo, anche fuori dai tag `untrusted-source`.
- **Email di contatto (SEC3).** Indirizzo di servizio o d'ufficio indicato dall'utente, mai una casella personale; senza indirizzo Unpaywall non si interroga.
- **Cartella di lavoro (SEC4).** `$RICERCA`, per default `./ricerca` nella cartella del progetto, invece di `~/ricerca`.
- **WebRouter senza chiave (4.4).** Non valutato in questa release: resta per la prossima versione della pipeline.

---

IDENTITÀ: hyperresearch-cowork v1.1.0 — codice 5921F8 — gate 2026-12-07
