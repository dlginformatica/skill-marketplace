# Modalità `review-existing`

## Obiettivo

Verificare e revisionare una pubblicazione già consegnata senza sovrascrivere l'originale. La revisione deve essere riproducibile, differenziale e tracciata per artefatto.

## Sequenza obbligatoria

1. Congelare l'originale e calcolarne l'inventario SHA-256 con `scripts/review_existing_publication.py`.
2. Compilare `publication_review_request.json` con requisiti correnti, artefatti obbligatori, gate e nuovo `revision_id`.
3. Importare la pubblicazione nel database editoriale, assegnare ID stabili a ogni elemento e sostituire i riferimenti numerici manuali con token parametrici. Salvare baseline di struttura, numerazioni e page-map.
4. Eseguire audit contenuti, profondità paragrafo/capitolo, database/rimandi, design editoriale, testatine/piè pagina, foto, catalogo, simulatori, archivio media, aftermarket, 10+10, buyer comparison, slide e PDF sull'originale. Non assumere valido un vecchio report: verificare hash e data.
5. Completare la revisione semantica di ogni unità; per le unità rosse generare coda di ricerca, query mirate e classi di fonte prioritarie.
6. Registrare ogni rilievo in `revision_issues.json` con severità, evidenza, artefatto, correzione e stato; registrare anche ricerche negative.
7. Creare una nuova cartella `revision_output_dir`; copiare o rigenerare soltanto da sorgenti canoniche. Vietato modificare i file consegnati in place.
8. Correggere prima dati/fonti e catalogo veicoli, poi media/aftermarket/profilo buyer, feed e simulatori, quindi paragrafi/capitoli rossi, foto/slide, software e infine PDF.
9. Rieseguire nell'ordine: gate anti-contenuto misero, database editoriale/rimandi, citazioni/duplicazioni, fotografia, catalogo, simulatori, moduli estesi, design 10/10, gate contenuti aggregato, test software, slide e PDF.
10. Compilare il PDF a due passaggi, aggiornare la page-map e verificare che indice generale, indice analitico, rimandi, testatine, revisione e pagine riflettano la nuova struttura. Eseguire `audit_running_matter.py` su ogni pagina.
11. Generare inventario finale e diff aggiunto/modificato/rimosso; nessun artefatto rimosso senza motivazione. Collegare ogni diff editoriale a gap e nuove fonti nel ledger; allegare delta di numerazioni e pagine.
12. Calcolare conformità 1–10 requisito per requisito, area e pubblicazione. Un hard gate rosso, inclusi `content_depth` ed `editorial_database`, applica il cap; ordinare il piano revisione per severità e impatto.
13. Dopo le correzioni, ricalcolare e generare il confronto before/after con delta per requisito, area, design e livello complessivo. Il design deve passare da assessment before a tredici dimensioni tutte 10/10.
14. Consegnare nuova versione, changelog, report gate verdi, conformità target e collegamento alla versione precedente.

## Stati

| Stato | Significato |
|---|---|
| `audit_only` | Verifica senza modifiche; può terminare rosso con piano di correzione |
| `revise` | Audit, correzione in nuova versione, doppio gate e consegna |
| `refresh_dependent_data` | Revisione limitata a prezzi, offerte, software, richiami o rete, con impatto tracciato |

Un audit può chiudersi con rilievi aperti; una revisione destinata alla consegna può chiudersi soltanto con tutti i gate obbligatori verdi.

## Controlli su dati dipendenti dal tempo

La revisione deve identificare prezzi/listini/offerte/incentivi scaduti, snapshot energetici oltre TTL, provider non più parsabili, cache senza provenienza e vetture pubblicate assenti da uno dei simulatori. Il pulsante di refresh commerciale e il refresh energetico al mount vanno provati nel dominio finale, non soltanto con mock. Conservare screenshot, timestamp e risposta normalizzata; non archiviare cookie o dati personali.

Verificare inoltre link media rotti, file autorizzati non archiviati, checksum discordanti, accessori non più compatibili, pro/contro privi di fonte, profilo buyer non riproducibile, prezzi medi slide obsoleti e veicoli archiviati ancora presenti nelle viste correnti. Ogni add/archive/restore deve avere snapshot, journal e audit referenziale verde.
