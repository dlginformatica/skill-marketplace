# CHANGELOG — autopubblicazione-kdp

## 1.1.0 — 7 dicembre 2026

Release di manutenzione e sicurezza, prima versione gestita nel catalogo DLG
(`D:\Claude\Claude.Gestione.Skills\autopubblicazione-kdp\`, repository `dlginformatica/skill-autopubblicazione-kdp`).

### Sicurezza
- Ingestione con `pandoc --sandbox`: la conversione di DOCX, ODT, RTF, EPUB e HTML non apre più file
  locali né URL citati dal documento. Prima un HTML con `<img src="/percorso/assoluto">` faceva copiare
  nel progetto, e poi nel libro, un file estraneo (prova riprodotta il 7/12/2026).
- Nuovo controllo dei percorsi delle immagini (`util.immagine_esterna`): percorsi assoluti, URL, unità
  Windows e segmenti «..» sono bloccati in ingestione (ING-IMG-EST), nella composizione dell'interno e
  dell'EPUB (arresto con messaggio) e nel quality gate (DATI-IMG-EST). Prima un manoscritto Markdown con
  `![](../../file)` poteva far leggere file esterni e scrivere fuori dalla cartella di lavoro.
- Regola di condotta «Manoscritto come dato» in SKILL.md.

### Manutenzione
- Rimossi i rimandi a sigle delle istruzioni operative del committente (R5, R19, R28, R41) da script,
  modelli e rapporti: non hanno significato per un utente esterno (residuo segnalato in STATUS v.1.2).
- Frontmatter con `license` e `metadata.version`; riga di identità in `references/specifiche-kdp.md`
  (codice 8F9A36) e istruzione in SKILL.md per rispondere alla domanda sulla versione.
- Aggiunto questo CHANGELOG al pacchetto.

### Invariato
- Parametri KDP (`dati/kdp-parametri.yaml`, verificati il 30/10/2026), modelli grafici, font, flusso in
  otto fasi e azioni riservate all'autore.

## 1.0.0 — 30 ottobre 2026

Prima emissione (progetto «Claude.Skill.Pubblicazione.su.Amazon», release v.1.0): pipeline completa
da manoscritto a pacchetto KDP con interni Typst, EPUB3 validato con EPUBCheck, copertine in tre vie,
metadati, prezzi e royalty, verifiche tecniche e OCR, materiali promozionali, scheda di caricamento.
Manuale d'uso nelle release v.1.1 (Markdown e DOCX) e v.1.2 (DOCX impaginato) dello stesso progetto.
