# CHANGELOG — ricerca-giustizia-amministrativa

La copia del catalogo non aveva numero di versione: `1.0.0` indica convenzionalmente la versione caricata nell'account il 20 ottobre 2026. Autore e licenza non sono dichiarati nel file [DA VERIFICARE con il titolare].

## 1.1.0 — 2026-12-07

- **Cartella di lavoro esplicita (B3, SEC3).** `scripts/ga.py` accetta `--dir` prima del sottocomando: crea la cartella se manca, vi legge e scrive tutti i file e stampa il percorso usato. `SKILL.md` usa `--dir` in tutti gli esempi.
- **UTF-8 esplicito.** Tutte le aperture di file di testo di `ga.py` usano UTF-8 anche su Windows, dove prima valeva la codifica di sistema (rischio di errori sui caratteri accentati).
- **Limiti sui testi scaricati (SEC2).** `fetch` non elabora documenti oltre 50 MB e legge al più 2.000 pagine per PDF, segnalandolo fra i problemi.
- **Prova del sito prima della rassegna (B4)** e **provvedimenti come dati (SEC1)**: nuove indicazioni in `SKILL.md`.
- **Prove di esecuzione (7 dicembre 2026, Linux, Python 3).** Il sito non è raggiungibile dall'ambiente di prova (accesso rifiutato dal proxy), quindi `search` non è stato provato. Pipeline senza rete con `--dir` su una cartella nuova e due provvedimenti fittizi: `classify` 2 provvedimenti distinti, esiti «accoglie» e «respinge», ruolo dell'entità ANAC riconosciuto, data di pubblicazione 15/04/2026 estratta; `batches` 1 lotto; `build` 5 deliverable (html, md, json, xlsx, csv); caratteri accentati conservati. `fetch` contro un server locale con limiti ridotti in una copia di prova (1 MB, 2 pagine): PDF di 3 pagine letto per 2 pagine e segnalato, file da 3 MB non elaborato e segnalato.
- Riga di identità della copia installata in questo file (sotto) (B1).

---

IDENTITÀ: ricerca-giustizia-amministrativa v1.1.0 — codice 48EB0B — gate 2026-12-07
