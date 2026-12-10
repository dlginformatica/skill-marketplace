# pipeline-editoriale

Motore editoriale a contratto e gate per Claude, configurabile per progetto. Generalizza la tavola «La pipeline di scrittura» (StrategyProject, 2026) e la estende con gate sul master, controlli deterministici, pantheon a doppio livello, memoria con soglie, calendario, anonimizzazione verificata, tracciabilità e loop tipografico con OCR.

## Struttura

- `SKILL.md` — orchestratore: quando si attiva, ordine delle stazioni, rotte dei verdetti, regole dure.
- `references/00–14` — una scheda per stazione (scopo, ingresso, procedura, uscita, regola dura, fallimento e rotta).
- `assets/pipeline.config.schema.yaml` — schema della configurazione (fonte di verità).
- `assets/pipeline.config.template.yaml` — modello commentato con profilo d'esempio (dominio content).
- `assets/pipeline.config.example-document.yaml` — secondo profilo d'esempio (dominio mixed: pareri bilingui PDF+DOCX, newsletter mensile).
- `assets/config-editor.html` — editor nel browser, offline, generato dallo schema (`scripts/build_config_editor.py`).
- `assets/contratto.template.yaml`, `assets/ledger.template.md` — modelli per contenuto.
- `assets/contratto.schema.yaml` — schema formale del contratto di un contenuto.
- `scripts/` — `validate_config`, `run_gate`, `check_rendering`, `check_symmetry`, `check_anonymization`, `check_typography`, `render_document`, `verify_pdf_ocr`, `verify_docx`, `pantheon` (prompt isolati e conteggio dei voti), `memory` (memoria editoriale), `queue` (coda, dosaggio, SLA), `manifest_hash`, `build_config_editor`.
- `evals/run_regression.sh` — regressione completa della tabella del test harness.
- `evals/` — prompt di prova, asserzioni, fixture.

## Requisiti

Python 3.10+, `pyyaml`, `jsonschema`. Per i documenti: pandoc; wkhtmltopdf o xelatex o LibreOffice (LibreOffice obbligatorio per il DOCX); poppler-utils; tesseract-ocr con un pacchetto per ogni lingua di `typography.ocr.languages` (es. `ita`, `eng`). Un controllo non eseguibile fallisce, non passa.

## Avvio rapido

```
python scripts/validate_config.py assets/pipeline.config.template.yaml
python scripts/check_rendering.py assets/pipeline.config.template.yaml linkedin_personal evals/fixtures/post_buono.md
python scripts/run_gate.py pipeline.config.yaml contents/<content_id>/
```

Licenze: codice della skill © DLG Informatica, uso interno; `assets/vendor-js-yaml-4.1.0.min.js` è js-yaml (MIT, © Vitaly Puzrin).
