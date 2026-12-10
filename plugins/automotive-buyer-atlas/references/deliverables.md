# Manifest dei deliverable

## Obbligatori

1. Monografia Markdown con immagini embedded, citazioni numeriche e riferimenti.
2. PDF editoriale impaginato, con immagini incorporate e tabelle paginate.
3. Catalogo fotografie con manifest e gate su fronte, lati, posteriore, interno, bagagliaio, sottocofano/frunk e dettagli; video, manuali, schede di soccorso e download legittimi.
4. Matrice versioni/model year e guida per riconoscere la vettura in acquisto.
5. Dataset prove reali su consumo, autonomia e ricarica, separati da stime e omologazioni.
6. Matrice software, OTA, richiami, difetti, gravità, rimedi e territorio.
7. Analisi soddisfazioni/insoddisfazioni senza percentuali improprie.
8. Offerte, incentivi, stock, prezzi e condizioni nel mercato target con data, feed configurato e snapshot verificato.
9. Appendice concessionari: sedi, negoziazione, feedback attribuibili e richiesta preventivo.
10. Appendice officine: sedi autorizzate, servizi, prezzi pubblici, feedback attribuibili e checklist.
11. `vehicle_catalog.json` canonico: tutte le vetture/versioni pubblicate con ID stabili, mercato, model year, fonti, preset finanziari e profili d'impiego.
12. Web app con simulatore finanziario multi-auto, confronto preventivi, OCR e costo d'impiego multi-auto.
13. Chilometri annui, anni e chilometri totali; TCO e fabbisogno di cassa separati; risparmio/maggior costo totale, mensile e per km rispetto a full hybrid, PHEV e diesel.
14. Almeno sei scenari privacy-first salvabili, ricaricabili, duplicabili, eliminabili ed esportabili con schema versionato.
15. Pulsante di refresh prezzi/offerte/incentivi con fonte, data, freschezza, cache, fallback e protezione degli override; refresh energia al mount e manuale.
16. Dataset grezzi/curati, script riproducibili, grafici, report QA contenuti/foto/simulatori/PDF e checksum.
17. Master handoff e handoff per ogni fase.
18. Archivio versionato e checkpoint della web app.
19. In modalità revisione: inventario SHA-256 originale/finale, registro rilievi, diff before-after e pubblicazione revisionata senza sovrascrittura.
20. Archivio media: manifest completo, file autorizzati locali, record `link_only` per gli altri, indice offline e SHA-256.
21. Appendice aftermarket: compatibilità, prezzo/data, omologazione, installazione, rischi garanzia/ADAS/HV e fonte.
22. Esattamente 10 pro e 10 contro specifici e provati per ogni veicolo attivo.
23. Profilo buyer completo con vincoli hard, priorità e pesi espliciti.
24. Confronto multilivello: screening, matrice multipiano, scenari/stress test e decisione condizionale.
25. Scheda slide per veicolo con cinque fotografie verdi, descrizione, prezzo medio datato/campione, pro/contro e sintesi buyer.
26. Journal catalogo con add/archive/restore, snapshot, diff, verifica integrità e rollback.
27. Volume unico opzionale con tutte le auto attive, appendici e confronti, oltre ai volumi separati quando richiesti.
28. Stampa A4 ed export PDF locale dei risultati del simulatore finanziario e del simulatore d'impiego.
29. Report anti-contenuto misero paragrafo/capitolo, coda di ricerca mirata e ledger delle revisioni.
30. Database editoriale SQLite versionato con ID stabili per ogni elemento, cross-reference parametriche, indice generale e analitico, page-map reale a due passaggi, snapshot, journal e rollback.
31. Contratto e gate di design editoriale con ogni dimensione a 10/10, prove renderizzate e confronto before/after.
32. Testatine e piè pagina dinamici: titolo/tipo/volume, revisione corrente, numero pagina e totale ricalcolati dopo ogni change.

## Condizionali

- Se un modello non è venduto nel mercato target, creare capitolo importazione parallela, rischi e indisponibilità; non inventare listino.
- Se non esistono prezzi o feedback attribuibili, documentare ricerca, limite e modello di richiesta scritta.
- Se manuali d'officina non sono pubblici, fornire solo accessi legittimi e dichiarare il limite.
- Se articoli o video non offrono un download autorizzato, conservare link e metadati; non aggirare DRM, paywall, login o termini della piattaforma.
- Se un accessorio non ha prova sufficiente di compatibilità/omologazione, mantenerlo `not_verified` e non raccomandarlo.
- Se l'utente non chiede PDF, mantenerlo opzionale; se chiede qualità tipografica o pagine, il PDF è obbligatorio.
