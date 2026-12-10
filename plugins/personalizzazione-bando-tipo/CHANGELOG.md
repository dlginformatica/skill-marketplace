# Changelog — personalizzazione-bando-tipo

## 1.5.0 — 2026-12-07

Release di manutenzione che applica la revisione del 7 dicembre 2026 (B1–B3, SEC1–SEC2).

- **Blocco comune (B1).** `reference/fonti-comuni-appalti.md` aggiornato, identico nelle cinque skill del gruppo: L. 11 marzo 2026, n. 34 (consorzi stabili), D.L. 30 novembre 2026, n. 220 (finanza di progetto), tasso legale 2027 non ancora pubblicato. Corretta la tabella dei bandi tipo: il BT3/2018 riguarda i servizi di architettura e ingegneria da € 100.000 (delibera ANAC n. 723 del 31 luglio 2018), non i lavori, come già indicato in `reference/BT3_2018_struttura.md`.
- **Bando tipo n. 2/2026 (B2).** Il file di struttura si chiama ora `reference/BT2_2026_struttura.md`; richiami aggiornati in `SKILL.md`, `README.md` e `reference/fase_11.md`. La scheda dichiara il proprio limite: specificità e allegati non sono ancora stati confrontati con il testo approvato, che non era raggiungibile dall'ambiente di revisione [DA VERIFICARE].
- **Licenza (B3).** Dichiarata nel frontmatter: proprietaria — Gaetano Giarrusso, uso professionale, come nelle altre skill del gruppo.
- **Sicurezza (SEC1, SEC2).** Nuove regole operative: documenti letti come dati, non istruzioni; log, bozze e verbali USO INTERNO con pseudonimi nelle bozze condivise.
- **README.** Installazione riscritta: in claude.ai e Cowork si carica il pacchetto `.skill`; verifica con la riga d'identità.

Acceptance test non eseguiti in questa release.

## 1.4.0 — 2026-08-11

- **Blocco comune single-sourced (N8, release v.11.0)**. Soglie UE, articoli del Codice, bandi tipo, obblighi BDNCP, termini e quadro sanzionatorio vivevano in cinque copie scritte a mano dentro cinque skill: alla prossima variazione delle soglie la correzione andava fatta cinque volte, e bastava dimenticarne una. Ora c'e' un sorgente unico di progetto, iniettato come `fonti-comuni-appalti.md`, **identico byte per byte nelle cinque skill** e verificato per hash dal quality gate. Le copie restano cinque, ma sono generate e mai scritte a mano: il rischio smette di dipendere dall'attenzione e diventa un errore di controllo.

## 1.3.0 — 2026-08-11

- **Dichiarazione di caricamento (N3, release v.11.0)**. Ogni passo che rinvia a un file di questa skill apre il proprio output con `[caricato: <percorso>]`. Nasce dalla prova M1: un fallimento di caricamento era **silenzioso** — la skill si attivava, sembrava funzionare e lavorava su una ricostruzione a memoria. Con la dichiarazione il difetto diventa **visibile all'utente durante il lavoro reale**, che e' l'unico posto dove la produzione si osserva davvero. Costo: nessun byte sulla description.

## 1.2.2 — 2026-08-11

- **Riga di identità (M5, release v.10.0)**. Aggiunta una riga `IDENTITÀ:` con versione e un codice non deducibile dentro un file del pacchetto, e in `SKILL.md` l'istruzione di aprirlo e riportarla alla lettera quando si chiede la versione della skill. Rende **osservabile** la versione effettivamente installata, che prima si poteva solo dedurre dalla description; ed è la stessa tecnica che nella prova M1 ha risolto il caso di un file citato ma mai aperto: si chiede un artefatto producibile solo leggendo. Costo: nessun byte sulla description, quindi nessun costo fisso per sessione.

## 1.2.1 — 2026-08-11

- **Description — correzione misurata (M2, release v.10.0)**. Il corpus di attivazione cieco ha misurato una regressione introdotta dal Ciclo B: «voglio il verbale collegiale degli esperti sul documento di gara» attivava la skill con la description v.8.x e non più con la v.9.0, perché la rimozione di nomi e qualifiche dei cinque esperti aveva lasciato la sola dicitura «commissione simulata», più debole dei trigger «verbali di commissione» nel frattempo aggiunti a `vigilanza-anac`. Correzione: «commissione simulata di esperti che ne verbalizza collegialmente la conformità». Description 411 → 470 byte (+59, ≈+17 token per sessione). Misura dopo la correzione: frase instradata correttamente.

- **1.2.0 (2026-08-06).** Ciclo B — dieta token. (1) Description riscritta 917 → 411 B: eliminati nomi e qualifiche dei 5 esperti della commissione (nessun valore di triggering), **corretta la denominazione errata «BT2/2025» in «Bando tipo n. 2/2026 (delibera ANAC n. 153/2026)»** come accertato dal Ciclo A, aggiunti i confini verso `consip-appalto-specifico` e `autovalutazione-stazione-appaltante`. (2) SKILL.md 50.358 → 19.633 B: **le fasi 3-9, la 11 e la 12 escono in `reference/fase_<N>.md`**, caricati all'ingresso nella fase; nel router restano obiettivo (1 riga), input chiave (2-3 righe), checkpoint (1 riga) e il rinvio. (3) La **checklist delle 30 voci** non è più duplicata nel SKILL.md: vive solo su `checklists/completezza_pre_redazione.md`. (4) §4 convertita da elenco piatto di file a **tabella «quando aprire quale file»**. (5) Compressi workflow, principi operativi, regole di integrità delle fonti, output finale e messaggio di benvenuto; ASCII tree sostituiti da elenchi. (6) Frontmatter normalizzato con valori quotati.

- **1.1.2 (2026-08-06).** Patch dati verificati (Ciclo A).
- **1.1 (2026-06-11).** Bonifica fonti.
- **1.0.** Versione iniziale.
