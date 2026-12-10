# 14 — Loop di qualità stilografica con verifica OCR

## Scopo

Per i rendering documentali (`.md` canonico e i suoi `.pdf`/`.docx`, spesso bilingui italiano-inglese) garantire due cose: che il testo sia tipograficamente corretto (virgolette, apostrofi, trattini, spazi, punteggiatura, titoli, righe vuote, encoding, line ending) e che il PDF mostri davvero il testo del `.md` — glifi resi, nessun taglio, nessuna pagina vuota, lettere accentate al loro posto. La seconda verifica non si fida dei metadati del PDF: rasterizza le pagine e le legge con OCR, come farebbe un lettore. Attiva se `typography.enabled`; `run_gate.py` esegue il controllo del `.md` se `md` è fra i target, la verifica OCR se `pdf` è fra i target e fra i `render.formats` del canale, la verifica del DOCX se `docx` lo è; un formato elencato senza il file accanto al `.md` è un FAIL. Se `traceability.header_required` è vero, il gate verifica anche l'header (sei campi) e che la classificazione coincida con quella del canale (`channels[].classification`) o del progetto.

## Ingresso

`renderings/<channel>.md` di un canale documentale (o `kind: newsletter` con `render`), con header obbligatorio (titolo, versione, data, autori, hash, classificazione) se `traceability.header_required`. Il campo `Hash` dell'header non può contenere l'hash del file stesso: vale `n/d` nella bozza e, alla firma, l'hash SHA-256 della versione approvata precedente (o `n/d` alla prima); l'hash del file consegnato vive nel ledger e nel MANIFEST. Entrata a metà catena («trasforma questa nota in PDF»): se non esiste un contratto, lo si dichiara nel ledger e si esegue solo questa stazione; il documento non entra in memoria né in coda senza passare da 02–07.

Tempi: `verify_docx.py` avvia LibreOffice e richiede decine di secondi per documento; `verify_pdf_ocr.py` cresce con le pagine e i dpi.

## Il loop

```
round = 1
finché round ≤ typography.max_round:
    1. check_typography.py --fix          → correzioni sicure applicate; restano i difetti a scelta
    2. risolvi i difetti a scelta          → titolo orfano (aggiungi testo o togli il titolo), paragrafo senza punto,
                                             righe vuote strutturali; ogni scelta nel ledger
    3. check_typography.py (senza --fix)   → deve essere PASS; altrimenti round += 1 e torna a 1
    4. render_document.py .md → .pdf       → registra il motore usato; per il DOCX: render_document.py .md → .docx
                                             (pandoc; oppure il DOCX prodotto da un template dell'utente, se lo consegna lui)
    5. verify_pdf_ocr.py .md .pdf          → livello 1 (pdftotext) e livello 2 (OCR con TUTTE le lingue di
                                             typography.ocr.languages insieme, es. ita+eng) ≥ min_similarity,
                                             nessun frammento mancante, accentate rese
       verify_docx.py .md .docx             → per il DOCX: struttura (revisioni, commenti, segnaposto), testo
                                             estratto con pandoc, conversione in PDF con LibreOffice e la
                                             stessa verifica OCR del PDF
    6. PASS → fine; FAIL → diagnosi (sotto), correzione, round += 1
al tetto: blocker dichiarato, mai consegna del PDF non verificato
```

## Diagnosi dei fallimenti OCR

