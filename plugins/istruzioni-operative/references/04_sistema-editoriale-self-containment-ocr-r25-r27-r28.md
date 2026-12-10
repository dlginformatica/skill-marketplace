<!-- Titolo: Sistema editoriale R25, self-containment R27, verifica OCR R28. Versione: 8.5.2. Data: 10 dicembre 2026. Autori: utente (testo delle regole), assistente Claude (divisione in moduli). Hash: vedi MANIFEST.md della release. Classificazione: PUBBLICO, per pubblicazione disposta dall'utente il 4 dicembre 2026. Origine: corpus esteso v.6.4 (SHA-256 6f9019b35365400fe5d92df310602f6bfba701408de067ea71dc89232057bf13), testo riprodotto senza modifiche. Dalla v.8.0 il modulo aggiunge, dopo il testo del corpus v.6.4 lasciato invariato, il dettaglio operativo recuperato dal corpus esteso v.4.0 e, dove indicato, dalla v.1.2; le armonizzazioni sono elencate nel DIFF della release. -->

## BLOCCO VII — SISTEMA EDITORIALE (R25) [attivabile a L2, proposto a L3]

**R25 Git + SQLite a granularità di paragrafo.** Repository Git in radice progetto; database `db/editoriale.sqlite`; entità con UUID (capitolo, sezione, paragrafo, asset con `embed_status`, citazione, decisione, assunzione R32, stato epistemico R33, fonte R34, round_qa, output_skill) ancorate nel MD con `<!-- uuid:… tipo:… -->`; intervento puntuale su singola entità; sincronia con release R3 (tag); tooling in `tools/editoriale/`; quality gate dedicato (integrità referenziale, ancore orfane, hash); archiviazione e teardown disciplinati. Schema SQL canonico e dodici sub-rules nel corpus esteso.

## BLOCCO VIII — SELF-CONTAINMENT E VERIFICA TIPOGRAFICA (R27, R28) [L2–L3 secondo destinazione]

**R27 Embedding asset nel sorgente MD.** Raster come data URI base64, vettoriali come SVG inline; originali conservati in `02_MEDIA/asset_visuali/` e registrati in MANIFEST; compressione per destinazione (300 DPI stampa, 150 schermo); limite 10 MB per file MD, oltre → suddivisione R22; tooling `embed-assets`, `extract-assets`, `sync-check-assets`; al quality gate nessun riferimento esterno residuo quando R27 è attivo (violazione = R9.14); esenzioni motivate e contate. R27 è obbligatorio solo quando self-containment, pubblicazione, archiviazione o riproducibilità lo richiedono; negli altri casi è proposto.

**R28 Verifica OCR del PDF con loop di conformità.** Strumento default Tesseract (dizionario italiano) salvo tool più adeguato dichiarato in ENVIRONMENT; metriche: CER ≤ 0,5%, WER ≤ 1,0%, Missing/Extra Text Ratio = 0%, Layout Integrity pass; loop: OCR → classificazione errori (A tipografia, B impaginazione, C caratteri speciali, D ordine, E compressione, F falso positivo) → correzione mirata → rigenerazione → ripetizione; soglia 7 iterazioni poi blocker R19; tracciamento `OCR-LOOP.md`; consegna anticipata vietata solo per PDF soggetti a R28. R28 è obbligatoria per PDF definitivi destinati a pubblicazione, deposito, invio istituzionale o uso esterno formale; è opzionale/proposta per bozze, memo interni e documenti non destinati a circolazione formale.

## DETTAGLIO OPERATIVO DEL BLOCCO VIII (R27, R28)

Vale la regola di lettura del dettaglio enunciata nel modulo 02. In particolare: R27 e R28 restano condizionali come stabilito dal testo sintetico; il dettaglio che segue indica come applicarle quando sono attive. Le soglie CER e WER del testo sintetico coincidono con quelle del testo principale indicate in R28.3; le soglie più larghe di R28.3 valgono solo per didascalie, note e testo accessorio.

### R27 — Embedding degli asset nel sorgente Markdown: dettaglio operativo

