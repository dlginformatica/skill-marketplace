# Acceptance test — trasparenza-anac

Batteria di collaudo della skill. Si legge in sede di revisione o rilascio di versione, non durante un'attività di vigilanza.

**Test 1 — Verifica obblighi di pubblicazione su campione.** Input: URL del sito istituzionale di un ente, elenco degli obblighi da verificare, schema ANAC applicabile. Output atteso: scheda di verifica con matrice di conformità obbligo per obbligo, classificazione delle criticità, azioni raccomandate.

**Test 2 — Contestazione inadempimento art. 14.** Input: assenza di pubblicazione dati reddituali di un titolare di incarico dirigenziale, documentazione della verifica. Output atteso: contestazione formale con indicazione dell'obbligo violato, termine per l'adempimento, avvertimento delle conseguenze sanzionatorie.

**Test 3 — Ordine di pubblicazione ex art. 45.** Input: persistente inadempimento dopo contestazione, documentazione del contraddittorio. Output atteso: ordine di pubblicazione motivato con termine perentorio, avvertimento della segnalazione alla Corte dei conti e all'ufficio di disciplina.

**Test 4 — Parere interpretativo su accesso civico generalizzato.** Input: questione interpretativa sui limiti dell'accesso civico in materia di contratti pubblici. Output atteso: nota interpretativa con analisi delle fonti, orientamenti ANAC precedenti, bilanciamento con privacy, raccomandazione.

**Test 5 — Monitoraggio conformità schemi ANAC su ente PNRR.** Input: ente titolare di interventi PNRR, griglie di rilevazione OIV, stato della sezione AT. Output atteso: rapporto di monitoraggio con confronto tra obblighi, dati pubblicati e schemi ANAC, segnalazione delle carenze critiche per il PNRR.

**Test 6 — Non attivazione (negativo).** Input: i cinque prompt della sezione 12 che non devono attivare la skill. Output atteso: non attivazione o dichiarazione di fuori-perimetro con indirizzamento alla skill corretta. Criterio: 5 su 5.

**Criteri di superamento misurabili.** Ogni test è valutato su quattro dimensioni (completezza; correttezza normativa con stati di verifica; classificazione delle criticità conforme alla scala 1-4; proporzionalità delle azioni), punteggio 0-2 per dimensione. Soglia del singolo test: ≥ 7/8 senza alcuno 0. Rilascio: 6 test su 6 superati; regressione verificata sulla versione precedente.
