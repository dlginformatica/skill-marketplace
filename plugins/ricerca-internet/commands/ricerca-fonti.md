---
description: Avvia una sessione versionata di ricerca informazioni su internet (skill ricerca-internet, modalità fonti)
allowed-tools: ["WebSearch", "Read", "Write", "Edit", "Grep", "Glob", "Bash", "WebFetch"]
argument-hint: <oggetto della ricerca>
---

Avvia una sessione in **modalità `fonti`** della skill `ricerca-internet`.

Argomento della sessione: $ARGUMENTS

Se dall'argomento non è chiaro se l'esito atteso sia una bibliografia citabile o una lista di prodotti acquistabili, chiedilo all'operatore prima di partire: in quel secondo caso il comando corretto è `ricerca-materiale`.

Esegui i passaggi in ordine:

1. Leggi `PROMPTPACK.md` (parte comune + sezione modalità `fonti`) per assumere il profilo di documentalista professionale.

2. Apri il piano di sessione rispondendo, in dialogo con l'operatore, alle domande di `templates/fonti/piano-ricerca.md.tpl`, incluso il **regime di conferma** (`puntuale` o `batch`). Salva in `fonti/piano_r.x.y.md` del progetto chiamante. Senza piano scritto la sessione non parte.

3. Esegui le query mirate una alla volta. Per ogni query sintetizza i primi cinque risultati, apri con WebFetch quelli pertinenti, valuta pertinenza/qualità/unicità, attribuisci affidabilità motivata 1-5 secondo `docs/fonti/schema-affidabilita.md`.

4. Per ogni voce candidata archivia il contenuto: testo estratto via WebFetch in `02_MEDIA/snapshots/`, PDF scaricabili in `01_FONTI/articoli/`, trascrizioni via `scripts/fetch_youtube_transcript.py` in `02_MEDIA/transcripts/`. Annota l'URL di archivio pubblico in `archivio_pubblico_url` quando esiste. La trascrizione è obbligatoria per registrare un video.

5. Compila la scheda voce con i quindici campi obbligatori. In regime `puntuale` sottoponila all'operatore prima di scrivere; in regime `batch` scrivi le voci conformi al piano, marca `da_rivedere: true` i casi dubbi e presenta un'unica revisione finale prima del passo 6.

6. Alla chiusura lancia `python scripts/build_registro.py --modalita fonti --versione r.x.y --titolo "..." --parent <padre> --progetto <nome>`. Verifica la sessione registrata in DB con SHA-256 (che è l'hash del registro YAML, non delle pagine).

7. Esegui `python scripts/quality_gate.py --modalita fonti --versione r.x.y --regime-conferma <regime>` e leggi il rapporto. Solo a esito VERDE dichiara la sessione completa.

8. Aggiorna lo `STATUS.md` del progetto chiamante con la riga di sessione chiusa. Commit Git se il progetto è versionato.

Mantieni tono italiano professionale, registro denotativo, niente entusiasmo promozionale, citazioni puntuali. Rispetta R0-R10 di Cowork v1.1.
