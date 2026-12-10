# Adattamenti all'ambiente Cowork

| Campo | Valore |
|---|---|
| Titolo | Adattamenti della skill REA all'ambiente Cowork |
| Versione | 1.2.0 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

Questo documento integra `REA.md` per le sole questioni di ambiente. Non modifica alcuna regola tecnica sull'indagine.

## Indice

1. Perché servono adattamenti
2. Preparazione automatica dell'ambiente
3. Scelta della via di accesso
4. Uso degli strumenti MCP
5. Uso della riga di comando
6. Strumenti MCP sul computer dell'utente
7. Dove si trovano gli artefatti e dove consegnare i risultati
8. Motori di analisi nativa
9. Osservazione a tempo di esecuzione
10. Che cosa fare quando la preparazione non riesce
11. Differenze rispetto all'installazione di origine

## 1. Perché servono adattamenti

Le istruzioni di origine presuppongono un agente di programmazione che lavora direttamente sul computer dell'utente, dove `npx rea-agents setup` ha registrato il server MCP di REA e ha installato la skill. In Cowork la skill viene caricata come archivio zip; i comandi vengono eseguiti in un ambiente isolato che può differire dal computer dell'utente per sistema operativo, programmi installati, accesso alla rete e cartelle visibili, e che può essere ricreato da una sessione all'altra. Le caratteristiche precise dell'ambiente variano da un'installazione all'altra e nel tempo: per questo la skill non le dà per note, le accerta a ogni uso e provvede da sé a ciò che manca.

Ne discendono tre conseguenze pratiche. Gli strumenti MCP di REA possono mancare del tutto. Le applicazioni installate sul computer dell'utente non sono visibili all'ambiente di esecuzione, salvo che si trovino in una cartella collegata alla sessione. I motori di analisi nativa installati sul computer dell'utente non sono raggiungibili dall'ambiente isolato.

## 2. Preparazione automatica dell'ambiente

Il committente ha stabilito che la skill deve provvedere da sé a tutto il codice occorrente quando l'ambiente ne è privo o non è aggiornato. Perciò, quando gli strumenti MCP di REA non sono presenti nella sessione, esegui lo script senza chiedere conferma:

```bash
bash <cartella-della-skill>/scripts/rea-bootstrap.sh
```

Lo script compie, nell'ordine, queste operazioni.

| Passo | Che cosa verifica | Che cosa fa se manca o non è aggiornato | Fonte e verifica |
|---|---|---|---|
| Node.js | Versione conforme al requisito di `rea-agents` 7.0.0: 22.x (>=22.23.4), 24.x (>=24.22.1) oppure 26.12.1 o successivo, con npm | Scarica la distribuzione ufficiale della serie 24 e la installa nella cartella privata | `https://nodejs.org/dist/latest-v24.x/`; SHA-256 confrontato con `SHASUMS256.txt` |
| `rea-agents` | Versione installata nella cartella privata, versione fissata `REA_PIN` (7.0.0) e ultima pubblicata | Installa o allinea il pacchetto alla versione fissata; con `--ultima` all'ultima pubblicata | Registro npm configurato; integrità verificata da npm |
| JDK e Ghidra, solo con `--with-ghidra` | `GHIDRA_INSTALL_DIR` valido oppure installazione nella cartella privata | Scarica Eclipse Temurin JDK 25 e l'ultima release di Ghidra, purché sia 12.x (>=12.2) | `api.adoptium.net` e release ufficiali di `NationalSecurityAgency/ghidra` su GitHub; SHA-256 pubblicati dalle due fonti |
| `env.sh` | — | Scrive il file con `PATH`, `GHIDRA_INSTALL_DIR` e `JAVA_HOME` | — |

Caratteristiche da conoscere:

- La cartella privata è `$REA_COWORK_HOME` oppure, in mancanza, `${XDG_DATA_HOME:-$HOME/.local/share}/rea-cowork`; si cambia con `--home`. Lo script non scrive altrove, non usa `sudo` e non modifica la configurazione di alcuna applicazione.
- L'esecuzione è ripetibile: se tutto è presente e aggiornato non scarica nulla. Eseguilo all'inizio di ogni indagine, perché l'ambiente isolato può non conservare la cartella privata tra una sessione e l'altra.
- L'installazione di `rea-agents` avviene con gli script di installazione delle dipendenze disattivati (`--ignore-scripts`), come fa l'aggiornamento ufficiale `rea update` secondo la documentazione di origine. La conseguenza dichiarata dalla stessa documentazione è che il modulo facoltativo Frida, usato per la strumentazione a tempo di esecuzione, può non caricarsi. L'opzione `--allow-scripts` li abilita; usala soltanto se l'utente chiede un'osservazione a tempo di esecuzione che lo richiede.
- `--check` esegue la sola verifica, senza installare; `--no-update` conserva la versione installata; `--force-local-node` ignora il Node.js di sistema.
- Se una fonte non è raggiungibile lo script non simula l'esito: usa ciò che è già installato, lo dichiara e riporta il motivo.

Lo script termina stampando un riepilogo `CHIAVE=valore`. Le righe che contano sono:

| Riga | Significato |
|---|---|
| `READY=yes` | La riga di comando di REA è utilizzabile |
| `READY=no` | Ambiente non pronto: applica la sezione 10 |
| `REA_VERSION`, `REA_LATEST`, `REA_TARGET`, `REA_PIN` | Versione installata, ultima pubblicata, bersaglio (fissata o, con `--ultima`, ultima) e versione fissata; se installata e bersaglio differiscono e `REA_STATUS=outdated`, l'allineamento non è riuscito |
| `REA_STATUS=ok-unverified` | REA è installato ma il registro npm non era raggiungibile, quindi non è stato possibile stabilire se sia aggiornato |
| `REA_ACTION` | `install`, `update`, `none` oppure `failed` |
| `NODE_SOURCE` | `system` se è stato usato il Node.js già presente, `private` se è quello installato dallo script |
| `GHIDRA_STATUS` | `not-requested`, `ok`, `ok-no-jdk` oppure `missing` |
| `ENV_FILE` | File da caricare prima di usare `rea` |
| `NOTE=` | Impedimenti e avvertenze, da riportare all'utente così come sono |

Dopo lo script carica l'ambiente e verifica:

```bash
. "<valore di ENV_FILE>"
rea --version
```

Riporta nel piano e nel rapporto finale che cosa è stato installato o aggiornato e in quale versione. L'automatismo dispensa dalla conferma preventiva, non dall'informazione.

## 3. Scelta della via di accesso

| Situazione | Via di accesso | Sezione |
|---|---|---|
| Strumenti MCP di REA presenti nella sessione | Strumenti MCP | 4 |
| Strumenti assenti; lo script termina con `READY=yes` | Riga di comando | 5 |
| Strumenti assenti; lo script termina con `READY=no` | Impedimento da trattare | 10 |

Per riconoscere gli strumenti MCP esamina l'elenco degli strumenti della sessione e cerca quelli di REA, per esempio `open_binary`, `inspect_artifact`, `analyze_javascript_application`, `binary_session`. Se sono presenti, chiama `binary_session` con `{}`: secondo la documentazione di origine funziona prima di aprire un artefatto e restituisce in `result.tool_availability` la disponibilità di ciascuna operazione nello stato corrente.

La documentazione di origine indica quando preferire l'una o l'altra via: gli strumenti MCP servono quando l'indagine richiede pagine di evidenza conservate, una sessione attiva con un motore di analisi o più chiamate collegate; la riga di comando basta per un'ispezione singola e restituisce direttamente il record di evidenza completo.

## 4. Uso degli strumenti MCP

Se gli strumenti sono presenti, procedi direttamente sull'artefatto come prescrive `REA.md`. Usa l'elenco e gli schemi di ingresso effettivamente esposti dal server collegato: questa skill fotografa il repository a un commit preciso e può descrivere funzioni assenti in una versione più vecchia del pacchetto o non descriverne di più recenti.

Il server MCP gira sul computer dell'utente e appartiene a un'installazione distinta da quella della cartella privata: lo script della sezione 2 non lo aggiorna. Se una funzione descritta in `REA.md` non compare tra gli strumenti, la causa probabile è un server non aggiornato; l'aggiornamento si esegue sul computer dell'utente come indicato nella sezione 6.