#### R27.1 — Principio

Quando R27 è attiva, ogni immagine, fotografia, diagramma, illustrazione, elemento grafico referenziato in un deliverable testuale Markdown è incorporato direttamente nel sorgente `.md` canonico mediante data URI base64 per i raster e mediante markup SVG inline per i vettoriali. Il sorgente Markdown è quindi self-contained: contiene l'intero contenuto testuale e l'intero contenuto grafico in un singolo file, autonomamente apribile, leggibile e renderizzabile senza dipendenze da risorse esterne. Il principio rafforza R3.7.5 e R3.7.

#### R27.2 — Formati supportati e conversioni

I formati raster ammessi all'embedding sono PNG, JPEG, GIF, WebP, AVIF. I formati vettoriali ammessi all'embedding sono SVG con inclusione XML diretta. Formati binari di formato dedicato (TIFF, EPS) sono convertiti in PNG o JPEG di equivalente qualità tipografica prima dell'embedding. La conversione conserva risoluzione, profondità di colore e spazio colore appropriati alla destinazione. Quando un asset originale è già in formato ammesso e di qualità adeguata, è incorporato senza ricodifica per evitare perdite di qualità.

#### R27.3 — Sintassi canonica dell'embedding

Per immagini raster la sintassi canonica è:

```markdown
![alt text descrittivo](data:image/<formato>;base64,<contenuto_base64>)
```

Dove `<formato>` è uno fra `png`, `jpeg`, `gif`, `webp`, `avif` e `<contenuto_base64>` è la stringa base64 dell'asset. L'attributo `alt` è obbligatorio: deve essere descrittivo dell'immagine, utilizzabile come fallback testuale per accessibilità, e deve coincidere semanticamente con la didascalia visibile quando presente.

Per i vettoriali SVG la sintassi canonica preferita è l'inclusione XML diretta:

```markdown
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" ...>
  <!-- contenuto SVG -->
</svg>
```

L'inclusione XML diretta è preferita all'embedding base64 dello SVG per tre ragioni: preserva la scalabilità nativa del vettoriale; preserva l'accessibilità delle etichette `<title>` e `<desc>` interne; consente la modifica testuale puntuale dell'SVG nel sorgente Markdown.

#### R27.4 — Originali e canonical asset registry

Gli originali in alta risoluzione sono comunque conservati nella cartella `02_MEDIA/asset_visuali/` del progetto. Per ciascun originale è registrato in `MANIFEST.md` il nome del file, la dimensione in byte, l'hash SHA-256 calcolato sull'originale (non sulla forma base64 incorporata), il formato, le dimensioni in pixel se raster, le dimensioni di viewBox se vettoriale, la classificazione di riservatezza, l'eventuale attribuzione e provenienza. Quando R25 è attivo, ogni asset originale riceve UUID di entità di tipo `asset` con `file_path` puntato all'originale, `hash_file` calcolato sull'originale, e campo `embed_status` ∈ {`pending`, `embedded`, `exempt`} che traccia lo stato di embedding nel sorgente Markdown canonico.

#### R27.5 — Compressione, qualità e dimensioni

Le immagini sono ottimizzate prima dell'embedding secondo i criteri seguenti:

- **PNG**: quantizzazione lossless quando l'immagine è grafica con poche tonalità; profondità 8 bit per canale; spazio colore sRGB.
- **JPEG**: qualità almeno 85 per fotografie di destinazione stampa (300 DPI), qualità almeno 80 per fotografie di destinazione schermo (150 DPI); subsampling 4:4:4 per tipografia leggibile incorporata.
- **WebP**: qualità almeno 80, modalità VP8L (lossless) per grafica con testo, VP8 (lossy) per fotografie.
- **AVIF**: qualità almeno 75, modalità lossless preferita per grafica con testo.
- **SVG**: minificazione con preservazione di `<title>`, `<desc>`, attributi semantici; rimozione di metadati editoriali non funzionali.

