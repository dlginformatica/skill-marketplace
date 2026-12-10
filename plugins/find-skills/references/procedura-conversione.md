# Procedura di conversione

| Campo | Valore |
|---|---|
| Titolo | Procedura di conversione di una skill per Cowork |
| Versione | 1.1.0 |
| Data | 2026-12-07 (prima edizione 2026-12-06) |
| Autori | Adattamento Cowork redatto con Claude per DLG |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

La procedura applica il principio seguito nelle conversioni precedenti dello stesso committente: i file di origine restano identici byte per byte, in lingua originale; tutto ciò che serve a Cowork si aggiunge in file nuovi, in italiano; ogni file è tracciato con il proprio SHA-256.

## 1. Cartella di lavoro

Lo strumento lavora in una cartella indicata con `--lavoro`, da creare fuori dalla cartella della skill.

| Percorso | Contenuto | Creato da |
|---|---|---|
| `repo/` | Copia del repository o dell'archivio acquisito | `preleva` |
| `origine/NOME/` | Cartella della skill scelta, in quarantena | `preleva` |
| `licenza/` | File di licenza della radice del repository | `preleva` |
| `provenienza.json` | Indirizzo, commit, data di acquisizione, licenza dichiarata | `preleva` |
| `rapporto-pre.md`, `rapporto-pre.json` | Controlli prima della conversione, con inventario e SHA-256 dell'origine | `verifica-pre` |
| `pacchetto/NOME/` | Il pacchetto in costruzione | `prepara` |
| `mappa-file.json` | Corrispondenza fra file di origine e file del pacchetto | `prepara` |
| `consegna/` | Zip, `.sha256`, `README.md`, `MANIFEST.md`, rapporti | `confeziona`, `verifica-post` |
| `rapporto-post.md`, `rapporto-post.json` | Controlli dopo la conversione | `verifica-post` |

## 2. Che cosa fa `prepara`

1. Rifiuta di procedere con verdetto preliminare `NON_CONVERTIBILE`; con `DA_VALUTARE` esige `--motivazione`, di almeno 80 caratteri, con la risposta a ciascun rilievo CRITICO secondo `references/criteri-convertibilita.md`.
2. Copia ogni file di origine senza modificarlo. Il `SKILL.md` di origine diventa `ORIGINALE.md` nella stessa posizione, così i suoi collegamenti relativi restano validi; gli eventuali `SKILL.md` annidati diventano `ORIGINALE.md` nella rispettiva cartella. I file di origine che hanno lo stesso nome di un file nuovo (`README.md`, `NOTICE.md`, `MANIFEST.md`, `CHANGELOG.md`) sono spostati in `references/originale/`.
3. Aggiunge i file di licenza della radice del repository, se la cartella della skill non ne ha.
4. Aggiunge i file del repository indicati con `--includi ORIGINE[:DESTINAZIONE]`, per esempio documenti a cui la skill rinvia e che stanno fuori dalla sua cartella.
5. Esclude i collegamenti simbolici e li elenca in `NOTICE.md`.
6. Genera l'ossatura di `SKILL.md`, `references/ambiente-cowork.md`, `NOTICE.md` e `README.md`, con i segnaposto `[DA COMPLETARE: ...]`.

L'opzione `--sovrascrivi` ricrea il pacchetto e cancella i testi già completati: usala soltanto per ricominciare.

## 3. Come completare i testi

Completa ogni segnaposto sostituendolo per intero, parentesi quadre comprese. Regole comuni: italiano, registro sobrio, nessuna emoji, nessun tono promozionale, nessuna frase di rinvio generico; ogni affermazione sul contenuto della skill deve derivare dalla lettura dei file di origine; ciò che non è stato accertato si dichiara non accertato.

### `SKILL.md`

