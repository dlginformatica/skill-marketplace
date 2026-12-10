# Gate fotografico: copertura, qualità e provenienza

## Principio

La galleria deve consentire di riconoscere con chiarezza modello, generazione e configurazione. Non contare loghi, grafici, screenshot, mappe o duplicati come fotografie della vettura. Ogni immagine deve avere asset locale, fonte, data, mercato/model year, didascalia e testo alternativo.

## Copertura minima per veicolo al livello 5

| Gruppo | Viste obbligatorie |
|---|---|
| Esterno | fronte, tre quarti anteriore, lato sinistro, lato destro, posteriore, tre quarti posteriore |
| Abitacolo | plancia, sedili anteriori, seconda fila; terza fila se presente |
| Carico | bagagliaio aperto e configurazione con sedili ripiegati |
| Sottocofano | vano motore per termiche/ibride; sottocofano, frunk o componenti accessibili per BEV |
| Dettagli | porta di ricarica/bocchettone, quadro/infotainment, ruota-pneumatico, targhetta/VIN o dettaglio utile a riconoscere la versione |

Usare `underhood_or_frunk`, mai segnare `not_applicable` per una BEV soltanto perché manca un motore termico. Una vista è `not_applicable` solo con motivazione specifica e prova del layout del modello.

## Quantità minima

| Livello | Foto distinte per veicolo |
|---:|---:|
| 1 | 8 |
| 2 | 10 |
| 3 | 12 |
| 4 | 14 |
| 5 | 18 |
| 6 | 22 |
| 7 | 26 |
| 8 | 30 |
| 9 | 36 |
| 10 | 42 |

Per più model year con differenze visive rilevanti, aggiungere almeno una vista comparativa per ogni differenza identificativa; non riutilizzare la stessa foto come prova di due model year incompatibili.

## Hard gate

`scripts/audit_photos.py` deve risultare `VERDE`. Verifica quantità, viste, file locali, pixel, megapixel, DPI effettivi delle immagini pubblicate, checksum, duplicati esatti e quasi duplicati, provenienza e revisione visiva.

La revisione visiva deve confermare per ogni foto: soggetto chiaro, vista corretta, modello/model year compatibile, crop non fuorviante, assenza di watermark invasivi e pertinenza decisionale. Non attribuire `PASS` da filename o metadati: aprire l'immagine.

Il gate fotografico è parte del **loop contenuti** perché verifica copertura e attendibilità; il suo esito viene poi consumato dal **loop PDF**, che verifica embedding, DPI effettivi, impaginazione e didascalie.
