# Skill `rea` per Cowork

| Campo | Valore |
|---|---|
| Titolo | Skill `rea` per ambiente Cowork — README |
| Versione | 1.2.0 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso; skill originale `reverse-engineer-anything` di morluto e dei contributori di REA |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Scopo

La skill mette a disposizione di Claude, nell'ambiente Cowork, le istruzioni operative del progetto REA, Reverse Engineer Anything (https://github.com/morluto/rea), per condurre indagini di reverse engineering su artefatti distribuiti: binari nativi, assembly .NET, applicazioni Electron e JavaScript, archivi e pacchetti, firmware, pagine web. Le indagini producono conclusioni legate a evidenze citate, con limiti e incognite dichiarati.

La skill non contiene il programma, ma provvede da sé a procurarlo: a ogni uso lo script `scripts/rea-bootstrap.sh` verifica Node.js e il pacchetto npm `rea-agents`, li installa se mancano e li aggiorna se non sono all'ultima versione pubblicata, senza chiedere conferme. Su richiesta installa anche JDK e Ghidra per la decompilazione di binari nativi. Tutto finisce in una cartella privata, senza privilegi di amministratore.

## Identificazione del repository

La richiesta indicava il repository GitHub "REA" senza il nome del proprietario. La ricerca per nome su GitHub, eseguita il 2026-12-04, ha restituito `morluto/rea` come unico repository di rilievo denominato esattamente `rea` e attinente ad agenti e skill; il repository pubblica una skill per agenti (`reverse-engineer-anything`) e un plugin per Claude Code. Su questa base è stato assunto come origine. Il repository `smartworldarafath/REA_Skill`, emerso dalla stessa ricerca, si presenta come raccolta derivata di skill e prompt su REA e non è stato usato. Se il repository inteso era un altro, il pacchetto va rifatto.

## Contenuto del pacchetto

```
rea/
├── SKILL.md                              Punto di ingresso: attivazione, uso lecito, ciclo di lavoro, regole
├── REA.md                                Istruzioni operative originali (SKILL.md di origine, in inglese)
├── README.md                             Questo documento
├── MANIFEST.md                           Elenco dei file con dimensione in byte e hash SHA-256
├── NOTICE.md                             Provenienza dei file e dichiarazione di licenza
├── LICENSE                               Licenza MIT (copia dell'originale)
├── CHANGELOG.md                          Variazioni rispetto alla versione precedente
├── DISCLAIMER.md                         Condizioni di uso responsabile del progetto REA (originale)
├── scripts/
│   ├── rea-bootstrap.sh                  Preparazione automatica dell'ambiente Linux o macOS (nuovo)
│   └── rea-bootstrap.ps1                 Preparazione del computer Windows dell'utente (nuovo)
└── references/
    ├── ambiente-cowork.md                Adattamenti all'ambiente Cowork (nuovo, in italiano)
    ├── android-applications.md           Pacchetti Android (originale)
    ├── connection-and-recovery.md        Connessione, diagnosi e recupero (originale)
    ├── desktop-build.md                  Ambienti di applicazioni desktop da una richiesta (originale)
    ├── environments.md                   Ambienti per agenti da un'applicazione web (originale)
    ├── evidence-workflows.md             Evidenze, confronti e verifica (originale)
    ├── javascript-applications.md        Applicazioni JavaScript ed Electron (originale)
    ├── native-and-artifacts.md           Artefatti nativi, gestiti e impacchettati (originale)
    ├── runtime-observation.md            Osservazione a tempo di esecuzione (originale)
    └── docs/
        └── supported-targets.md          Artefatti supportati e requisiti (originale)
```

Il pacchetto contiene 20 file: 19 elencati con hash in `MANIFEST.md`, più `MANIFEST.md` stesso, che non può riportare il proprio hash.

## Installazione

1. Caricare il file `rea.zip` nella sezione delle skill di Claude (Impostazioni, voce relativa alle skill o alle funzionalità, comando di caricamento di una skill). La posizione esatta della voce dipende dalla versione dell'applicazione in uso.
2. Verificare che la skill `rea` compaia nell'elenco e sia attiva.
3. Lo zip contiene un'unica cartella di primo livello, `rea/`, con `SKILL.md` al suo interno.

