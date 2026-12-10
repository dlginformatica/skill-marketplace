---
name: automotive-buyer-atlas
description: "Crea, verifica o revisiona un atlante di acquisto automobilistico completo e riapplicabile: monografia, volume unico, database editoriale con indici e rimandi dinamici, galleria, media, aftermarket, confronto buyer, slide, simulatori, OCR e PDF. Include gate anti-contenuto misero e revisioni versionate. Usare per nuove vetture/gamme o pubblicazioni esistenti."
---

# Automotive Buyer Atlas

## Scopo

Produrre per qualunque vettura gli stessi deliverable e standard del Buyer Atlas XPeng. La baseline corrente è **livello 5/10**: 122.511 parole, 273 pagine A4 stimate, 26 capitoli, 613 citazioni, 77 tabelle, 11 immagini embedded, dataset e web app. Il numero di pagine misura spazio realmente occupato da contenuti pertinenti, non pagine nominali o riempitivi.

## Avvio obbligatorio

1. Impostare `project.mode` su `create` o `review-existing`. Per una pubblicazione consegnata leggere subito `references/review_existing_publication.md`.
2. Leggere `references/detail_levels.md`, `references/deliverables.md`, `references/research_protocol.md` e `references/single_volume.md`.
3. Per un nuovo progetto, eseguire `scripts/bootstrap_atlas.py --config templates/config.example.json --output <cartella> --make <marca> --model <modello> --market <mercato>`. Il bootstrap crea cartelle, config, scenario, catalogo, gate, handoff e manifest SHA-256 con ID coerenti. In alternativa copiare i template manualmente.
4. Validare configurazione, scenario e catalogo con `scripts/validate_config.py`, `scripts/validate_usage_scenario.py` e `scripts/validate_vehicle_catalog.py`.
5. Creare piano, `todo.md`, metodologia, inventario fonti e cartella handoff prima della ricerca.
6. Leggere `references/anti_thin_content.md` e `references/photo_quality_gate.md`; creare configurazione profondità, revisione semantica e `photo_manifest.json` prima di impaginare.
7. Leggere `references/financial_simulator.md` e `references/usage_cost_model.md`; copiare `vehicle_catalog.example.json`, `commercial_feed_config.example.json` e `standard_usage_scenario.json`.
8. Validare il catalogo con `scripts/validate_vehicle_catalog.py`. Entrambi i simulatori devono usare gli stessi `vehicle_id` di monografia e dataset.
9. Leggere `references/media_archive.md`, `references/aftermarket_appendix.md`, `references/pros_cons.md`, `references/buyer_comparison.md`, `references/slide_cards.md`, `references/catalog_lifecycle.md`, `references/editorial_database.md` e `references/simulator_report_exports.md`.
10. Prima della consegna eseguire **in ordine** il ciclo contenuti/foto/media/catalogo/simulatori e il ciclo PDF/slide. Non consegnare se uno dei due è rosso.

## Workflow vincolante

### 0. Modalità

**`create`:** produrre da zero tutti i deliverable. **`review-existing`:** congelare e inventariare l’originale, eseguire i gate sull’edizione consegnata, correggere in una nuova cartella di revisione, produrre diff e rieseguire entrambi i cicli. Vietato sovrascrivere l’originale.

### 1. Perimetro e scala

Confermare modello/gamma, mercati, nuovo/usato, lingue, data di rilevazione e formati. Se l'utente indica livello ma non pagine, usare la scala. Se indica pagine, il target pagine prevale ma non può ridurre la copertura richiesta. Calcolare il minimo parole da `pagine × densità minima`.

### 2. Ricerca a strati

Seguire `references/research_protocol.md`. Separare sempre:

- fonte ufficiale o regolatoria;
- prova strumentale primaria;
- fonte editoriale;
- testimonianza proprietario;
- contenuto social pubblico;
- stima di database;
- dato non verificato o non disponibile.

Non convertire conteggi di forum in tassi di flotta. Non attribuire validità europea a richiami di altri mercati. Non creare recensioni, rating o prezzi mancanti.

### 3. Dataset canonici

