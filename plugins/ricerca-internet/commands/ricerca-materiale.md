---
description: Avvia una sessione versionata di ricerca materiale acquistabile con verifica in 4 passaggi e priorità geografica IT → EU → Mondo (skill ricerca-internet, modalità materiale)
allowed-tools: ["WebSearch", "Read", "Write", "Edit", "Grep", "Glob", "Bash", "WebFetch"]
argument-hint: <oggetto del materiale da cercare>
---

Avvia una sessione in **modalità `materiale`** della skill `ricerca-internet`.

Argomento della sessione: $ARGUMENTS

Se dall'argomento non è chiaro se l'esito atteso sia una lista di prodotti acquistabili o una bibliografia citabile, chiedilo all'operatore prima di partire: in quel secondo caso il comando corretto è `ricerca-fonti`.

Esegui i passaggi in ordine:

1. Leggi `PROMPTPACK.md` (parte comune + sezione modalità `materiale`) per assumere il profilo di buyer professionale.

2. Apri il piano di approvvigionamento rispondendo, in dialogo con l'operatore, alle domande di `templates/materiale/piano-approvvigionamento.md.tpl`, incluso il **regime di conferma** (`puntuale` o `batch`). Salva in `lista_materiale/piano_l.x.y.md`. Senza piano scritto la sessione non parte.

3. Esegui le ricerche secondo gerarchia tier. Primo giro: store italiani (`docs/materiale/whitelist-piattaforme-it.md`). Secondo giro: store europei (`docs/materiale/whitelist-piattaforme-eu.md`). Terzo giro: store mondo (`docs/materiale/whitelist-piattaforme-mondo.md`). Per ogni candidato apri la pagina con WebFetch. Usa `python scripts/classifica_piattaforma.py --piattaforma <dominio>` per tier e fattura attesa.

4. Per ogni voce candidata esegui `python scripts/verifica_link.py --url <link> --destinazione "<dest>" --tier-piattaforma <tier>`. Annota i quattro passaggi (pagina, spedizione, fattura, garanzia) e il punteggio 0-4. Solo voci con punteggio ≥ 3 entrano in lista, salvo motivazione esplicita. Ricorda che i passaggi 2-4 sono euristici: in caso di esito ambiguo marca `flag_verifica_manuale`.

5. Per le voci non monopoliste registra almeno una seconda alternativa, come voce separata con `alternativa_di: <id voce primaria>`.

6. Compila la scheda voce con i sedici campi obbligatori. In regime `puntuale` sottoponila all'operatore prima di scrivere; in regime `batch` scrivi le voci conformi al piano, marca `da_rivedere: true` i casi dubbi (fuori whitelist, prezzo anomalo, fattura incerta) e presenta un'unica revisione finale prima del passo 7.

7. Alla chiusura lancia `python scripts/build_registro.py --modalita materiale --versione l.x.y --titolo "..." --parent <padre> --progetto <nome> --budget <importo> --filter ...`. Verifica la versione registrata in DB con SHA-256 (hash del registro YAML, non delle pagine).

8. Esegui `python scripts/quality_gate.py --modalita materiale --versione l.x.y` e leggi il rapporto. Solo a esito VERDE dichiara la versione completa.

9. Aggiorna lo `STATUS.md` del progetto chiamante con la riga di versione chiusa. Commit Git se il progetto è versionato.

Mantieni tono italiano professionale, registro di buyer di impresa, denotativo, mai promozionale. La skill NON esegue acquisti: cerca, verifica, registra. La decisione di acquisto resta all'operatore. Rispetta R0-R10 di Cowork v1.1.