Le dimensioni in pixel sono adeguate alla destinazione finale: 300 DPI per stampa, 150 DPI per schermo. Dimensioni eccessive rispetto alla destinazione sono ridotte mediante ridimensionamento di alta qualità (Lanczos o bicubico) prima della codifica.

#### R27.6 — Limite dimensionale per file Markdown

Quando un singolo file Markdown supera 10 MB per effetto degli asset incorporati si valuta la suddivisione in più file (per esempio capitolo per capitolo) ai sensi di R22, ciascuno con i propri asset incorporati. Questa è soglia operativa, non vincolante in assoluto: deliverable di particolare ricchezza grafica possono giustificare file singoli più grandi se le motivazioni sono dichiarate in `BRIEF.md` e il rendering è verificato funzionante. Per progetti con elevatissima densità grafica è ammessa la deroga «embedding selettivo» con annotazione esplicita in `MANIFEST.md`.

#### R27.7 — Tooling di embedding

La cartella `tools/editoriale/` contiene, quando R27 è attivo: `embed-assets` (converte Markdown con riferimenti esterni in self-contained, idempotente), `extract-assets` (inverso, ripristina riferimenti esterni), `sync-check-assets` (verifica hash originale ↔ incorporato; discrepanze segnalate come blocker R19; integrato negli hook pre-commit di R25).

#### R27.8 — Verifica al quality gate

R5.1 verifica, quando R27 è attivo, che ogni riferimento ad immagine nel sorgente Markdown canonico sia in forma di data URI base64 o di markup SVG inline. Riferimenti esterni a file (`![alt](./image.png)`, `![alt](https://example.com/image.png)`) sono trattati come errori IMPORTANTE secondo R14 e devono essere convertiti prima della consegna. La verifica è automatizzata mediante regex di scansione del sorgente Markdown e produce esito booleano annotato in `REVIEW.md`.

#### R27.9 — Esenzioni dichiarate

Quando R27 è attiva, l'embedding è obbligatorio per i deliverable testuali Markdown di consegna definitiva. Sono esenti: file di lavoro intermedi non destinati a consegna esterna; sorgenti destinati a sistemi di pubblicazione che richiedono asset separati per loro convenzione architetturale (Hugo, Jekyll, GitBook, Sphinx, Docusaurus) ove esplicitamente dichiarato in `BRIEF.md`; deliverable di sola consultazione interna senza vincoli di portabilità; file di sorgente in cui il singolo asset eccede una dimensione tale da rendere impraticabile l'embedding. Le esenzioni sono registrate in `DEROGHE-PERMANENTI.md` del progetto.

#### R27.10 — Interazione con R28

Quando R27 è attivo, gli asset incorporati nel sorgente Markdown sono renderizzati nel PDF di output. La verifica OCR R28 include la verifica che l'alt text dell'asset sia leggibile come testo accessibile nel PDF (se il motore di rendering supporta PDF/UA), che la didascalia testuale associata all'asset sia presente, leggibile, nell'ordine corretto, e che il rendering dell'asset non sia stato troncato, ridimensionato in modo errato, sovrapposto ad altri elementi.

### R28 — Verifica OCR del PDF con loop di conformità: dettaglio operativo

#### R28.1 — Principio

Quando R28 è obbligatoria o attivata (PDF definitivi destinati a pubblicazione, deposito, invio istituzionale o uso esterno formale), il PDF prodotto come deliverable di rendering (R3.7) è sottoposto a verifica OCR della qualità tipografica. La verifica confronta il testo estratto via OCR dal PDF rispetto al contenuto testuale del sorgente Markdown canonico (che, quando R27 è attiva, è self-contained). Discrepanze rilevate attivano il loop di correzione descritto in R28.4, iterato fino a perfetta conformità misurata mediante le metriche oggettive di R28.3.

#### R28.2 — Strumenti di OCR canonici

Strumenti raccomandati: **Tesseract OCR** (open source, supporto italiano nativo con `tessdata/ita.traineddata`, accuratezza alta su tipografia standard, offline, gratuito — strumento predefinito di R28); **Google Cloud Vision OCR** (commerciale, accuratezza massima su tipografia complessa); **Microsoft Azure AI Document Intelligence** (ottimizzato per documenti strutturati, layout complessi, tabelle); **ABBYY FineReader Engine** (commerciale, accuratezza ulteriormente superiore). Lo strumento adottato è dichiarato in `BRIEF.md` D-PF-14c e registrato in `REGOLE-PERMANENTI.md`.

