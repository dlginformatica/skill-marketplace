# Gate tipografico PDF: loop obbligatorio

## Produzione

Usare `typst-pdf-maker`. Incorporare font e immagini locali. Scaricare/archiviare le immagini con licenza e provenienza; nessun URL remoto deve essere necessario per visualizzare il PDF. Tabelle lunghe devono ripetere l'intestazione e spezzarsi solo fra righe.

## Hard gate

| Controllo | Soglia |
|---|---:|
| Immagini mancanti o remote | 0 |
| Font non incorporati o sostituiti | 0 |
| Elementi oltre margini/area pagina | 0 |
| Tabelle troncate o illeggibili | 0 |
| Righe isolate in testa/coda pagina | 0 non deliberate |
| Pagine di contenuto sotto 60% area utile | 0 non deliberate |
| Mediana occupazione area utile | ≥72% |
| Due pagine consecutive sotto 55% | 0 |
| Link/citazioni non risolti | 0 |
| Immagini principali insufficienti | ≥180 dpi effettivi; preferire 300 dpi |
| Pagine senza testatina/piè pagina, revisione o numerazione coerente | 0 |
| Dimensioni del design editoriale sotto 10/10 | 0 |

Copertina, colophon e separatori non contano nel numero di pagine di contenuto. Una pagina dominata da una figura è densa se la figura è pertinente, leggibile e accompagnata da didascalia/provenienza.

## Loop

1. Generare il PDF e rasterizzare tutte le pagine.
2. Eseguire audit automatico di pagina, font, immagini, margini e occupazione.
3. Creare contact sheet e ispezionare visivamente l'intero documento; aprire a piena risoluzione le pagine segnalate.
4. Correggere template, non singoli output quando il difetto è sistemico.
5. Rigenerare dall'origine e ripetere audit automatico e visivo.
6. Uscire solo con report verde e artefatti di audit salvati.

## Esecuzione deterministica

Usare `templates/pdf_gate_config.example.json` come base. Il ciclo genera e conserva:

| Artefatto | Origine | Funzione |
|---|---|---|
| `PDF_VERIFY_REPORT.json` | `typst-pdf-maker/scripts/verify_pdf.py` | Firma, A4, pagine, metadati, testo, font e immagini |
| `review-manifest.json` e `pages/` | `typst-pdf-maker/scripts/render_review.py` | Raster e prova della copertura visiva |
| `PDF_VISUAL_REVIEW.md` | Ispezione dell’agente | Overflow, clipping, gerarchia, tabelle, immagini, orfane |
| `RUNNING_MATTER_REPORT.md/.json` | `scripts/audit_running_matter.py` | Titolo/tipo/volume, revisione e pagina corrente/totale su ogni pagina |
| `EDITORIAL_DESIGN_GATE_REPORT.md/.json` | `scripts/audit_editorial_design.py` | Tredici dimensioni visive tutte a 10/10 |
| `PDF_GATE_REPORT.md/.json` | `scripts/audit_pdf.py` | Hard gate finale e occupazione dell’area utile |

`audit_pdf.py` verifica anche che il running matter sia verde. I font devono essere incorporati, le immagini devono raggiungere numero e DPI minimi, il raster deve coprire tutte le pagine, la mediana di occupazione deve essere almeno il 72%, non devono esistere due pagine consecutive sotto il 55% e ogni pagina sotto il 60% deve essere corretta o motivata singolarmente. Una pagina con una lunga riga tabellare indivisibile può essere deliberata soltanto se contiene record sostanziali e la pagina successiva dimostra la continuità della tabella.

Modifiche locali richiedono render della pagina, delle adiacenti e delle pagine di navigazione interessate. Modifiche a tema, geometria, numerazione o paginazione globale richiedono una nuova revisione esaustiva.