I percorsi passati agli strumenti MCP sono percorsi del computer su cui gira il server. Usa percorsi assoluti e, in caso di dubbio, chiedi all'utente il percorso del file così come appare sul suo computer.

Il client può richiedere un'approvazione per singola chiamata, indipendente da REA. Un rifiuto del client non è un guasto di REA: non riparare la registrazione per rimediare a un'approvazione negata.

## 5. Uso della riga di comando

Dopo la preparazione il comando `rea` è disponibile. Le forme indicate dalla documentazione di origine per un'ispezione singola sono:

```bash
rea inspect-artifact /percorso/assoluto/archivio.zip --json
rea analyze-javascript-application /percorso/assoluto/app --json
```

Regole per Cowork:

- Esegui il comando da una cartella di lavoro diversa da quella dell'artefatto, con percorsi assoluti verso l'artefatto. La documentazione di origine lo prescrive perché gli strumenti di npm possono leggere la configurazione della cartella corrente.
- L'analisi statica di applicazioni JavaScript ed Electron e l'ispezione degli archivi non richiedono un motore di analisi nativa. Le operazioni su binari nativi richiedono invece il motore scelto, come indicato nella sezione 8.
- L'uscita `--json` di un'applicazione di grandi dimensioni può essere molto estesa: reindirizzala su un file nella cartella di lavoro e leggine le parti necessarie, invece di stamparla per intero nella conversazione.
- Per l'elenco dei comandi e delle opzioni fai fede a `rea --help`, all'opzione `--help` di ciascun comando e alla guida `https://github.com/morluto/rea/blob/main/docs/getting-started/cli.md`, non inclusa nel pacchetto per le sue dimensioni. Non inventare nomi di comandi o di opzioni: se un comando non è documentato né elencato da `--help`, non esiste.

## 6. Strumenti MCP sul computer dell'utente

Per disporre degli strumenti MCP occorre che REA sia installato e registrato sul computer dell'utente. Lo script `scripts/rea-bootstrap.ps1` automatizza su Windows tutto ciò che può essere automatizzato: verifica Node.js e lo installa con `winget` se manca o non è adeguato, installa o aggiorna `rea-agents` come pacchetto globale npm, esegue la diagnosi di sola lettura `rea doctor --client claude_desktop --json` e, con l'opzione `-RegisterClaudeDesktop`, avvia `rea setup --client claude_desktop`.

```powershell
powershell -ExecutionPolicy Bypass -File rea-bootstrap.ps1 -RegisterClaudeDesktop
```

Due passaggi restano all'utente e non sono aggirabili, per ragioni tecniche documentate dagli autori di REA in `docs/getting-started/client-configuration.md`:

1. Claude Desktop deve essere chiuso completamente, e lo script va lanciato da un terminale ordinario non avviato da Claude Desktop. Un'applicazione in esecuzione può riscrivere la propria configurazione dalla memoria ed eliminare la registrazione; un processo avviato dall'applicazione vede una copia reindirizzata dei file, e in quella condizione `setup` si rifiuta di scrivere. Per questo la registrazione non può essere eseguita dall'interno di una sessione: la sessione stessa vive dentro l'applicazione che va chiusa. Lo script verifica che il processo non sia attivo e in caso contrario non tenta la registrazione.
2. Il piano di modifiche mostrato da `rea setup` va approvato dall'utente: è un controllo del programma di origine, che questa skill non disattiva.

Se nella sessione è disponibile uno strumento per eseguire comandi sul computer dell'utente, puoi lanciare lo script senza `-RegisterClaudeDesktop` per installare o aggiornare Node.js e `rea-agents`; consegna poi all'utente il comando di registrazione da eseguire a Claude Desktop chiuso. In mancanza di tale strumento, copia lo script in una cartella dell'utente e indica il comando.

Su Windows la documentazione di origine avverte che il file letto dall'applicazione dipende dal tipo di installazione: `%APPDATA%\Claude\claude_desktop_config.json` in assenza dell'archiviazione del pacchetto MSIX; la copia privata `%LOCALAPPDATA%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json` quando il pacchetto MSIX l'ha già salvata. In alcune installazioni la posizione non è determinabile e `setup` lo segnala invece di scrivere. Queste osservazioni sono riferite dagli autori a una specifica versione dell'applicazione e possono non valere per versioni successive.