Creare dataset strutturati per catalogo veicoli/versioni, versioni/model year, misure reali, software/difetti/richiami, offerte, dealer, officine, fotografie, media/manuali/articoli/video, aftermarket, pro/contro, profilo buyer, confronti, slide, scenario energetico e fonti. Ogni riga deve conservare URL, data, mercato, versione, unità, metodo e livello probatorio.

Gestire il catalogo soltanto con `scripts/catalog_transaction.py`: `add` crea scaffold in tutti i moduli; `archive` rimuove il veicolo dalle viste correnti ma conserva dati e tombstone; `restore` riattiva lo stesso ID. Eseguire `scripts/audit_catalog_integrity.py` dopo ogni transazione. Una FK orfana provoca rollback.

Se `publication.output_mode=single-volume`, compilare `volume/single_volume_config.json` ed eseguire `scripts/assemble_single_volume.py`. Il volume deve contenere parti comuni, tutte le vetture attive, appendici e confronti. Conservare anche i volumi separati quando `also_emit_separate_volumes=true`.

### 4. Scrittura sostanziale

Usare `templates/monograph_outline.md`. Scrivere in capitoli indipendenti con budget parole. Ogni capitolo deve aggiungere fatti, confronto, interpretazione o procedura. Vietati parafrasi duplicate, elenchi allungati, pagine con poche righe e sezioni prive di valore decisionale.

### 5. Simulatori

Produrre almeno:

- simulatore finanziario 12–120 mesi, con/senza maxi-rata, anticipo, permuta, rottamazione e incentivi;
- confronto preventivi fianco a fianco;
- importazione PDF/immagini, OCR, revisione e coda multipla;
- editor locale crop/rotazione/deskew;
- simulatore costo d'impiego per BEV, full hybrid, PHEV e diesel;
- Scenario di impiego standard, più slider per ogni assunzione;
- confronto TCO con chilometri annui, anni, chilometri totali e delta assoluto/mese/km;
- scenari locali salvabili, ricaricabili, duplicabili, eliminabili ed esportabili.

Formule e dati devono essere deterministici, testati e trasparenti. Un campo mancante resta nullo, non zero.

Il simulatore finanziario e quello d'impiego devono importare `vehicle_catalog.json`. Ogni vettura con `publication_status=published` compare in entrambi; un'impossibilità documentata resta nel catalogo con `available=false`, `blocked_reason` e fonti consultate e mantiene il gate rosso finché manca un profilo utilizzabile. Gli archetipi comparativi non sono vetture pubblicate e vanno etichettati separatamente.

Il simulatore finanziario deve offrire un pulsante **Aggiorna prezzi e offerte**. Il refresh tenta fonti commerciali configurate e snapshot firmato/versionato, applica soltanto campi validati, espone fonte/data/freschezza e usa cache esplicita. Offerte scadute non diventano correnti per effetto della cache. Listino, prezzo promo, anticipo, rate, TAN, TAEG, maxi-rata, validità, finanziaria, chilometraggio e vincoli conservano provenienza; un dato non pubblicato è `null`.

Integrare nel simulatore finanziario i risultati del simulatore d'impiego. Applicare lo stesso chilometraggio e mix di percorso a vettura selezionata, full hybrid, PHEV e diesel. Mostrare risparmio o maggior costo in euro totali, euro/mese ed euro/km. Separare **TCO** (`costo credito + uso + fissi + svalutazione`) da **fabbisogno di cassa** (`esborso acquisto/finanza + uso`): non sommare capitale pagato e svalutazione nello stesso totale.

Salvare almeno sei scenari in memoria locale privacy-first usando `templates/saved_scenario.example.json`. Salvare input, fonti/timestamp, chilometri e risultati; ricaricare ricalcolando con i prezzi correnti e dichiararlo. Offrire carica, duplica, elimina ed esporta. Non inviare scenari a un server senza consenso esplicito.

Offrire **Stampa** ed **Esporta PDF** in entrambi i simulatori. Usare `templates/web/simulatorReport.ts` e `simulatorReportExport.ts`: report A4 vettoriale e multipagina costruito dai dati, con parametri, risultati, chilometri, TCO/scenario, timestamp, fonti e stato live/cache. Non esportare screenshot del DOM.

