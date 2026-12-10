# Database editoriale e riferimenti dinamici

Usare il database SQLite come fonte canonica di ordine, gerarchia, numerazione, rimandi e indice. Non affidare la struttura a numeri digitati nel testo.

## Principi vincolanti

1. Assegnare un ID stabile a pubblicazione, volume, veicolo, capitolo, sezione, paragrafo, tabella, figura, nota e appendice.
2. Separare l'ID dalla posizione: spostare un nodo cambia numero e pagina, non l'ID.
3. Usare soltanto token `{{ref:ID:mode}}`, dove `mode` è `number`, `title`, `page` o `full`.
4. Registrare i termini analitici con `{{index:TERM_ID}}`; sinonimi e rinvii vivono nel database.
5. Eseguire modifiche strutturali con transazioni, snapshot e journal. Una rimozione è un'archiviazione reversibile.
6. Considerare la page-map valida soltanto per la revisione e il checksum del build che l'ha prodotta.
7. Conservare nel database `publication_title`, `publication_type`, `volume_title`, `revision_label` e `revision`; nessuno di questi valori può essere hard-coded nel tema.
8. Ogni sync o transazione `add/move/archive/restore/split/merge` incrementa la revisione e invalida page-map, indici, running matter e PDF.

## Pipeline

| Passaggio | Output | Hard gate |
|---|---|---|
| Import/sync | Nodi e token con ID stabili | Nessun ID duplicato o elemento senza parent valido |
| Render struttura | Markdown con numeri correnti e metadata Typst invisibili | Nessun token non-page irrisolto |
| Compilazione 1 | PDF provvisorio | Compilazione strict |
| Page-map | Pagina reale di ogni metadata `atlas-*` | Copertura completa dei nodi pubblicabili |
| Render finale | Indice generale, indice analitico e rimandi pagina aggiornati | Nessuna page-map stale |
| Compilazione 2+ | PDF finale con testatine e piè pagina | Stabilità della page-map, running matter e gate PDF verdi |

Il renderer inserisce `#metadata("NODE_ID") <atlas-NODE_ID>` prima di ogni nodo. Estrarre le pagine con `typst eval 'query(metadata)...location().page()'`; il metadata è locatable ma non visibile.

## Testatine, piè pagina e revisione

Nel volume unico la testatina mostra il nome della pubblicazione. Nei volumi separati mostra nome, tipo e titolo volume quando presente. Il piè pagina mostra `revision_label revision` e `pagina corrente / totale` su ogni pagina. Copertina e frontespizio possono avere una variante grafica, ma i metadati devono restare verificabili. Eseguire `scripts/audit_running_matter.py` dopo la page-map stabile; ogni pagina mancante o incoerente mantiene rosso il PDF gate.

## Indice generale e analitico

L'indice generale deriva da `parent_id`, `ordinal`, `kind` e titolo. L'indice analitico deriva da termini canonici, alias, occorrenze autorizzate e rinvii `vedi/vedi anche`; ordinare alfabeticamente e compattare pagine consecutive. Non dedurre termini dal solo conteggio delle parole.

## Revisione esistente

Importare la pubblicazione congelata, assegnare ID, sostituire i riferimenti numerici manuali con token, compilare e salvare baseline/page-map. Ogni revisione successiva produce nuovo snapshot e diff di numerazione; le numerazioni storiche restano nel journal e non vengono usate come ID.

## Rollback

Usare `scripts/rollback_editorial_database.py` per ripristinare uno snapshot. Il comando verifica l’integrità SQLite e la presenza della pubblicazione, conserva una copia pre-rollback dello stato corrente e sostituisce atomicamente il database. Dopo ogni rollback invalidare gli output derivati e rigenerare page-map, indice generale, indice analitico, rimandi e gate PDF.
