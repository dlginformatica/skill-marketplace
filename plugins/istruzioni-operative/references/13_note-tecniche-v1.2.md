<!-- Titolo: Note tecniche recuperate dalla v.1.2. Versione: 8.5.2. Data: 10 dicembre 2026. Autori: utente (testo delle regole della v.1.2), assistente Claude (selezione e note). Hash: vedi MANIFEST.md della release. Classificazione: PUBBLICO, come gli altri moduli della skill. Origine: `CLAUDE_v1.2_integrato.md` (v.1.2, 29 maggio 2026), testo riprodotto senza modifiche salvo dove indicato. -->

# NOTE TECNICHE RECUPERATE DALLA v.1.2

Le voci che seguono provengono dalla v.1.2 delle istruzioni, le cui integrazioni non erano confluite nelle versioni successive. Per decisione dell'utente del 4 dicembre 2026 non sono regole vincolanti: sono note tecniche, da consultare quando ricorre la situazione descritta. Dipendono da strumenti, versioni e ambienti precisi, che possono essere cambiati: prima di applicarle si verifica che la situazione sia ancora quella descritta (R41, R44). Le cinque integrazioni di portata generale della v.1.2 sono invece regole, collocate nei moduli 02 e 03: R3.4.1, R5.6, R9.17, R19.6, R23.6.

Avvertenze di lettura. NT-1: la regola vigente R3.1 chiede l'impronta SHA-256 intera in `MANIFEST.md`; la forma troncata è ammessa solo nel corpo dei documenti, mai nel manifesto. NT-3: la firma editoriale si usa solo se l'utente la richiede e nel rispetto di R7 (nessun dato identificativo senza autorizzazione). NT-4: è superata dalla regola R3.6 sulle release immutabili; resta come descrizione della prassi storica. NT-8: il divieto di troncamento vigente è R9.1 con R22.

### NT-1 — Impronta troncata (v.1.2, R3.1)

R3.1 Una sola v.x.y/ per progetto. Hash SHA-256 individuali in MANIFEST.md, **troncati ai primi 16 caratteri esadecimali** (compromesso compattezza/collisioni per corpus documentali di scala usuale).

### NT-2 — Header in formato YAML (v.1.2, R3.4)

R3.4 **Header YAML obbligatorio** in cima a ogni documento testuale: titolo, versione, data, autori (firma canonica «Committente · Claude»), classificazione, e ulteriori campi di pertinenza (release di riferimento, documento principale correlato, oggetto, modifiche rispetto alla versione precedente, hash quando pertinente).

### NT-3 — Firma editoriale (v.1.2, R3.4.2)

R3.4.2 **Firma editoriale canonica** «Committente · Claude» (denominazione del committente, separatore punto centrato, denominazione del consulente) uniforme su tutti i deliverable, riconoscendo che il deliverable è prodotto dal consulente operativo sotto la commissione e con la responsabilità decisionale del committente.

### NT-4 — Cartella `storico/` (v.1.2, R3.6)

R3.6 Release immutabili. Modifica = nuova v.x.y/. I file storici archiviati in `storico/` di ciascuna release non sono mai modificabili in release successive.

### NT-5 — Pipeline DOCX in due stadi (v.1.2, R3.7.6)

R3.7.6 **Pipeline DOCX in due stadi indipendenti** quando il committente fornisce un template DOCX organizzativo. Stadio 1: conversione Markdown → DOCX con **pandoc 3.5 puro** (senza l'opzione `--reference-doc`), che produce un DOCX con stili nativi e tabelle integre. Stadio 2: iniezione del **logo organizzativo nell'header** e dei **testi del footer** mediante l'API `Section.header` e `Section.footer` di **python-docx 1.2.0**, che inserisce gli elementi a livello di sezione senza alterare la struttura del corpo del documento. Stadio 3 (eventuale): post-processing per applicare **larghezze esplicite alle colonne delle tabelle** mediante manipolazione mirata dell'elemento `w:tcW` di ciascuna cella e dell'elemento `w:tblLayout` con valore `fixed`, evitando di toccare l'elemento `w:tblGrid` la cui ricostruzione tende a corrompere la mappatura cella-contenuto. Questa pipeline è stata consolidata a fronte di un problema tecnico riscontrato con `pandoc --reference-doc` su template DOCX privi di stili di tabella ben definiti, che produceva celle vuote nel rendering.

### NT-6 — Scalare YAML ripiegato (v.1.2, R4.6)

R4.6 **YAML frontmatter folded scalar per stringhe con colon**. Quando l'header YAML contiene campi a contenuto testuale lungo con uno o più due punti (`:`), adotta la notazione folded scalar `>-` (segno di maggiore seguito da segno meno), che dichiara il valore come stringa multi-riga con preservazione dei due punti interni. Pandoc 3.5 e successive sono stringenti nella validazione YAML e l'omissione del folded scalar produce errori di parsing del tipo «mapping values are not allowed in this context». Esempio canonico:
```yaml
modifiche_da_v0_1: >-
  recepimento delle prime osservazioni del committente del 29 maggio 2026: chiusura del quesito Q-01; chiusura del quesito Q-02 con nuova base di calcolo.
```

### NT-7 — Cache del mount Linux/Windows (v.1.2, R4.7)

R4.7 **Workaround della cache stale del mount Linux/Windows**. In ambiente ibrido Cowork con scrittura dei file su filesystem Windows e accesso da sandbox Linux, può verificarsi cache stale del mount che restituisce a Linux i byte della versione precedente di un file appena modificato lato Windows. Il workaround consolidato è il **doppio rename** del file (`mv file _tmp.md && mv _tmp.md file`), che provoca la riemissione dei metadati del file e il refresh del contenuto in cache. Senza il workaround, le successive operazioni di pandoc, grep, sed o altri strumenti Linux possono operare su contenuto stale anziché aggiornato.

### NT-8 — Formulazione della v.1.2 sul divieto di troncamento (v.1.2, R9.1)

R9.1 Mai troncare ("…e così via", "[continua]", "il resto è invariato"). Ogni sezione si chiude. Documenti riscritti integralmente in nuova versione. Documenti di lunghezza eccezionale suddivisi in parti chiaramente indicate (a titolo di esempio «parte 1 di 3», «parte 2 di 3», «parte 3 di 3»), con chiusura compiuta di ciascuna parte.