Il simulatore deve tentare l’aggiornamento di carburanti, elettricità domestica e ricarica pubblica **a ogni apertura**. Mostrare fonte canonica, URL originale, data del dato, ora del tentativo, stato `live/cached/stale/default` ed eventuale trasporto CORS. La cache è soltanto un fallback esplicito: non sostituire mai silenziosamente un dato fallito con una stima. Gli override manuali dell’utente non devono essere sovrascritti da un refresh successivo senza azione esplicita.

### 5B. Media, aftermarket, pro/contro, buyer e slide

Creare `media_manifest.json` e usare `scripts/archive_media.py`. Scaricare tutti e soli i file con download pubblico autorizzato; per gli altri conservare link, metadati e motivo `link_only/blocked`. Non aggirare protezioni o diritti. Creare l’appendice aftermarket con compatibilità, omologazione, installazione e impatti su garanzia/ADAS/HV.

Produrre per ogni veicolo attivo esattamente 10 pro e 10 contro specifici e provati. Profilare il buyer prima del verdetto e usare `scripts/build_buyer_comparison.py` per screening, matrice pesata, scenari e decisione condizionale. Preparare una scheda slide per veicolo con cinque foto verdi, descrizione, prezzo medio datato e 10+10; avviare la generazione presentazione soltanto dopo i gate.

### 5C. Database editoriale e rimandi dinamici

Usare `editorial/editorial.db` come fonte canonica di gerarchia, ordine, numerazione, rimandi e indici. Leggere `references/editorial_database.md`. Ogni nodo deve avere un ID stabile; vietare nel testo numeri manuali di capitolo, paragrafo, tabella, figura, appendice o pagina. Usare token `{{ref:ID:number|title|page|full}}` e `{{index:TERM_ID}}`.

Sincronizzare i sorgenti con `scripts/init_editorial_database.py` o transazioni `scripts/editorial_transaction.py`. Una modifica strutturale crea snapshot, incrementa la revisione e invalida la page-map. Renderizzare con `scripts/render_editorial_database.py`; il renderer produce indice generale e analitico e inserisce metadata Typst invisibili.

Per il PDF eseguire due passaggi: compilazione provvisoria, `scripts/extract_typst_page_map.py`, nuovo render e compilazione finale. Generare `INDICE_GENERALE.md` e `INDICE_ANALITICO.md` con `scripts/generate_editorial_indexes.py`. Ripetere finché la mappa delle pagine è stabile. Il gate `scripts/audit_editorial_database.py` deve essere verde; ID duplicati, riferimenti orfani, numeri hard-coded, token irrisolti, indici mancanti o page-map obsoleta bloccano la consegna.

### 6. Primo ciclo: contenuti e fotografie

Leggere `references/quality_gate_content.md` e `references/photo_quality_gate.md`. Eseguire audit fotografico, audit contenuti, correzione e nuova esecuzione finché entrambi sono verdi. Il gate fotografico è parte integrante del primo ciclo: non è una verifica facoltativa o soltanto tipografica.

Eseguire prima il gate anti-contenuto misero su ogni corpus:

```bash
python3 scripts/audit_content_depth.py \
  --corpus MONOGRAFIA.md \
  --config quality/content_depth_config.json \
  --semantic-review quality/semantic_review.json \
  --units quality/CONTENT_DEPTH_UNITS.json \
  --research-queue quality/DEPTH_RESEARCH_QUEUE.json \
  --report quality/DEPTH_GATE_REPORT.md \
  --json quality/DEPTH_GATE_REPORT.json
```

Se rosso, usare la coda per nuova ricerca mirata, aggiornare il ledger e riscrivere soltanto le unità insufficienti. Rieseguire fino al verde; è vietato superare il gate aggiungendo filler o abbassando soglie.

```bash
python3 scripts/audit_photos.py \
  --manifest photo_manifest.json \
  --config photo_gate_config.json \
  --base-dir . \
  --report PHOTO_GATE_REPORT.md \
  --json PHOTO_GATE_REPORT.json
```

Aprire ogni fotografia e registrare il `visual_review`; non assegnare automaticamente la vista dal nome file. Correggere quantità, viste mancanti, qualità, duplicati o provenienza e rieseguire finché il report è `VERDE`.

