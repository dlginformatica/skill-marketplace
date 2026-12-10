# Acceptance test — autovalutazione-stazione-appaltante

Batteria di collaudo della skill. Si legge in sede di revisione o rilascio di versione, non durante l'autovalutazione di una procedura.

**Test 1 — Checklist ex ante per procedura aperta OEPV.** Input: fabbisogno, importo, bozza di bando con requisiti. Output atteso: checklist con classificazione GREEN/YELLOW/RED per ciascun aspetto, azioni correttive per i punti non verdi.

**Test 2 — Autoverifica ex post di aggiudicazione.** Input: verbali completi, provvedimento di aggiudicazione, esito verifica requisiti. Output atteso: autoverifica con segnalazione dei punti di debolezza e confronto con i criteri di controllo ANAC.

**Test 3 — Simulazione controllo ANAC su procedura negoziata.** Input: determina, inviti, offerte, aggiudicazione. Output atteso: simulazione dell'esame che ANAC condurrebbe, identificazione delle red flags probabili, raccomandazioni.

**Test 4 — Determina a contrarre completa.** Input: fabbisogno, analisi di mercato, scelta procedura e criterio. Output atteso: determina strutturata con tutti gli elementi, motivazione della scelta, indicazione del RUP e della copertura finanziaria.

**Test 5 — Sezione PTPCT appalti per ente PNRR.** Input: organigramma, processi a rischio, storico degli appalti. Output atteso: sezione PTPCT personalizzata con misure specifiche, indicatori misurabili, responsabili e scadenze.

**Test 6 — Non attivazione (negativo).** Input: i cinque prompt della sezione 11 di `SKILL.md` («Prompt che attivano e prompt che non attivano») che non devono attivare la skill. Output atteso: non attivazione o fuori-perimetro dichiarato con indirizzamento corretto. Criterio: 5 su 5.

**Criteri di superamento misurabili.** Quattro dimensioni (completezza; correttezza normativa con stati di verifica; classificazione G/Y/R motivata; attuabilità delle azioni correttive), punteggio 0-2 ciascuna. Soglia del singolo test: ≥ 7/8 senza alcuno 0. Rilascio: 6 su 6; regressione verificata.