Limiti da dichiarare all'utente: lo script PowerShell non è stato eseguito durante la preparazione di questo pacchetto; e non è stato accertato che un server MCP registrato in Claude Desktop venga esposto alle sessioni Cowork. Dopo la registrazione l'unica prova valida è la presenza effettiva degli strumenti nell'elenco della sessione.

## 7. Dove si trovano gli artefatti e dove consegnare i risultati

- L'artefatto deve trovarsi in una cartella visibile alla sessione. Se l'utente indica un programma installato sul proprio computer, per esempio sotto `C:\Program Files`, chiedigli di collegare quella cartella o di copiare i file in una cartella già collegata; non dedurre il contenuto di un'applicazione che non puoi leggere.
- Lavora su una copia quando l'operazione prevede estrazione di membri o scrittura accanto all'artefatto. L'originale non va modificato.
- Calcola e riporta lo SHA-256 dell'artefatto prima dell'analisi: identifica senza ambiguità che cosa è stato esaminato e consente di confrontare versioni.
- La destinazione dei risultati è una cartella dell'utente concordata nel piano. Le cartelle temporanee dell'ambiente di esecuzione non sopravvivono alla sessione. Le evidenze di REA restano in memoria sulla stessa connessione MCP e non sono persistenti: quando l'indagine deve poter essere ripresa, esporta il bundle delle evidenze come indicato in `REA.md` (strumento `export_evidence_bundle` nella sezione "Work summary-first"; `reset_investigation` con `save_path` nella sezione "Finish the task") e salvalo nella cartella concordata.
- Non scrivere nella cartella dell'utente e non sovrascrivere file esistenti senza conferma.

## 8. Motori di analisi nativa

La decompilazione di binari nativi richiede un motore tra Hopper, Ghidra, IDA e Kuna, come indicato in `references/docs/supported-targets.md`. Molte ispezioni non richiedono alcun motore: inventario di archivi e pacchetti, metadati di binari Go e Rust, tabelle PE, note ELF, certificati Authenticode, applicazioni JavaScript ed Electron.

Quando la domanda richiede la decompilazione e nessun motore è disponibile, esegui la preparazione con `--with-ghidra`. Ghidra è l'unico motore installato automaticamente perché è software libero distribuito pubblicamente; Hopper e IDA sono prodotti commerciali soggetti a licenza e non vengono installati. Lo scaricamento occupa alcune centinaia di megabyte: avvisa l'utente che l'operazione è in corso.

Vincoli tratti dalla documentazione di origine al commit indicato in `NOTICE.md`:

- REA ammette Ghidra 12.x a partire dalla 12.2 e il JDK completo a 64 bit dichiarato da quella installazione; Ghidra 12.2 dichiara JDK 25 o successivo. Lo script installa JDK 25 e rifiuta una release di Ghidra fuori dall'intervallo ammesso, segnalandolo.
- Gli archivi ufficiali di Ghidra contengono il decompilatore nativo soltanto per Windows e Linux x64. Su Linux ARM64 e su macOS l'installazione automatica può non bastare: verifica con `rea doctor --provider ghidra --json` e riferisci l'esito.
- REA individua Ghidra tramite `GHIDRA_INSTALL_DIR` e il JDK tramite `JAVA_HOME`; entrambi sono impostati dal file `env.sh`.

La parte dello script relativa a JDK e Ghidra non è stata eseguita durante la preparazione di questo pacchetto, perché le due fonti non erano raggiungibili dall'ambiente di collaudo; è stata verificata soltanto la gestione dell'errore. Dopo il primo uso reale, considera valido soltanto l'esito di `rea doctor --provider ghidra --json`.

Se il motore resta indisponibile, completa le ispezioni che non lo richiedono e dichiara non eseguita la sola decompilazione.

## 9. Osservazione a tempo di esecuzione

