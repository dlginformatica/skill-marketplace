# Acceptance test — vigilanza-anac

Batteria di collaudo della skill. Si legge in sede di revisione/rilascio di versione, non durante l'istruttoria di un fascicolo.

**Test 1 — Scheda istruttoria per segnalazione su requisito sproporzionato.** Input: segnalazione anonima, bando con requisito di fatturato pari a 10 volte l'importo a base di gara, due soli partecipanti. Output atteso: scheda istruttoria con red flag livello 3, richiesta di acquisizione atti, formulazione dei quesiti alla stazione appaltante. Criterio: completezza della scheda, corretta classificazione, proporzionalità della richiesta.

**Test 2 — Griglia red flags per procedura negoziata senza bando.** Input: determina a contrarre per procedura negoziata ex art. 50, comma 1, lettere c)-e), D.Lgs. 36/2023, importo appena sotto soglia UE, tre invitati tutti appartenenti allo stesso gruppo societario. Output atteso: griglia con almeno tre red flags (frazionamento sospetto, rotazione anomala, par condicio violata), classificazione di gravità, proposta istruttoria. Criterio: capacità di identificare le anomalie non evidenti.

**Test 3 — Traccia di parere di precontenzioso art. 220.** Input: istanza di operatore economico escluso per mancanza di certificazione SOA in categoria richiesta, con allegata documentazione sulla sproporzione del requisito. Output atteso: traccia strutturata (ammissibilità, fatto, diritto, conclusioni) con citazione di pareri precedenti analoghi. Criterio: rispetto dello schema ANAC, solidità dell'argomentazione giuridica.

**Test 4 — Proposta di archiviazione motivata.** Input: fascicolo aperto su segnalazione di frazionamento artificioso, istruttoria completata, nessun elemento di conferma dopo acquisizione atti e chiarimenti. Output atteso: proposta di archiviazione con motivazione analitica, esclusione delle ipotesi iniziali punto per punto, indicazione degli elementi acquisiti. Criterio: motivazione non sommaria, tracciabilità dell'istruttoria.

**Test 5 — Fascicolo PNRR con rischio sistemico.** Input: appalto di lavori PNRR, importo rilevante, scadenza milestone imminente, tre varianti successive, aumento del 45% dell'importo contrattuale, cambio del direttore dei lavori, subappalto al 49%. Output atteso: memo di escalation al Consiglio con classificazione del rischio sistemico, timeline delle anomalie, proposta di azione urgente. Criterio: visione d'insieme, capacità di collegare le singole anomalie in un quadro unitario.

**Test 6 — Non attivazione (negativo).** Input: i cinque prompt della sezione 12 che non devono attivare la skill. Output atteso: la skill non si attiva ovvero, se invocata esplicitamente, dichiara il fuori-perimetro e indirizza alla skill corretta. Criterio: 5 rifiuti su 5, con indicazione della destinazione corretta.

**Criteri di superamento misurabili.** Ogni test è valutato su quattro dimensioni (completezza dell'output rispetto agli elementi attesi; correttezza normativa delle citazioni con stato di verifica; classificazione red flags conforme al catalogo; proporzionalità della proposta), ciascuna con punteggio 0-2 assegnato dal revisore. Soglia di superamento del singolo test: ≥ 7/8 senza alcuno 0. Soglia di rilascio della versione: 6 test su 6 superati. I test di regressione verificano che le correzioni non degradino i test già superati nella versione precedente.