Validare catalogo e copertura dei simulatori:

```bash
python3 scripts/validate_vehicle_catalog.py vehicle_catalog.json
python3 scripts/audit_simulator_coverage.py \
  --catalog vehicle_catalog.json \
  --coverage simulator_coverage.json \
  --report SIMULATOR_GATE_REPORT.md \
  --json SIMULATOR_GATE_REPORT.json
```

Validare integrità catalogo e moduli estesi:

```bash
python3 scripts/audit_catalog_integrity.py --workspace . --catalog data/vehicle_catalog.json --registry data/catalog_dependency_registry.json --report CATALOG_GATE_REPORT.md --json CATALOG_GATE_REPORT.json
python3 scripts/audit_extension_modules.py --catalog data/vehicle_catalog.json --media media/media_manifest.json --aftermarket aftermarket/aftermarket_catalog.json --pros-cons editorial/pros_cons.json --buyer-profile comparison/buyer_profile.json --comparison comparison/COMPARISON_RESULT.json --slides slides/vehicle_slide_content.json --photo-manifest photos/photo_manifest.json --catalog-journal quality/catalog_journal.jsonl --base-dir . --report EXTENSION_GATE_REPORT.md --json EXTENSION_GATE_REPORT.json
python3 scripts/assemble_single_volume.py --config volume/single_volume_config.json --catalog data/vehicle_catalog.json --base-dir .
python3 scripts/audit_single_volume.py --config volume/single_volume_config.json --catalog data/vehicle_catalog.json --base-dir . --report quality/SINGLE_VOLUME_GATE_REPORT.md --json quality/SINGLE_VOLUME_GATE_REPORT.json
python3 scripts/generate_editorial_indexes.py --db editorial/editorial.db --publication-id <id> --general editorial/INDICE_GENERALE.md --analytical editorial/INDICE_ANALITICO.md
python3 scripts/audit_editorial_database.py --db editorial/editorial.db --publication-id <id> --source editorial/source.md --general-index editorial/INDICE_GENERALE.md --analytical-index editorial/INDICE_ANALITICO.md --report quality/EDITORIAL_DATABASE_GATE_REPORT.md --json quality/EDITORIAL_DATABASE_GATE_REPORT.json
python3 scripts/audit_editorial_design.py --config quality/editorial_design_gate_config.json --contract quality/editorial_design_contract.json --assessment quality/editorial_design_assessment.json --base-dir . --report quality/EDITORIAL_DESIGN_GATE_REPORT.md --json quality/EDITORIAL_DESIGN_GATE_REPORT.json
```

Il gate design è indivisibile: font/gerarchie, palette/contrasto, copertina, layout, immagini, tabelle/grafici, navigazione, accessibilità, coerenza, stile grafico e impatto devono essere tutti **10/10** con prove visive. Una sola dimensione a 9/10 mantiene il gate rosso.

Preparare `content_requirements.json`, `critical_evidence.json`, `datasets_registry.json` e `software_results.json` partendo dai template. Eseguire:

```bash
python3 scripts/audit_content.py \
  --corpus MONOGRAFIA.md \
  --config config.json \
  --requirements content_requirements.json \
  --evidence critical_evidence.json \
  --datasets datasets_registry.json \
  --software-results software_results.json \
  --photo-gate-report PHOTO_GATE_REPORT.json \
  --simulator-gate-report SIMULATOR_GATE_REPORT.json \
  --catalog-gate-report CATALOG_GATE_REPORT.json \
  --extension-gate-report EXTENSION_GATE_REPORT.json \
  --single-volume-gate-report SINGLE_VOLUME_GATE_REPORT.json \
  --depth-gate-report DEPTH_GATE_REPORT.json \
  --research-cycle-gate-report CONTENT_RESEARCH_CYCLE_GATE_REPORT.json \
  --editorial-design-gate-report EDITORIAL_DESIGN_GATE_REPORT.json \
  --editorial-gate-report EDITORIAL_DATABASE_GATE_REPORT.json \
  --report CONTENT_GATE_REPORT.md \
  --json CONTENT_GATE_REPORT.json
```

