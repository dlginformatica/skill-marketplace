# corso-portale-autoformazione — § 10 — Gotcha noti

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0.

## 10. Gotcha noti

- `gh api` può essere bloccato: licenze con `git ls-remote`, clone parziale o raw.githubusercontent.com.
- Il disco di Google Drive per desktop non si monta nella shell del dispositivo («failed to mount»): la copia si fa con PowerShell e robocopy, non con `device_bash`. La lettera del disco non identifica l'account: conta la descrizione in `Get-PSDrive`.
- Dal container il push di un tag verso GitHub si interrompe («unexpected disconnect»): la release con il suo tag si crea dal browser integrato.
- `ocr_campione.py` di al30, fino al 29/11/2026, riscriveva per intero `OCR-CAMPIONE.md`: le versioni corrette aggiornano solo la tabella dei campioni e la data.
- PyMuPDF non è installato: usare `pdftoppm`, `pdftotext` e PIL.
- Il validatore delle monografie legge la pagina compilata. Il controllo Y9 rifiuta `password=` seguito da un valore.
- `printf %02d` con 08 e 09 stampa un avviso innocuo di numero ottale.
- Le Slides sono una copia dei deck locali: una correzione non ripubblicata fa divergere le due versioni.
- Nel container GitHub risponde 403 per i repository non collegati alla sessione: link e versioni su GitHub si controllano con l'agente.
- Alcuni siti di documentazione rispondono 404 al controllo automatico ma mostrano la pagina nel browser (caso visto su docs.openwebui.com): un «rotto» si conferma sempre prima di correggere.
- I generatori di al30 presuppongono le cartelle `md/` e `materiali/{html,md,pdf,pptx,slides}`: `applica-modello.py` le crea.
- `slides.mjs` controlla il numero di slide prodotte: se si cambia `slide_per_presentazione` va rilanciato `configura.py`.
- `style.css` di al30 definisce già le classi `.esito`, `.ok` e `.ko`: gli stili della pagina d'esame usano nomi propri (`esito-esame`, `esito-ok`, `esito-ko`). L'etichetta di modulo non usa il colore del modulo come sfondo, perché con testo bianco alcuni colori di al30 non raggiungono il contrasto WCAG.
- `applica-modello.py` copia sempre gli strumenti dell'esame; il collegamento da `index.html` e `materiali.html` si aggiunge a mano solo se `pagina_esame` è attivo.

---

IDENTITÀ: corso-portale-autoformazione v2.3.0 — codice 80445B — gate 2026-12-10