Le operazioni descritte in `references/runtime-observation.md` eseguono o osservano programmi, si collegano a processi o a browser, catturano traffico di rete. In Cowork valgono tre cautele aggiuntive, che l'automatismo della sezione 2 non attenua: esso riguarda l'installazione del codice occorrente, non l'esecuzione degli artefatti.

- Richiedono una conferma specifica dell'utente, che nomini l'operazione e il bersaglio. L'autorizzazione a ispezionare un file non le comprende.
- Un programma eseguito nell'ambiente isolato non è il programma in esecuzione sul computer dell'utente, e l'ambiente isolato non è per ciò solo un ambiente sicuro per un file non fidato. Per un artefatto sospetto, per esempio un campione di malware, limita l'indagine all'analisi statica, salvo che l'utente disponga di un ambiente dedicato e lo dichiari.
- Il traffico catturato e i dati letti da un processo possono contenere credenziali e dati personali: conservali soltanto nella cartella concordata e non riportarli per esteso nel rapporto.

## 10. Che cosa fare quando la preparazione non riesce

Se gli strumenti MCP mancano e lo script termina con `READY=no`, le cause possibili sono poche e le righe `NOTE=` le nominano: rete che non raggiunge `nodejs.org` o il registro npm, piattaforma non gestita, strumenti di base assenti (`curl` o `wget`, `tar`, `sha256sum`), verifica dello SHA-256 fallita. In quest'ultimo caso non ritentare aggirando la verifica: un archivio che non corrisponde al valore pubblicato non va installato.

Non simulare un'analisi di REA e non presentare come evidenze di REA risultati ottenuti con altri mezzi. Segnala l'impedimento con questa struttura:

- descrizione: che cosa manca, con le righe `NOTE=` dello script;
- opzione A: proseguire con soli mezzi di lettura disponibili nell'ambiente, per esempio `file`, `strings`, un dump esadecimale, l'elenco dei membri di un archivio, uno script breve che legge il file, applicando la disciplina della sezione "Continue when no route recognizes the file" di `REA.md` (citare offset e SHA-256, distinguere osservato, derivato e dedotto, non eseguire il bersaglio) e dichiarando che i risultati non provengono da REA;
- opzione B: rimuovere la causa, per esempio consentendo all'ambiente l'accesso a `registry.npmjs.org` e a `nodejs.org`, oppure preparare il computer dell'utente secondo la sezione 6, e riprendere l'indagine;
- raccomandazione motivata tra le due, in funzione della domanda: l'opzione A è adeguata a un inventario o a un'identificazione del formato, non a una domanda che richiede decompilazione;
- costo della scelta sbagliata: una conclusione sul comportamento di un programma tratta da stringhe e nomi di file, e presentata come accertata, può essere falsa senza che nessuno se ne accorga.

## 11. Differenze rispetto all'installazione di origine

| Aspetto | Installazione di origine | In Cowork con questa skill |
|---|---|---|
| Installazione della skill | `npx rea-agents setup` oppure `npx skills add morluto/rea --skill reverse-engineer-anything` | Caricamento dell'archivio `rea.zip` |
| Nome della skill | `reverse-engineer-anything` | `rea` |
| File delle istruzioni originali | `SKILL.md` | `REA.md` (contenuto identico) |
| Node.js | Prerequisito a carico dell'utente; REA non lo installa né lo aggiorna | Verificato e, se occorre, installato dallo script nella cartella privata |
| Pacchetto `rea-agents` | Acquisito con `npx` o con installazione globale; aggiornato con `rea update` | Installato e aggiornato dallo script a ogni uso |
| Ghidra e JDK | Installazioni esistenti; REA non le installa | Installati dallo script su richiesta, con `--with-ghidra` |
| Server MCP | Registrato da `setup` o dal plugin del client | Da accertare a ogni uso; preparazione con `scripts/rea-bootstrap.ps1`, registrazione approvata dall'utente |
| Posizione dell'artefatto | Disco del computer su cui gira l'agente | Cartella collegata alla sessione |
| Conferme | Piano di `setup`; approvazioni del client | Nessuna per l'installazione e l'aggiornamento del codice occorrente; conferma prima di scritture nella cartella dell'utente e di modifiche di configurazione; conferma specifica per l'esecuzione di un artefatto |