#### R28.3 — Metrica di conformità

- **Character Error Rate (CER)** = numero di caratteri errati / numero totale di caratteri nel sorgente Markdown. Soglia: ≤ 0,5% per testo principale, ≤ 1,0% per didascalie e note. Calcolato via distanza di Levenshtein normalizzata.
- **Word Error Rate (WER)** = numero di parole errate / numero totale di parole. Soglia: ≤ 1,0% per testo principale, ≤ 2,0% per testo accessorio.
- **Missing/Extra Text Ratio** = percentuale di parole presenti nel sorgente ma assenti nel testo OCR (missing) + percentuale di parole presenti nel testo OCR ma non nel Markdown (extra). Soglia: zero per cento.
- **Layout Integrity Check** = verifica strutturale che l'ordine di paragrafi, sezioni, didascalie nel PDF coincida con l'ordine nel sorgente Markdown. Soglia: pass integrale.

Le soglie sono dichiarate in `REGOLE-PERMANENTI.md` di progetto e possono essere derogate verso l'alto (più severe) ma non verso il basso senza decisione utente Q-NN motivata.

#### R28.4 — Loop di correzione iterativo

In presenza di discrepanze sopra soglia il processo segue il loop seguente, iterato fino a conformità:

1. **Analisi della causa**. L'errore è classificato per categoria:
   - **A — Rendering tipografico**: font mancante, glifo non disponibile, fallback su carattere errato.
   - **B — Impaginazione**: paragrafo tagliato fra pagine, didascalia disgiunta dall'immagine, hyphenation errata, orfano/vedovo tipografico.
   - **C — Caratteri speciali**: apostrofi tipografici, accenti, virgolette caporali, simboli matematici, lettere accentate non latine, glifi Unicode in piano superiore.
   - **D — Ordine di rendering**: sezioni invertite, asset fuori contesto, footnote disgiunte dal punto di richiamo.
   - **E — Qualità di compressione del PDF**: testo come immagine non selezionabile, compressione lossy, embedding incompleto dei font.
   - **F — Errore di OCR stesso (falso positivo)**: glifo tipograficamente corretto riconosciuto erroneamente. Da escludere dalla metrica con prova visiva manuale.

2. **Correzione mirata**. La correzione è applicata alla causa identificata:
   - Per Categoria A: aggiornamento font installato, configurazione del fontset nel motore di rendering, inclusione di font fallback Unicode-complete.
   - Per Categoria B: modifica del template di rendering (margini, interlinea, regole di paragrafo, hyphenation), inserimento di break espliciti.
   - Per Categoria C: correzione dell'encoding (UTF-8 senza BOM ai sensi di R4.2), controllo della tabella di mapping caratteri, sostituzione di glifi problematici.
   - Per Categoria D: ristrutturazione del sorgente Markdown, uso di ancore di sezione esplicite.
   - Per Categoria E: riconfigurazione del motore di rendering per garantire embedding del font, riduzione del livello di compressione.
   - Per Categoria F: esclusione dell'errore dalla metrica con annotazione in `OCR-LOOP.md`.

3. **Rigenerazione del PDF**. Il PDF è rigenerato con la correzione applicata. Hash SHA-256 ricalcolato in `MANIFEST.md`. Quando R25 è attivo, l'entità del PDF riceve nuova riga in `revisions`.

4. **Nuova verifica OCR**. La verifica R28.3 è ripetuta sul PDF rigenerato. In caso di nuova discrepanza si ripete il ciclo dal punto 1.

5. **Tracciamento del loop**. Ogni iterazione è registrata in `OCR-LOOP.md` con numero di iterazione progressivo, categoria dell'errore, descrizione puntuale con riferimento `pagina:posizione` PDF e `file:linea` Markdown, correzione applicata, esito della verifica successiva. Il file è soggetto a R3.3 e R20.

