# Gate design editoriale 10/10

Il design è un hard gate autonomo. Definire prima della produzione il contratto visivo: movimento, pubblico, brand essence, font, gerarchie, palette, copertina, griglia, stile immagini, tabelle/grafici e tono. Una modifica globale richiede nuova revisione esaustiva.

## Dimensioni obbligatorie

| ID | Dimensione | Evidenza minima |
|---|---|---|
| typography | Font, gerarchie, microtipografia | Copertina, testo, tabella |
| palette_contrast | Palette, contrasto e semantica colore | Copertina, dati, web/slide |
| cover_system | Copertina, titolo, promessa e riconoscibilità | Copertina intera |
| composition_rhythm | Griglia, margini, ritmo, densità e stacchi | Aperture, pagine dense, chiusura |
| graphic_language | Motivi, icone, segni e coerenza del brand | Almeno tre sezioni |
| imagery | Direzione fotografica, crop, didascalie e integrazione | Galleria e pagine miste |
| tables_charts | Leggibilità, gerarchia, unità e paginazione | Tabelle/grafici rischiosi |
| clarity_navigation | Scansionabilità, indice, rimandi e orientamento | Indice, capitoli, appendici |
| running_matter | Testatine, piè pagina, revisione e numerazione dinamica | Ogni pagina del PDF; volume unico e separato |
| accessibility | Corpo, interlinea, contrasto e focus/semantica | PDF e interfacce pertinenti |
| cross_output_consistency | PDF, web e slide nello stesso sistema | Campioni dei tre output |
| production_polish | Font embedded, DPI, clipping, overflow e metadati | Report deterministici |
| communication_impact | Chiarezza della promessa, memorabilità e utilità buyer | Copertina, apertura, conclusione |

Ogni dimensione deve essere **10/10**. Una media non compensa 9/10. Dieci significa: nessun difetto materiale osservato, contratto rispettato, prove sufficienti e nessun rilievo aperto. Non assegnare 10 per cortesia o preferenza soggettiva.

## Loop

Compilare `editorial_design_assessment.json` dopo aver visto i render. Eseguire `scripts/audit_running_matter.py` e `scripts/audit_editorial_design.py`; correggere in una revisione separata; rigenerare tutti gli output toccati; ripetere controllo deterministico e visivo. Conservare prove e report before/after e calcolare il delta con `scripts/compare_editorial_design_reports.py`. Il gate verde entra sia nel primo ciclo contenuti sia nel secondo ciclo PDF e applica cap alla conformità.

Il volume unico usa in testatina il nome della pubblicazione. I volumi separati usano nome, tipo e — quando presente — titolo volume. Il piè pagina mostra revisione corrente e `pagina corrente / totale`. Una mutazione rende obsoleti PDF, page-map e gate fino alla ricompilazione.