Non occorre altro per usare REA dalla riga di comando: la skill installa da sé ciò che manca. Per disporre anche degli strumenti MCP di REA occorre registrare il server sul proprio computer, operazione descritta in `references/ambiente-cowork.md`, sezione 6. In sintesi: estrarre `scripts/rea-bootstrap.ps1` dallo zip, chiudere completamente Claude Desktop, aprire un terminale PowerShell ordinario ed eseguire `powershell -ExecutionPolicy Bypass -File rea-bootstrap.ps1 -RegisterClaudeDesktop`; lo script installa o aggiorna Node.js e `rea-agents`, poi avvia la registrazione, il cui piano va approvato; infine riavviare l'applicazione.

## Uso

La skill si attiva con richieste in linguaggio naturale. Esempi:

- "Analizza questo file `app.asar` e spiegami come è implementata la ricerca."
- "Che cosa contiene questo installer? Elenca i componenti e le librerie."
- "Confronta le due versioni di questa applicazione Electron e dimmi che cosa è cambiato nel modulo di aggiornamento."
- "Ispeziona questo APK: quali permessi dichiara e quali classi gestiscono la rete?"
- "Questo eseguibile è sospetto: fai un'analisi statica senza eseguirlo."

Conviene indicare nella richiesta il file o la cartella da esaminare, la domanda a cui rispondere e il titolo in base al quale si è legittimati all'analisi (software proprio, incarico, ricerca di sicurezza, interoperabilità). In mancanza, la skill prescrive di chiederlo.

## Requisiti

- Per la via MCP: server `rea` registrato nel client e visibile nella sessione.
- Per la via a riga di comando: nessun prerequisito da installare a mano. Lo script procura Node.js (22.x >=22.23.4, 24.x >=24.22.1 oppure 26.12.1 o successivo, requisito dichiarato dal pacchetto alla versione 7.0.0) e `rea-agents`. Occorrono soltanto l'accesso di rete a `registry.npmjs.org` e, se Node.js manca, a `nodejs.org`, oltre agli strumenti di base `curl` o `wget`, `tar` e `sha256sum`.
- Per la decompilazione di binari nativi: un motore tra Hopper, Ghidra, IDA e Kuna. Lo script installa Ghidra e JDK con l'opzione `--with-ghidra`, che richiede l'accesso a `api.adoptium.net`, `api.github.com` e `github.com` e il comando `unzip`. L'analisi statica di applicazioni JavaScript ed Electron e l'inventario degli archivi non richiedono alcun motore.
- L'artefatto da esaminare in una cartella visibile alla sessione.

## Limiti e assunzioni

