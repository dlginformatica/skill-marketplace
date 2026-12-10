# Changelog — graphify-cowork

## 2.0.0 — 2026-12-07

Prima versione numerata del port (la numerazione della skill è indipendente da quella di graphifyy). Applica la revisione del 7 dicembre 2026 (B1–B5, SEC1–SEC4).

- **Licenza (B1).** Riscontrata sul repository: l'opera di origine è sotto Apache-2.0, non MIT come ipotizzato dalla revisione; la scheda di catalogo era corretta. Aggiunto al pacchetto il testo integrale in `LICENSE` (copia del file del repository al commit `da1245e`) e `license: Apache-2.0` nel frontmatter.
- **Versione fissata (B2, SEC1).** Installazione di `graphifyy[pdf,svg]==0.9.125`, la versione portata, con controllo che reinstalla la versione fissata se ne trova un'altra; `python-docx>=1.1,<2`, `openpyxl>=3.1,<4`. Su PyPI al 2026-12-07 l'ultima è la 0.9.127: l'aggiornamento del port richiede di confrontare la `SKILL.md` di origine e resta da fare.
- **Upstream (B3).** Il repository di riferimento è `Graphify-Labs/graphify`; `safishamsi/graphify` vi rimanda (stesso commit `da1245e` al 2026-12-07).
- **Struttura (B4).** Sottocomandi e integrazioni (`--update`, `--cluster-only`, `query`, `add`, `--watch`, hook di commit, CLAUDE.md, Graphify Cloud) spostati in `references/subcommands.md`: `SKILL.md` passa da 56.248 a circa 48.000 byte. Il flusso principale (passi 0–10) resta nel file perché ogni esecuzione lo percorre per intero.
- **Metadati (B5).** Versione, upstream, riga d'identità e blocco «Identità della copia installata».
- **Archivi (SEC3).** Prima di estrarre `corpus.tgz` si rifiutano percorsi assoluti o con `..`; estrazione con `--no-same-owner --no-same-permissions`. Prova: archivio regolare estratto (1 file), archivio con `../evil` rifiutato e nulla scritto fuori dalla cartella.
- **Credenziali (SEC2).** Invariato: divieto di stampare URI e credenziali di Neo4j e FalkorDB.
- **Attività pianificata (SEC4).** Creata solo su richiesta dell'utente e dopo avergli mostrato cartella, frequenza e azione.