- **Descrizione.** Una o due frasi su che cosa fa la skill, seguite dalle circostanze in cui usarla, con le espressioni che un utente userebbe davvero, in italiano. Entro 1024 caratteri, senza parentesi angolari, senza andare a capo. Una descrizione troppo timida fa sì che la skill non venga attivata: nomina i casi d'uso concreti e, se utile, il caso in cui non va usata. Non tradurre meccanicamente la descrizione di origine: riscrivila per l'uso in Cowork.
- **Che cosa fa questa skill.** Due o tre capoversi: la funzione della skill di origine; che cosa aggiunge l'adattamento; la regola di prevalenza fra `ORIGINALE.md` e i file nuovi.
- **Prima di tutto.** I passi che l'agente compie a ogni uso. Se la skill ha uno script di preparazione, il passo che lo esegue va qui.
- **Mappa delle risorse.** Una riga per ogni file di origine, con il contenuto in poche parole e l'occasione in cui leggerlo o usarlo. Se i file sono molti e omogenei, descrivi la cartella in una riga sola e togli le righe dei singoli file.
- **Regole d'uso in Cowork.** Le regole operative che derivano dagli adattamenti: che cosa non eseguire, quali conferme chiedere, dove scrivere, che cosa fare se uno strumento manca. I comandi distruttivi rilevati (codice C04) vanno subordinati a conferma esplicita.
- **Limiti.** I limiti dell'adattamento, compresi i rilievi di gravità AVVISO.

L'intestazione del nuovo `SKILL.md` contiene soltanto `name` e `description`. Il corpo deve citare `ORIGINALE.md`, altrimenti le istruzioni di origine non verrebbero lette.

### `references/ambiente-cowork.md`

Una sezione per ogni rilievo CRITICO o ADATTAMENTO, con il codice fra parentesi quadre nel titolo; non togliere i codici, perché `verifica-post` li cerca. In ogni sezione scrivi che cosa presuppone l'origine e come si procede in Cowork, in modo che l'agente che userà la skill sappia che cosa fare senza dover interpretare. L'indicazione dello strumento riportata nel segnaposto è un punto di partenza, non il testo da consegnare. Aggiungi sezioni per gli adattamenti emersi dalla lettura e non rilevati dallo strumento.

### `NOTICE.md`

Riporta il titolare dei diritti copiando la riga di copyright del file di licenza; se manca, scrivi "non indicato". Aggiungi una riga per ogni file nuovo oltre a quelli già elencati. Se la licenza è dichiarata senza testo (codice D06), riporta la dichiarazione testuale e il file da cui proviene. Se hai dovuto escludere file di origine, elencali con il motivo.

### `README.md`

Scopo, esempi d'uso, requisiti, limiti. I limiti sono almeno tre e sostanziali: che cosa non è stato provato, la data del commit di origine, ogni rilievo AVVISO o CRITICO non eliminato, le dipendenze da rete, connettori o credenziali.

## 4. Controlli dopo la conversione

`verifica-post` lavora sullo zip, non sulla cartella, perché è lo zip che l'utente carica.

| Codici | Oggetto |
|---|---|
| P01–P05 | Lo zip si apre, i dati compressi sono integri, c'è un'unica cartella di primo livello con il nome della skill, nessun percorso pericoloso, nessun collegamento simbolico |
| P06–P11 | Un solo `SKILL.md` nella radice; intestazione valida; nome uguale alla cartella e conforme; descrizione conforme; soli campi ammessi; rinvio a `ORIGINALE.md` |
| P12–P15 | Tutti i file di origine presenti; identici byte per byte; origine in quarantena immutata rispetto ai controlli iniziali; nessun file omesso senza registrazione |
| P16–P18 | `MANIFEST.md` completo e corretto; file obbligatori presenti; testo della licenza incluso se l'origine lo ha |
| P19–P21 | Nessun segnaposto residuo; file nuovi in UTF-8 senza BOM con fine riga LF; ogni rilievo CRITICO o ADATTAMENTO trattato |
| P22–P25 | Zip estratto uguale alla cartella del pacchetto; collegamenti e percorsi citati nei file nuovi esistenti; nessun collegamento dei file di origine rotto dalla conversione |
| P26–P27 | I file nuovi non contengono esecuzioni dirette da rete, formule di manipolazione, accessi a credenziali, caratteri invisibili o binari; gli script nuovi superano il controllo di sintassi |
| P28–P30 | Il file `.sha256` corrisponde allo zip; dimensione entro la soglia prudenziale di 20 MB; intestazione riletta con un lettore YAML completo, se disponibile |