1. L'identificazione del repository è un'assunzione motivata e non una conferma del committente, come esposto nella sezione "Identificazione del repository".
2. I file di origine sono riprodotti in lingua inglese e senza modifiche, per conservare la fedeltà all'originale e la verificabilità tramite hash. Solo `SKILL.md`, `references/ambiente-cowork.md`, `README.md`, `NOTICE.md` e `MANIFEST.md` sono in italiano.
3. La skill fotografa il repository al commit `d0e94a19e1f76f083493db4ec04427ae0aa92436` del 2026-12-04. Il progetto è in sviluppo attivo e le istruzioni possono divergere dalle versioni successive del pacchetto `rea-agents`; la skill prescrive di attenersi agli strumenti e agli schemi effettivamente esposti.
4. La skill non è stata sottoposta a prove di esecuzione in una sessione Cowork reale né a una valutazione comparativa con e senza skill. Sono state verificate la struttura del pacchetto, la validità dell'intestazione YAML, l'esistenza di ogni percorso citato e l'identità dei file riprodotti con gli originali. Lo script `scripts/rea-bootstrap.sh` è stato eseguito in un ambiente Linux x64 con questi esiti: installazione di `rea-agents` 7.0.0 da zero; seconda esecuzione senza alcuno scaricamento; aggiornamento automatico da una versione 6.10.1 installata apposta alla 7.0.0; installazione di Node.js v24.23.0 nella cartella privata con SHA-256 verificato, forzata con `--force-local-node`; esecuzione riuscita di `rea --version` e di `rea inspect-artifact` su un archivio zip. Non sono stati eseguiti: la parte relativa a JDK e Ghidra, perché le due fonti non erano raggiungibili dall'ambiente di collaudo (ne è stata verificata soltanto la gestione dell'errore, oltre all'interpretazione delle risposte su dati simulati); lo script su macOS; lo script `scripts/rea-bootstrap.ps1`, per il quale non è stato possibile nemmeno un controllo sintattico automatico.
5. Non è stato accertato che un server MCP registrato in Claude Desktop venga esposto alle sessioni Cowork. La skill prescrive di verificarlo nella sessione e, in caso negativo, di usare la riga di comando preparata dallo script. La registrazione in Claude Desktop non è interamente automatizzabile: l'applicazione va chiusa e il piano di `rea setup` va approvato dall'utente, per le ragioni esposte in `references/ambiente-cowork.md`, sezione 6.
6. Le indicazioni sulla posizione del file di configurazione di Claude Desktop su Windows sono riferite dagli autori di REA a una specifica versione dell'applicazione e possono non valere per versioni successive.
7. Le caratteristiche dell'ambiente di esecuzione di Cowork (sistema operativo, versione di Node.js, rete) non sono date per note: lo script le accerta a ogni uso. Se l'ambiente non consente l'accesso alle fonti di scaricamento, l'installazione automatica non può riuscire e lo script lo dichiara senza simulare l'esito. Se l'ambiente non conserva la cartella privata tra le sessioni, l'installazione viene ripetuta a ogni sessione.
8. Le condizioni di uso lecito in `SKILL.md` riassumono `DISCLAIMER.md` e non costituiscono consulenza legale. La liceità del reverse engineering dipende dall'ordinamento applicabile e dalla licenza del software esaminato; la verifica resta a carico dell'utente.
9. Sono escluse dal pacchetto le parti del repository non necessarie alle istruzioni: il codice sorgente di REA, i bridge verso i motori di analisi, le altre skill di sviluppo nella cartella `.agents/skills/`, i manifest dei plugin per Claude Code, Codex e Cursor, e la documentazione estesa in `docs/`, con la sola eccezione di `docs/reference/supported-targets.md`. Le guide `installation.md`, `cli.md` e `client-configuration.md` superano complessivamente i 350 kB e sono richiamate per indirizzo.
10. Il pacchetto `rea-agents`, Node.js, il JDK e Ghidra sono codice di terzi che la skill scarica ed esegue senza conferma preventiva, per istruzione del committente. Le tutele adottate sono: sole fonti ufficiali, verifica dello SHA-256 pubblicato per Node.js, JDK e Ghidra, verifica di integrità di npm per `rea-agents`, script di installazione delle dipendenze npm disattivati, nessun privilegio di amministratore, installazione confinata in una cartella privata. La skill non esamina il contenuto del codice scaricato.
11. Con gli script di installazione delle dipendenze disattivati, il modulo facoltativo Frida di REA può non caricarsi; ne risentono soltanto le operazioni di strumentazione a tempo di esecuzione. L'opzione `--allow-scripts` li abilita.

## Deroghe alle regole operative Cowork del committente

| Regola | Deroga | Motivo |
|---|---|---|
| R3.5, denominazione `NN_titolo-snake-case` | I file conservano i nomi richiesti dal formato delle skill (`SKILL.md`) e dall'opera di origine | Il formato delle skill impone `SKILL.md`; rinominare i file di origine romperebbe i riferimenti incrociati interni |
| R4.3, fine riga CRLF | Tutti i file usano LF | I file riprodotti devono restare identici byte per byte agli originali; l'intestazione YAML è destinata a un ambiente di esecuzione Linux |
| R3.4, hash nell'intestazione | L'intestazione rinvia a `MANIFEST.md` | Un file non può contenere il proprio hash; i file riprodotti non ricevono alcuna intestazione aggiunta, per non alterarli |
| R1 e R2, BRIEF e PLAN con conferma preventiva | Non prodotti | Il lavoro è stato eseguito su richiesta diretta, secondo l'impostazione già adottata per la skill `cli-anything` v.1.0 dello stesso progetto |
| R3.3, meta-file DIFF e REVIEW | Non prodotti come file separati | La sintesi delle variazioni è in `CHANGELOG.md`; i punti deboli sono nella sezione "Limiti e assunzioni" |
| R2.2 e R9.6, conferma prima di installare | La skill installa e aggiorna il codice occorrente senza conferma | Istruzione esplicita del committente del 2026-12-04: la skill deve automatizzare tutto ciò che occorre quando l'ambiente ne è privo o non è aggiornato |

## Verifica di integrità

Dalla cartella `rea/`, in PowerShell:

```powershell
Get-ChildItem -Recurse -File | Where-Object Name -ne 'MANIFEST.md' | Get-FileHash -Algorithm SHA256
```

oppure, in una shell Linux:

```bash
find . -type f ! -name MANIFEST.md | sort | xargs sha256sum
```

I valori ottenuti devono coincidere con quelli riportati in `MANIFEST.md`.
