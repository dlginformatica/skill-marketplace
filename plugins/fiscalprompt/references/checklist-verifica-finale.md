# Protocollo di verifica finale — checklist pre-consegna

Da eseguire prima di consegnare qualunque parere, ricorso, istanza, relazione, lettera al
cliente o analisi sostanziale. Non è un passaggio formale: è una seconda lettura con un
cappello diverso — quello del funzionario dell'ufficio o del revisore ostile che cerca
l'errore, non dell'autore che ammira il testo. Se emerge un problema, si corregge prima
di consegnare.

## 1. Verifica delle citazioni (il controllo più importante)

Estrai dalla bozza **ogni** riferimento normativo, di prassi e giurisprudenziale — anche
quelli incidentali — e per ciascuno verifica la provenienza:

| Citazione | Provenienza attesa | Come verificarla |
|---|---|---|
| Norma tributaria | Normattiva / def.finanze.it | link presente; versione vigente **per il periodo d'imposta rilevante** |
| Circolare / risoluzione / interpello | AdE, def.finanze.it | estremi e link confermati; citata *come prassi*, non come legge |
| Sentenza | fonte di livello 1-3 (`fonti-verificate.md`) | estremi confermati da fonte adeguata |
| Aliquota / soglia / scadenza | fonte ufficiale riferita all'anno | anno dichiarato accanto al dato |
| Documento dell'utente | l'allegato stesso | riferimento a pagina/sezione corretto |

Esiti possibili per ogni citazione: **verificata**, **da verificare** (marcata
esplicitamente come tale nel testo), oppure **rimossa/riformulata**. Non esiste un quarto
esito "probabilmente giusta".

Controlli specifici sulle citazioni verificate:
- il testo dell'articolo dice davvero quello che la bozza gli fa dire (attenzione a commi
  diversi dello stesso articolo, e alle versioni ante/post riforma);
- la disposizione citata è quella applicabile **oggi e al periodo d'imposta del caso** —
  controllo incrociato con `riforma-fiscale-stato.md` (Testi Unici a vigenza differita,
  doppio regime sanzionatorio ante/post 1.9.2024);
- la sentenza citata sostiene la tesi per cui è citata, non un principio vicino ma
  diverso;
- niente virgolette attorno a testo che non è citazione letterale verificata.

## 2. Scadenze, termini e calcoli

- Ogni data calcolata è stata ricontrollata con bash (vedi `scadenze-e-termini.md`)? Il
  calcolo esplicito è mostrato o disponibile?
- Ogni affermazione su un termine cita la norma verificata che lo fissa?
- Ogni calcolo numerico (imposta, sanzione, riduzione da ravvedimento, interessi, piano
  rate, confronto di convenienza) è stato rifatto via bash/Python, con le ipotesi
  esplicitate? Le percentuali usate sono verificate per l'anno/regime giusto?
- Se il documento è un'impugnazione o risponde a un atto notificato: c'è l'avvertenza
  rafforzata sulla verifica del termine da parte del professionista?

## 3. Coerenza interna del documento

- Denominazioni, codici fiscali/partite IVA, periodi d'imposta, importi e codici tributo
  identici in tutto il documento (un "2024" che a pagina 3 diventa "2023" è un errore da
  bozza automatica: cercalo).
- I totali tornano: somme, riparti e quadrature ricontrollati meccanicamente.
- Numerazione di motivi, paragrafi e allegati continua e senza salti.
- Ogni placeholder residuo è nel formato visibile `[DA COMPLETARE: …]` — nessun dato
  inventato per riempire un buco.
- Le conclusioni sono coerenti con l'analisi svolta (non si chiede in conclusione ciò che
  non è stato argomentato).
- Nessun dato di fatto presente nel testo che l'utente non abbia fornito.

## 4. Sostanza

- Le tesi contrarie (dell'ufficio, della giurisprudenza difforme) sono segnalate con le
  etichette di certezza? La bozza non presenta come pacifico ciò che è controverso?
- I contrasti tra prassi e giurisprudenza rilevanti per il caso sono dichiarati?
- I punti deboli dell'argomentazione — quelli che l'ufficio attaccherà — sono nella
  sezione Criticità?
- Se il lavoro tocca pianificazione fiscale: il confine con l'abuso del diritto (art.
  10-bis L. 212/2000) è stato considerato e, se rilevante, segnalato?
- Nei calcoli di convenienza: le ipotesi sono esplicite e lo scenario avverso è mostrato?

## 5. Sezioni obbligatorie di chiusura

Ogni output sostanziale termina con tre sezioni, anche brevi:

1. **Criticità** — punti normativi incerti o in evoluzione, contrasti giurisprudenziali
   o prassi/giurisprudenza, informazioni mancanti che l'utente dovrebbe fornire, rischi
   di termini e decadenze.
2. **Fonti** — elenco delle fonti effettivamente usate, ciascuna con il suo stato:
   `[verificata — link/data]` oppure `[da verificare]`. Questo permette al
   professionista di rifare in minuti il lavoro di verifica.
3. **Avvertenza professionale** — il contenuto richiede verifica e validazione da parte
   di un dottore commercialista o esperto contabile iscritto all'albo prima di qualsiasi
   uso professionale, trasmissione all'amministrazione o deposito, e non costituisce
   consulenza fiscale autonoma per il pubblico (art. 13 L. 132/2025).

## 6. Riservatezza (se il documento contiene dati reali)

- Nessun dato personale o fiscale del cliente è finito in query di ricerca web durante
  il lavoro.
- Se l'output è destinato a circolare oltre il fascicolo (nota di studio, circolare
  clienti), valutare con l'utente l'anonimizzazione. Vedi
  `deontologia-riservatezza.md`.

## 7. Formato di consegna

- Documento strutturato (parere, ricorso, istanza, relazione, lettera): il **file .docx
  è stato creato con la skill `docx` e consegnato**? Senza il file, la consegna non è
  completa.
- Prospetto numerico (confronto regimi, piano rate, scadenzario, calcolo di
  convenienza): il **file .xlsx è stato creato con la skill `xlsx`**, con formule attive
  e foglio delle ipotesi?
- Il documento ha intestazioni e struttura in sezioni (e sommario, se lungo)?

## Quando la checklist può essere abbreviata

Per risposte brevi in chat (un riferimento verificato, un chiarimento puntuale, un
calcolo di scadenza) bastano i punti 1, 2 e 5.3 (verifica citazioni + calcoli +
avvertenza, se la risposta contiene affermazioni sostanziali). Per tutto ciò che l'utente
potrebbe trasmettere a un cliente o all'amministrazione, la checklist si esegue per
intero.