Con esito `NON_CONFORME` il comando elenca i controlli non superati con il dettaglio. Correggi i file nel pacchetto, riesegui `confeziona` e poi `verifica-post`. Non modificare i file di origine per far passare un controllo: P13 fallirebbe. La soglia di 20 MB è una prudenza dello strumento, non un limite dichiarato dalla piattaforma.

Dopo l'esito `CONFORME` esegui una rilettura tua, che lo strumento non può fare: il nuovo `SKILL.md`, letto da solo, basta a un agente per capire quando attivarsi e che cosa leggere? Le sezioni di `references/ambiente-cowork.md` dicono che cosa fare, o si limitano a ripetere il rilievo? Formula almeno un'obiezione di merito contro il pacchetto e risolvila oppure registrala nei limiti del `README.md`.

## 5. Skill che hanno bisogno di programmi

Per istruzione permanente del committente, una skill convertita non deve fermarsi a chiedere all'utente di installare ciò che le serve. Se il rapporto contiene i codici B06, B07 o B08 e i programmi sono necessari alla funzione della skill:

1. scrivi `scripts/NOME-bootstrap.sh`, che rileva la versione installata, installa o aggiorna nella cartella privata `${XDG_DATA_HOME:-$HOME/.local/share}/NOME-cowork`, senza `sudo`, da sole fonti ufficiali, verificando l'impronta SHA-256 pubblicata quando esiste, e stampa un riepilogo `CHIAVE=valore`; lo script deve poter essere rieseguito senza effetti indesiderati;
2. prendi a modello `scripts/find-skills-bootstrap.sh` di questa skill, che fa lo stesso per Node.js e un pacchetto npm;
3. nel nuovo `SKILL.md`, sezione "Prima di tutto", prescrivi di eseguirlo a ogni uso senza chiedere conferma;
4. prova lo script nell'ambiente in cui stai lavorando e riporta nel `README.md` che cosa è stato provato e che cosa no;
5. elenca lo script in `NOTICE.md` fra i file nuovi.

Restano soggetti a conferma dell'utente, e fuori dallo script: la modifica della configurazione di altre applicazioni, l'uso di credenziali, le spese, l'esecuzione di codice su materiali dell'utente. Se un programma richiede privilegi di amministratore o un servizio di sistema, lo script non può procurarlo: dichiaralo nei limiti, e se il programma è indispensabile la skill non è convertibile (codice B09).

## 6. Quando un file di origine va cambiato

La regola è non cambiare i file di origine. L'eccezione è ammessa soltanto se un file di origine, lasciato com'è, impedisce il caricamento o l'uso su Windows (per esempio un nome di file non ammesso, codice A10). In tal caso: rinomina la copia nel pacchetto; aggiorna a mano in `mappa-file.json` il campo `pacchetto` della voce corrispondente; dichiara in `NOTICE.md` il nome originario, il nuovo nome e il motivo. Il contenuto resta comunque identico, e P13 continua a verificarlo.

## 7. Consegna

1. Copia il contenuto di `consegna/` nella cartella dell'utente, sottocartella `NOME/v.1.0/`.
2. Nel messaggio all'utente riporta: nome e versione; verdetto di convertibilità con i codici dei rilievi; adattamenti eseguiti; esito dei controlli dopo la conversione, con il numero dei controlli; SHA-256 dello zip; limiti; che cosa non è stato provato; il passo successivo, cioè il caricamento dello zip e una prova d'uso.
3. Non caricare lo zip al posto dell'utente e non attivare la skill.

## 8. Riconversione e aggiornamento

Per aggiornare una skill già convertita a una versione più recente dell'origine, ripeti la procedura in una cartella di lavoro nuova con `prepara --versione X.Y`, riportando i testi della versione precedente dove ancora validi. Aggiungi al pacchetto un `CHANGELOG.md` con le variazioni e con la percentuale di byte cambiati rispetto allo zip precedente, indicando il metodo di calcolo: sotto il 20 per cento la versione avanza nel secondo numero, dal 20 per cento nel primo. La versione precedente consegnata non si modifica: la nuova va in una sottocartella `v.X.Y/` distinta.
