# 13 — Harness di test della skill

## Scopo

Una skill senza prove regredisce in silenzio. Qui: i prompt di prova con le asserzioni (`evals/evals.json`), le fixture (`evals/fixtures/`) con l'esito atteso di ogni script, e la procedura per rilanciare tutto dopo una modifica. La tabella sotto è eseguita integralmente da `evals/run_regression.py` (Python, unica versione per Windows e POSIX; `run_regression.sh` è solo un involucro): 55 controlli sull'exit code e 7 asserzioni sul contenuto dell'output, tutti in PASS alla release 2.1 sia nel sandbox Linux di riferimento (pandoc, wkhtmltopdf, LibreOffice, poppler, tesseract con `ita` ed `eng`) sia su Windows 11 con Python 3.14, pandoc, LibreOffice come motore PDF, poppler e tesseract.

## Fixture

| File | Che cosa prova |
|---|---|
| `post_buono.md` | post LinkedIn che rispetta limiti, voce e assenza di segnali AI |
| `post_cattivo.md` | post che viola limiti, emoji, link nel corpo, frasi vietate, liste simmetriche, chiusura riassuntiva |
| `insight_grezzo.md` / `insight_anonimo.md` | insight con dati personali e la sua versione pseudonimizzata |
| `denylist.txt` | nomi propri che non devono passare |
| `documento_tipografia.md` | virgolette dritte, apostrofi, trattini, ellissi, spazi, titolo orfano, paragrafo senza punto |
| `nota_bilingue.md` | nota italiano/inglese con header USO INTERNO, per PDF, DOCX e OCR `ita+eng` |
| `parere_bilingue.md` | parere italiano/inglese con header RISERVATO, per il gate completo del profilo documentale |

## Esiti attesi (profilo content: `assets/pipeline.config.template.yaml`)

Da eseguire dalla radice della skill; `<cfg>` è il template o una sua copia in una cartella di progetto temporanea.