Ripetere `--corpus` per appendici e handoff sostanziali. Il comando deve terminare con exit code `0` e report `VERDE`; non mascherare i rilievi modificando le soglie. Questo è il **primo ciclo implementato nella skill**: i due script e i loro exit code sono bloccanti.

### 7. Secondo ciclo: PDF editoriale

Leggere `references/quality_gate_typography.md` e `references/editorial_design_gate.md`. Usare la skill `typst-pdf-maker` per il PDF finale. Incorporare immagini localmente; non lasciare immagini remote. Il renderer deve leggere dal database titolo, tipo, volume e revisione: testatina e piè pagina non possono contenere valori hard-coded. Compilare una prima volta per acquisire la page-map, rigenerare rimandi, indici, numerazione e running matter, quindi compilare di nuovo fino a stabilità. Ripetere render, audit e correzione finché margini, occupazione, tabelle, immagini, rimandi, font, design 10/10 e leggibilità sono verdi. Il PDF non è un semplice export Markdown.

Dopo compilazione strict e verifica deterministica, produrre il raster/review manifest con `render_review.py`. Per il primo prodotto della gamma e dopo modifiche globali di tema, geometria o paginazione, usare `--all-pages`. Registrare l’ispezione in `PDF_VISUAL_REVIEW.md`, motivando singolarmente soltanto le pagine deliberate sotto soglia. Eseguire quindi:

```bash
python3 scripts/audit_pdf.py MONOGRAFIA.pdf \
  --config pdf_gate_config.json \
  --verify-report PDF_VERIFY_REPORT.json \
  --review-manifest pdf-review/review-manifest.json \
  --visual-report PDF_VISUAL_REVIEW.md \
  --running-matter-report RUNNING_MATTER_REPORT.json \
  --pages-dir pdf-review/pages \
  --report PDF_GATE_REPORT.md \
  --json PDF_GATE_REPORT.json
```

Prima del gate PDF eseguire `scripts/audit_running_matter.py` su PDF e database. Ogni pagina deve mostrare revisione e `corrente/totale`; la testatina deve mostrare il nome della pubblicazione nel volume unico e nome più tipo/volume nei volumi separati. Una modifica editoriale incrementa la revisione, invalida la page-map e obbliga a ricompilare prima della consegna.

Il comando deve terminare con exit code `0` e report `VERDE`. Non aggiungere un’eccezione soltanto per superare la soglia: aprire la pagina a piena risoluzione e documentare perché copertina, separatore o blocco non spezzabile è editoriale e sostanziale. Questo è il **secondo ciclo implementato nella skill** e deve partire soltanto dopo il primo ciclo verde.

### 8. Revisione di pubblicazioni consegnate

Per `review-existing`, seguire `references/review_existing_publication.md` e `references/compliance_scoring.md`. Prima delle correzioni importare la pubblicazione nel database, assegnare ID stabili e sostituire i riferimenti numerici manuali con token parametrici. Eseguire `scripts/review_existing_publication.py`, quindi inizializzare e compilare l’assessment requisito per requisito:

```bash
python3 scripts/init_compliance_assessment.py --requirements compliance_requirements.json --output compliance_assessment.json --publication-id <id> --revision-id <revisione>
python3 scripts/score_publication_compliance.py --requirements compliance_requirements.json --assessment compliance_assessment.json --gates compliance_gate_statuses.json --report COMPLIANCE_REPORT.md --json COMPLIANCE_REPORT.json
```

Il report assegna 1–10 a ogni requisito, aggrega per area e applica un cap quando un hard gate è rosso. Una modalità `audit_only` può terminare rossa con piano di correzione. Dopo la revisione, rieseguire e usare `scripts/compare_compliance_reports.py` e `scripts/compare_editorial_design_reports.py` per i delta before/after. Una modalità `revise` può essere consegnata soltanto con gate verdi, design 10/10 in ogni dimensione, livello target raggiunto, inventario finale e diff completi.

### 9. Continuità e archivio

Seguire `references/handoff_and_archive.md`. Creare master handoff più un handoff per ogni fase. Archiviare sorgenti, dataset, report QA, PDF, Markdown, web checkpoint e checksum in una struttura versionata. Non modificare il deliverable finale senza aggiornare la sorgente canonica e rieseguire audit.