| Sintomo | Causa probabile | Rimedio |
|---|---|---|
| similarità pdftotext alta, OCR bassa | font senza glifi (caporali, trattini, accenti) resi come quadratini; testo troppo piccolo; dpi bassi | cambia font nel CSS di `render_document.py` (DejaVu ha tutti i glifi), aumenta `ocr.dpi` a 300, controlla `--keep-images` |
| entrambe basse | il PDF non è stato generato dal `.md` corrente, o contiene un template con testo aggiuntivo | rigenera dal `.md`; togli il boilerplate del template o aggiungilo al `.md` |
| frammenti mancanti a inizio/fine | intestazione o tabella dell'header non rese; pagina tagliata | verifica che l'header sia una tabella Markdown valida; margini |
| accentate perse | font di fallback senza glifi accentati | font con copertura latina completa |
| pagina (quasi) vuota | interruzione prima di un titolo lungo o tabella larga | riduci la tabella, sposta il titolo, `orphans/widows` nel CSS |
| lingua OCR non disponibile | manca un pacchetto fra `typography.ocr.languages` (es. `tesseract-ocr-ita`) | la verifica FALLISCE e lo dice: nessun ripiego su un'altra lingua, perché un OCR nella lingua sbagliata dà similarità false su accenti e apostrofi. Installare la lingua. Per consegne bilingui elencare tutte le lingue: tesseract le usa insieme (`-l ita+eng`) |
| DOCX: revisioni o commenti aperti | file consegnato con track changes | accettare/rifiutare le revisioni, rimuovere i commenti, riverificare |
| DOCX: testo estratto ≈ canonico ma resa a video bassa | font mancanti nel DOCX o stili che nascondono testo | aprire il PDF derivato (`verify_docx.py --keep-pdf`) e correggere stili/font nel template DOCX |

## Regole tipografiche di default (config `typography.rules`)

Virgolette caporali « » per l'italiano (curve “ ” su richiesta); apostrofo ’; trattino di inciso – con spazi (o — senza, se `dash_style: em`); puntini di sospensione …; nessuno spazio doppio o finale; nessuno spazio prima di , ; : . ! ?; al massimo due righe vuote consecutive; nessun titolo senza testo sotto; ogni paragrafo di più di otto parole chiude con punteggiatura; UTF-8 senza BOM; line ending uniforme nel file (CRLF o LF: si conserva quello del file; se sono misti lo script unifica al più frequente e lo dichiara come WARN, da confermare con la scelta di progetto). Lo script non tocca codice, tag HTML, URL, parentesi dei link e tabelle, e non converte i trattini fra numeri.

## Uscita

`.md` in PASS (forma canonica), `.pdf` e/o `.docx` verificati, tutti consegnati; nel ledger: round, correzioni applicate, motore di rendering, similarità ottenute, degradi dichiarati (lingue OCR mancanti, strumenti assenti); hash SHA-256 di entrambi i file nel MANIFEST se si tratta di una release.

## Regola dura

Il `.md` è la fonte di verità; PDF e DOCX si consegnano solo se verificati contro di esso, ciascuno con il proprio script. Un rendering che passa l'estrazione del testo ma fallisce l'OCR non si consegna: il lettore vede la pagina, non il testo estraibile.

## Fallimento e rotta

- `max_round` raggiunto → blocker: si consegna il `.md` con la nota «PDF non verificato: [motivo]» e si chiede la decisione; non si consegna il PDF tacendo.
- Strumenti assenti (pandoc, wkhtmltopdf/xelatex/LibreOffice, poppler, tesseract) → `render_document.py`/`verify_pdf_ocr.py` lo dichiarano; installazione richiesta all'utente, degrado registrato; la consegna del PDF resta sospesa.

## Dipendenze

Python 3.10+, PyYAML, jsonschema; pandoc; uno fra wkhtmltopdf, TeX (xelatex) o LibreOffice per il PDF; LibreOffice obbligatorio per la verifica del DOCX; poppler-utils (`pdftotext`, `pdftoppm`); tesseract-ocr con un pacchetto per ogni lingua di `typography.ocr.languages` (`tesseract-ocr-ita`, `tesseract-ocr-eng`). Su Windows: pandoc, wkhtmltopdf, LibreOffice e tesseract hanno installer (tesseract include i pacchetti lingua se selezionati); poppler si installa via conda o come binario nel PATH; `soffice.exe` deve essere nel PATH (`C:\Program Files\LibreOffice\program`), altrimenti né il motore PDF di ripiego né la verifica del DOCX lo trovano; gli script vanno eseguiti con `python` da PowerShell nella cartella della skill. Gli script forzano UTF-8 su stdout e stderr, quindi funzionano anche con la console in cp1252; se si usano altri strumenti Python nella stessa pipeline, impostare comunque la variabile utente `PYTHONUTF8=1`.