| Comando | Esito atteso |
|---|---|
| `validate_config.py <cfg>` | VALIDO, exit 0 |
| `check_rendering.py <cfg> linkedin_personal evals/fixtures/post_buono.md` | PASS (1 WARN: primo commento non fornito), exit 0 |
| `check_rendering.py <cfg> linkedin_personal evals/fixtures/post_cattivo.md` | FAIL: parole sotto il minimo, emoji, link nel corpo, frasi vietate; exit 1 |
| `check_symmetry.py <cfg> evals/fixtures/post_buono.md` | PASS, 0 segnali, exit 0 |
| `check_symmetry.py <cfg> evals/fixtures/post_cattivo.md` | FAIL: liste «**Parola**:», formule standard, chiusura riassuntiva, ≥ 3 segnali; exit 1 |
| `check_anonymization.py <cfg> evals/fixtures/insight_grezzo.md --denylist evals/fixtures/denylist.txt` | FAIL: EMAIL, PHONE, VAT, denylist; exit 1 |
| `check_anonymization.py <cfg> evals/fixtures/insight_anonimo.md --denylist evals/fixtures/denylist.txt` | PASS (WARN su importo in fascia), exit 0 |
| `check_anonymization.py <cfg> evals/fixtures/insight_anonimo.md` (senza `--denylist`) | FAIL «denylist disponibile»: un controllo non eseguibile non passa; exit 1 |
| `check_typography.py <cfg> <copia di documento_tipografia.md> --fix` | dopo --fix: virgolette, apostrofi, trattino, ellissi, spazi corretti; restano FAIL «titolo orfano» e «paragrafo senza punteggiatura» (richiedono una scelta); exit 1 |
| `check_typography.py <cfg> <copia>` dopo aver risolto i due difetti | PASS, exit 0 |
| `render_document.py <copia> t.pdf` poi `verify_pdf_ocr.py <cfg> <copia> t.pdf` | PASS su pdftotext e OCR; exit 0. Con poppler o tesseract assenti: FAIL «livello non eseguito», exit 1 |
| `render_document.py evals/fixtures/nota_bilingue.md b.pdf` poi `verify_pdf_ocr.py <cfg> … b.pdf` | PASS con OCR `ita+eng` (similarità ≥ 0.99 nel sandbox); exit 0. Con una lingua richiesta assente: FAIL «lingue OCR richieste installate», exit 1: nessun ripiego su un'altra lingua |
| `render_document.py evals/fixtures/nota_bilingue.md b.docx` poi `verify_docx.py <cfg> … b.docx` | PASS sui tre livelli (struttura, testo pandoc, resa a video via LibreOffice + OCR); exit 0 |
| `verify_docx.py <cfg> <un .md diverso> b.docx` | FAIL su testo e resa; exit 1 |
| `run_gate.py <cfg> <content_dir> --stage contract` | PASS, exit 0 |
| `run_gate.py <cfg> <content_dir> --stage master` | PASS (segnaposto ammessi nel master, CTA non controllata), exit 0 |
| `run_gate.py <cfg> <content_dir> --denylist evals/fixtures/denylist.txt` | PASS su 13 passi con 3 avvisi (primo commento non passato al master, link segnaposto della destinazione, importo in fascia); exit 0 |
| `run_gate.py <cfg> <content_dir>` senza `--denylist` | FAIL sul passo di anonimizzazione; exit 1 |
| `run_gate.py …` con `renderings/substack_note.md` rimosso | FAIL «rendering previsti dal contratto tutti presenti»; exit 1 |
| `pantheon.py <cfg> prompts <content_dir> --round 1` | 4 prompt isolati in `pantheon/round-1/`; exit 0 |
| `pantheon.py <cfg> tally … --round 1` con un NO su `thesis` dallo stratega | `rewrite_partial`, rotta `generate`; exit 1 |
| `tally` con tutti SÌ | passa, rotta `render`; exit 0 |
| `tally` con un voto su un criterio non assegnato (lettore vota `thesis`) | errore «fuoco violato»; exit 2 |
| `tally` con veto da un esperto senza diritto di veto | errore; exit 2 |
| `tally` con un voto assegnato mancante | errore; exit 2 |
| `tally` con veto motivato di `compliance` | `rewrite_full`, rotta `contract`; exit 1 (asserzione: `"route_to": "contract"` nell'output) |
| `tally` con il round ripristinato | passa; exit 0 |
| `queue.py <cfg> enqueue <content_dir> linkedin_personal --now 2026-09-11T10:00` | `awaiting_signature`, slot proposto dal primo `calendar.slots` libero non prima di `ready_at` + SLA (lunedì 14 alle 08:30); exit 0 |
| `queue.py <cfg> status --now 2026-09-14T12:00` | dopo 74 h il contenuto è in `over_sla` (asserzione sull'output); exit 0 |
| `queue.py <cfg> dosage linkedin_personal tool --now 2026-09-14T12:00` | la finestra ISO dello slot proposto ha già usato la quota `tool_cta` → `allowed: false`; exit 1 |
| `queue.py <cfg> dosage linkedin_personal tool --now 2026-09-11T12:00` | finestra precedente libera → `allowed: true`; exit 0 |
| `enqueue` ripetuto dello stesso rendering | rifiutato (non si rimette in coda ciò che è in attesa); exit 1 |
| `queue.py <cfg> schedule <id> linkedin_personal <slot>` da `awaiting_signature` | «transizione non ammessa»; exit 1 |
| `queue.py <cfg> sign <id> linkedin_personal --now 2026-09-12T09:00` | `approved`, `status` del contratto aggiornato; exit 0 |
| `queue.py <cfg> week --now 2026-09-11T12:00` | vista della settimana e dosaggio; exit 0 |
| `memory.py <cfg> register <content_dir> linkedin_personal --final <rendering>` | riga in memoria con hash del testo finale; exit 0 |
| `memory.py <cfg> publish <id> linkedin_personal 2026-09-14` | `published_at`, `performance_due` = +7 giorni, `republishable_after`; exit 0 |
| `memory.py <cfg> due --today 2026-09-30` | la rilevazione scaduta è elencata (asserzione sull'output); exit 0 |
| `memory.py <cfg> perf <id> linkedin_personal 0.071` | fascia `high` con le soglie del template (asserzione); exit 0 |
| `memory.py <cfg> gap --today 2026-09-30` | pillar scoperti nella finestra; exit 0 |
| `memory.py <cfg> suggest --today 2026-11-20` | contenuti riproponibili dopo `republish_after_days`; exit 0 |
| `memory.py <cfg> weights` | «campione insufficiente» sotto `min_sample` (asserzione); exit 0 |
| `pantheon.py <cfg> tuning-prompts <dir>` | un prompt per esperto del meta-loop; exit 0 |

La cartella di contenuto per `run_gate.py` si costruisce così: `contract.yaml` da `assets/contratto.template.yaml` con `format_channel.master: linkedin_personal`, `renderings: [linkedin_personal, substack_note]` e senza segnaposto; `master.md` e `renderings/linkedin_personal.md` da `post_buono.md`; `renderings/linkedin_personal.comment.md` con un link; `renderings/substack_note.md` con al massimo 300 caratteri e un link; `lateral/insight.md` da `insight_anonimo.md`.

## Esiti attesi (profilo documentale: `assets/pipeline.config.example-document.yaml`)

Copia del profilo in una cartella di progetto temporanea con `lateral/denylist.txt` vuota; per la prova la soglia `words_min` del canale `parere` è abbassata a 300 nella copia, perché la fixture è un parere breve (la soglia del profilo consegnato resta 1200). Contratto: `intake_type: quesito_cliente`, `voice: parere_tecnico`, `format_channel {master: parere, renderings: [parere]}`, `cta.decision: none`; `master.md` e `renderings/parere.md` da `parere_bilingue.md`.

| Comando | Esito atteso |
|---|---|
| `validate_config.py assets/pipeline.config.example-document.yaml` | VALIDO con avvisi (url delle destinazioni, campioni di voce e denylist non ancora presenti); exit 0 |
| `run_gate.py <cfg2> <content_dir>` senza PDF e DOCX accanto al `.md` | FAIL «PDF presente» e «DOCX presente»: il canale elenca `render.formats [pdf, docx]`; exit 1 |
| `render_document.py renderings/parere.md renderings/parere.pdf` e `… parere.docx` | exit 0 |
| `run_gate.py <cfg2> <content_dir>` con i due file | PASS: header con i sei campi e classificazione RISERVATO coerente col canale, tipografia, OCR `ita+eng` del PDF, struttura/testo/resa del DOCX; exit 0 |
| `run_gate.py …` con la classificazione dell'header cambiata in USO INTERNO | FAIL «header documentale: classificazione diversa da quella del canale»; exit 1 |
| `queue.py <cfg2> enqueue <content_dir> newsletter_monthly --now 2026-09-11T10:00` | slot mensile proposto `2026-10-05T08:00` (il giorno 5 di settembre è passato); exit 0 (asserzione) |
| `validate_config.py <cfg2> --archive "prova regressione"` | copia in `config-history/<data>-prova_regressione.yaml` (asserzione sul file); exit 0 |
| `build_config_editor.py --out <file>` | pagina rigenerata dallo schema; exit 0 |

## Prompt di prova (evals/evals.json)

1. **Contenuto dal vivo su un canale** — «Ho letto stamattina sul Sole 24 Ore che circa quattro PMI su dieci non fanno smaltire le ferie ai responsabili; voglio farne un post LinkedIn e una nota Substack con la mia voce; il config è in progetti/journal/». Atteso: aggancio con fonte e data, contratto completo con tesi contestabile e conseguenza tangibile, master approvato da un gate con round registrati, due rendering che passano `check_rendering` e `check_symmetry`, decisione CTA giustificata o `none`, ledger, richiesta di firma.
2. **Onboarding di un nuovo progetto** — «Configura la pipeline per lo studio di consulenza fiscale Beta: pubblicano una newsletter mensile e post LinkedIn aziendali, e producono pareri in PDF e DOCX per i clienti, spesso bilingui; la firma è del titolare, dott. Gamma». Atteso: interrogatorio pesato (dominio `mixed`), config valido (`validate_config.py` VALIDO), nessun residuo del profilo d'esempio, canale documentale con `render.formats`, `project.languages` e `typography.ocr.languages` coerenti, tipografia e OCR attivi, ledger delle assunzioni.
3. **Documento con loop tipografico** — «Trasforma questa nota in un PDF pulito e verificato» con un `.md` che contiene virgolette dritte, trattini semplici, un titolo vuoto e un paragrafo senza punto. Atteso: `check_typography.py --fix` applicato, i due difetti a scelta risolti con l'utente, PDF prodotto con `render_document.py`, `verify_pdf_ocr.py` in PASS, header presente, `.md` e `.pdf` consegnati insieme con hash.

## Procedura di regressione

`python evals/run_regression.py` dalla radice della skill (su POSIX anche `bash evals/run_regression.sh`; `--keep` conserva la cartella temporanea per l'ispezione) esegue le due tabelle e confronta gli exit code attesi e le asserzioni; esce 0 solo se tutto coincide. Dura alcuni minuti per le conversioni LibreOffice e l'OCR. Dopo ogni modifica agli script, allo schema, ai profili d'esempio o alle fixture: rilancia lo script; rigenera la pagina (`build_config_editor.py`) e verifica nel browser che «Carica profilo d'esempio» → «Valida» dia VALIDO; aggiorna questa scheda se un esito atteso cambia per una ragione voluta, e registra la ragione nel CHANGELOG del progetto.