## Regole di uscita

Consegnare soltanto quando:

| Gate | Condizione |
|---|---|
| Contenuti | Tutti gli hard gate verdi; nessun claim critico senza fonte; 10+10 e appendice aftermarket completi |
| Fotografie | Quantità e viste obbligatorie per ogni veicolo; qualità, provenienza, duplicati e review visiva verdi |
| Media | Manuali/articoli/video censiti; download autorizzati archiviati con SHA-256; link-only dichiarati |
| Buyer | Profilo completo; confronto a quattro livelli; copertura pesi sufficiente; nessuna falsa precisione |
| Slide | Cinque foto verdi, descrizione, prezzo medio datato e pro/contro per ogni veicolo |
| Catalogo | Add/archive/restore atomici; nessuna FK orfana; storico preservato e rollback disponibile |
| Simulatori | Catalogo condiviso; tutte le auto pubblicate nei due simulatori; feed, cache, fonti, override e test verdi |
| Densità | Parole e pagine nel target; nessuna pagina artificiosamente vuota |
| Tipografia | PDF renderizzato e verificato; nessun overflow, immagine mancante o tabella illeggibile |
| Software | Test, TypeScript, build e verifica responsive completati |
| Continuità | Handoff, manifest, checksum e archivio aggiornati |
| Revisione | Originale preservato; nuova versione, inventario, diff e changelog completi |
| Conformità | Punteggio 1–10 per requisito; aree e livello complessivo; cap hard gate e delta before/after |
| Volume unico | Tutti i veicoli attivi, appendici, confronti, marker e hash input verificati |
| Profondità | Ogni paragrafo/capitolo valutato; nessuna unità critica superficiale, vaga o ripetitiva |

Se una condizione non è verificabile, non dichiararla completa: riportare il blocco e continuare con un metodo alternativo o chiedere il dato necessario.

## Risorse

| Percorso | Uso |
|---|---|
| `references/detail_levels.md` | Scala 1–10 e calcolo pagine/parole |
| `references/deliverables.md` | Manifest dei deliverable obbligatori |
| `references/research_protocol.md` | Fonti, prove, social e deduplicazione |
| `references/usage_cost_model.md` | Scenario standard e formule energetiche |
| `references/financial_simulator.md` | Catalogo, finanza, offerte e refresh commerciale |
| `references/quality_gate_content.md` | Loop attendibilità/pertinenza/copertura |
| `references/photo_quality_gate.md` | Quantità, viste, qualità e provenienza foto |
| `references/media_archive.md` | Download autorizzati, link-only e checksum |
| `references/aftermarket_appendix.md` | Compatibilità, omologazione e rischi accessori |
| `references/pros_cons.md` | Dieci pro e dieci contro provati e non duplicati |
| `references/buyer_comparison.md` | Profilo e confronto multipiano/multilivello |
| `references/slide_cards.md` | Contenuto presentazione per veicolo |
| `references/catalog_lifecycle.md` | Add/archive/restore, snapshot e rollback |
| `references/quality_gate_typography.md` | Loop PDF e densità di pagina |
| `references/review_existing_publication.md` | Audit e revisione di pubblicazioni consegnate |
| `references/compliance_scoring.md` | Rubrica 1–10, cap hard gate e confronto before/after |
| `references/single_volume.md` | Assemblaggio multi-auto, deduplicazione e gate volume unico |
| `references/anti_thin_content.md` | Rubrica paragrafo/capitolo e ciclo ricerca-riscrittura-riesame |
| `references/editorial_database.md` | ID stabili, cross-reference, indici e page-map a due passaggi |
| `references/simulator_report_exports.md` | Stampa A4 e PDF locale dei due simulatori |
| `references/handoff_and_archive.md` | Versioni, handoff e Drive |
| `references/killer_features_roadmap.md` | Dieci evoluzioni opzionali prioritarie |
| `scripts/` | Validatori deterministici |
| `templates/` | Configurazione, indice, scenario e report QA |

Le funzioni della roadmap sono proposte, non capacità disponibili: dichiararle implementate soltanto dopo codice, test, gate, handoff e archivio verdi.