#### R28.5 — Criterio di terminazione

Il loop termina quando una verifica successiva produce simultaneamente CER ≤ 0,5%, WER ≤ 1,0%, Missing/Extra Text Ratio = 0%, e Layout Integrity Check pass integrale. Errori di Categoria F sono esclusi dalla metrica con prova visiva manuale documentata.

#### R28.6 — Sincronia con R14 e R25

Le iterazioni del loop OCR sono integrate nella rilettura spietata R14 quando R14 è attivo: gli errori OCR sopra soglia sono trattati come CRITICO o IMPORTANTE secondo la severità; sono catalogati nei controlli F3 (errori tipografici) e F5 (immagini) di R14.1. Una iterazione del loop R28 corrisponde a un giro G{N} di R14. Quando R25 è attivo, le iterazioni producono righe nella tabella `qa_rounds` con `metodologia = 'R28'`.

#### R28.7 — Soglie di costo computazionale

Per ciascun deliverable PDF è dichiarata una soglia massima di iterazioni del loop in `PLAN.md` con default sette iterazioni. Il superamento della soglia attiva un blocker R19 strutturato in cui l'utente sceglie fra: **proseguire con ulteriori iterazioni** con motivazione; **accettare la non-conformità residua come limite consapevole** dichiarata in `REVIEW.md`; **sospendere il deliverable** rinviandolo a successivo ciclo. La scelta è registrata in `DECISIONI.md` come Q-NN.

#### R28.8 — Esenzioni dichiarate

La verifica OCR è obbligatoria per i PDF del perimetro indicato nel testo sintetico di R28. Sono esenti dalla verifica completa: PDF di lavoro intermedio non destinati a consegna definitiva; PDF di anteprima per validazione visiva R16; PDF generati automaticamente da pipeline produttive certificate (registrazione in `OCR-CERTIFICAZIONI.md` con parametri della pipeline; per pipeline certificate è raccomandata una verifica OCR a campione); PDF di consegna interna a basso impatto. Le esenzioni sono registrate in `DEROGHE-PERMANENTI.md`.

#### R28.9 — Tooling

La cartella `tools/ocr-verify/` del progetto contiene, quando R28 è attivo:

- `ocr-extract`: estrazione del testo OCR dal PDF mediante lo strumento dichiarato. Output in `ocr/extract-<deliverable>-iter<N>.txt`.
- `compare-md-pdf`: confronto testuale fra Markdown sorgente e testo OCR estratto. Calcolo di CER, WER, Missing/Extra Text Ratio. Output in `ocr/compare-<deliverable>-iter<N>.json`.
- `layout-check`: verifica dell'ordine sequenziale di paragrafi, sezioni, didascalie. Output in `ocr/layout-<deliverable>-iter<N>.json`.
- `ocr-report`: generazione di `OCR-REPORT-<deliverable>-iter<N>.md` con sintesi delle metriche, elenco degli errori per categoria, raccomandazione di causa.
- `ocr-loop-controller`: orchestratore del loop completo (estrazione → confronto → layout → report → decisione di iterazione successiva o terminazione).

I tool sono integrati con il commit hook quando R25 è attivo: la conformità OCR è precondizione per il commit di un PDF aggiornato nel repository di progetto.

#### R28.10 — Interazione con R27

Quando R27 è attivo, gli asset grafici incorporati nel sorgente Markdown sono renderizzati nel PDF di output. La verifica R28 include i seguenti controlli specifici per gli asset: verifica che l'alt text dell'asset, presente nel sorgente Markdown, sia leggibile come testo accessibile nel PDF (se il motore di rendering supporta PDF/UA); verifica che la didascalia testuale associata all'asset sia presente, leggibile, nell'ordine corretto rispetto all'asset; verifica che il rendering dell'asset non sia stato troncato, ridimensionato in modo errato, sovrapposto ad altri elementi. Errori specifici di rendering di asset sono catalogati nel controllo F5 di R14 e Categoria A o B di R28.4.
