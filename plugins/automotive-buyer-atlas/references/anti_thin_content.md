# Gate anti-contenuto misero

Eseguire il gate su ogni corpus editoriale prima dell’audit contenuti generale. Il controllo valuta paragrafo e capitolo, non soltanto conteggio parole. Usare `templates/content_depth_config.example.json`, compilare `semantic_review.json` e lanciare `scripts/audit_content_depth.py`.

Il gate combina metriche deterministiche e revisione semantica: sostanza, specificità, prove, utilità buyer, novità, ridondanza, copertura dei temi e profondità del capitolo. Un paragrafo breve può superare se ha funzione legittima e completa; un testo lungo, generico o ripetitivo resta rosso. La copertura semantica deve essere 100% per i paragrafi valutabili.

Per ogni unità rossa usare la coda `DEPTH_RESEARCH_QUEUE.json`. Se le unità indipendenti sono almeno cinque, eseguire ricerca in parallelo; altrimenti procedere in sequenza. Cercare per modello, model year, mercato e lacuna, privilegiando fonte ufficiale, prova strumentale, regolatore e documenti tecnici. Salvare risultati positivi e ricerche negative nel registro. Riscrivere in una nuova revisione, aggiornare il ledger unità→fonti→diff e rieseguire gate profondità, citazioni, duplicazioni e contenuti.

Chiudere il ciclo con `scripts/audit_content_research_cycle.py`, fornendo registro lacune, ledger e report profondità before/after. Il comando richiede query, almeno due classi fonte, nuove fonti oppure ricerche negative documentate, checksum differenti, `review_status=verified` e gate after verde. Il relativo JSON è un hard gate del primo ciclo.

Non ridurre le soglie, cambiare ruolo a un paragrafo o aggiungere parole prive di fatti per ottenere verde. Un capitolo critico rosso blocca consegna e applica cap alla conformità.
