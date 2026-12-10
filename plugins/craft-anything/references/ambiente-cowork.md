# Adattamenti all'ambiente Cowork

| Campo | Valore |
|---|---|
| Titolo | Skill `craft-anything` per ambiente Cowork — adattamenti all'ambiente e automazione |
| Versione | 2.2.1 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## 1. Perché serve questo documento

La documentazione originale di Craft Anything presuppone uno di due contesti: l'applicazione desktop sul computer dell'utente, oppure un agente di programmazione (Claude Code per primo) che gira sullo stesso computer in cui è installato `craft-anything-cli` e che riceve gli strumenti attraverso un server MCP locale. Una sessione Cowork non coincide necessariamente con nessuno dei due: i comandi possono essere eseguiti in una macchina di lavoro Linux separata dal computer dell'utente, con rete, programmi installati e cartelle visibili propri.

Questo documento descrive l'automazione con cui la skill procura e tiene aggiornato il programma, che cosa accertare e come adattare il metodo. Le caratteristiche dell'ambiente Cowork non sono date per note: gli script le rilevano a ogni esecuzione.

## 2. Principio: la skill provvede da sé

Per istruzione del committente del 2026-12-04, la skill deve automatizzare tutto ciò che occorre quando l'ambiente è privo del codice necessario o ne ha una versione non aggiornata. Ne discende la regola operativa seguente.

1. All'inizio di ogni sessione d'uso si esegue `scripts/installa-aggiorna.sh` (su Windows `scripts/installa-aggiorna.ps1`), senza chiedere conferma.
2. Lo script non fa nulla se il programma è presente e aggiornato; installa se manca; aggiorna se è superato.
3. Dopo ogni intervento la skill riferisce all'utente, in una riga, versione, metodo e percorso.
4. Quando un'indagine richiede un motore esterno mancante e installabile, la skill lo installa con lo strumento del programma (`engines-install`).
5. Restano escluse dall'automazione, perché toccano beni dell'utente diversi dal programma: la modalità Deep, l'esecuzione del codice del target, la registrazione del server MCP nei file di configurazione di altre applicazioni, l'accesso con le credenziali di un agente di programmazione e ogni spesa. Su questi punti la skill chiede.

## 3. Che cosa fa `scripts/installa-aggiorna.sh`

Sistemi gestiti: Linux (x86_64, aarch64, riscv64) e macOS.

| Fase | Azione |
|---|---|
| Rilevazione | Sistema e architettura (`uname`), programma presente e sua versione (`--version`) |
| Ultima versione | Reindirizzamento della pagina `releases/latest`; in mancanza, etichette del repository lette con `git ls-remote`, considerando soltanto quelle stabili nella forma `vN.N.N` ed escludendo le notturne |
| Decisione | Nessuna azione se la versione installata è uguale o successiva all'ultimo rilascio stabile |
| Via 1, pacchetto | Scarica `craft-anything-<ver>-linux-<arch>.tar.gz` (su macOS `craft-anything-cli-<ver>-macos-universal.zip`) e `SHA256SUMS.txt`; confronta la somma SHA-256; scarta il pacchetto se la somma manca o differisce; verifica che il programma estratto si avvii |
| Via 2, sorgente | Se la via 1 fallisce: controlla `git` e un compilatore C; verifica Rust 1.97 o successivo e, se manca o è più vecchio, lo installa o lo aggiorna con `rustup` nella cartella dell'utente; clona il repository all'etichetta del rilascio; esegue `cargo install --locked --path apps/craft-anything-cli` |
| Attivazione | Copia in `~/.local/share/craft-anything/versioni/<ver>/`, aggiorna il collegamento `~/.local/bin/craft-anything-cli`, scrive `~/.local/share/craft-anything/installazione.txt` con versione, metodo, somma del pacchetto, data e versione precedente |

Opzioni: `--controlla` (sola lettura), `--versione N.N.N`, `--forza`, `--solo-sorgente`, `--no-sorgente`, `--prefisso DIR`, `--bin DIR`. Variabili d'ambiente: `CRAFT_ANYTHING_PREFIX`, `CRAFT_ANYTHING_BIN_DIR`, `CRAFT_ANYTHING_RELEASE_BASE` e `CRAFT_ANYTHING_REPO_URL` (queste ultime due per specchi interni).

Codici di uscita: 0 presente e aggiornato; 10, 11 e 12 soltanto con `--controlla` (aggiornamento disponibile, non installato, ultima versione non determinabile con programma presente); 20 programma assente e ultima versione non determinabile; 21 installazione fallita con tutti i metodi consentiti; 2 errore d'uso.

Garanzie: nessun privilegio di amministratore; nessuna modifica a `PATH`, ai profili di shell o a configurazioni di altre applicazioni; nessun pacchetto installato senza somma di controllo verificata; la versione precedente non viene rimossa e resta in `versioni/`; in caso di fallimento il collegamento esistente non viene toccato.

La compilazione dal sorgente può richiedere molti minuti e alcuni gigabyte di spazio. Se la sessione impone un limite di durata ai comandi, lanciare lo script in secondo piano e attenderne l'esito. Le versioni precedenti in `versioni/` si possono eliminare a mano quando non servono più.

## 4. Che cosa fa `scripts/installa-aggiorna.ps1`

Per un computer Windows, quando la sessione dispone di un mezzo autorizzato per eseguirvi comandi (per esempio un terminale remoto concesso dall'utente). Usa l'archivio portatile `craft-anything-<ver>-windows-<x64|arm64>-portable.zip`, verificato con `SHA256SUMS.txt`. Installa in `%LOCALAPPDATA%\Programs\craft-anything\versioni\<ver>\`, crea l'avviatore stabile `craft-anything-cli.cmd` nella cartella superiore e scrive `installazione.txt`. Opzioni: `-Controlla`, `-Versione`, `-Forza`, `-Prefisso`. I codici di uscita sono gli stessi dello script per Linux.

Lo script rimuove dalla copia installata il file `portable.txt`. Secondo il testo di quel file, la sua presenza accanto al programma fa conservare impostazioni, registri e motori in una cartella accanto all'eseguibile; poiché ogni versione ha la propria cartella, un aggiornamento li farebbe perdere. Senza quel file il programma usa `%APPDATA%\craft-anything`.

Lo script non esegue l'installatore MSI, che richiederebbe l'interazione dell'utente o privilegi elevati, e non prevede la compilazione dal sorgente. Sui sistemi Windows a 32 bit il rilascio 0.6.1 non offre un archivio portatile: lo script lo segnala come installazione fallita.

## 5. Dopo l'installazione

1. **Controllo.** `craft-anything-cli --output-format text doctor` elenca programma, registrazioni, motori esterni, backend e autoverifica del server MCP, e termina con `healthy` quando l'installazione è sana.
2. **Motori esterni.** `craft-anything-cli engines-list` indica per ciascun motore se è stato trovato e se è installabile dal programma (`installable_here`). Installare soltanto quelli che l'indagine richiede: `craft-anything-cli engines-install --engine ghidra`, e analogamente `adb`, `jadx`, `apktool` e gli altri con scaricamento fissato. Il programma verifica ogni scaricamento con la somma SHA-256 pubblicata. Un browser basato su Chromium, necessario per studiare i siti web, non è installabile dal programma: se manca, riferirlo all'utente.
3. **Server MCP.** `craft-anything-cli mcp` avvia il server su ingresso e uscita standard. La registrazione nelle applicazioni si prepara con `craft-anything-cli setup --dry-run`, che mostra il piano senza scrivere nulla; tra i client riconosciuti figurano `claude_code` e `claude_desktop`. Applicarla soltanto dopo l'assenso dell'utente. Secondo `references/originale/recovery.md`, `setup` aggiunge o aggiorna la sola voce `craft-anything`, conserva commenti e altri server, scrive prima una copia `.craft-anything.backup` del file originale e ripristina l'originale se il risultato non si rilegge correttamente. Dopo un aggiornamento del programma il percorso stabile (collegamento o avviatore) resta lo stesso, quindi una registrazione che punta a quel percorso continua a valere.
4. **Agente di programmazione.** Il comando `rebuild` richiede un agente installato e autenticato sullo stesso computer. La skill non installa agenti e non esegue accessi con credenziali: `doctor` indica che cosa manca e come rimediare.

## 6. Che cosa accertare sull'ambiente

1. **Rete.** Lo script riferisce da sé l'impossibilità di raggiungere github.com (codici 20 e 21). Lo studio di un sito richiede inoltre l'accesso a quel sito. Una richiesta rifiutata dalla politica di rete dell'ambiente va riferita come blocco, senza tentare percorsi alternativi.
2. **Dove si trova il target.** Un percorso come `C:\…` o `D:\…` indicato dall'utente sta sul suo computer, non nella macchina di lavoro. Il motore apre soltanto i file che vede dal luogo in cui gira. Stabilire se il file è raggiungibile attraverso una cartella collegata alla sessione e, in caso contrario, chiedere all'utente come renderlo disponibile, oppure installare ed eseguire il programma sul computer in cui il file si trova.
3. **Persistenza.** Ciò che è installato nella macchina di lavoro può non sopravvivere alla sessione. Per questo lo script va eseguito a ogni sessione: se l'installazione è ancora presente e aggiornata non costa nulla.
4. **Browser.** Gli strumenti dell'insieme browser avviano un browser sul computer in cui gira il motore. `doctor` dice se ne ha trovato uno.

## 7. Differenze operative rispetto alla documentazione originale

| Tema | Documentazione originale | In Cowork |
|---|---|---|
| Installazione | A cura della persona, dai pacchetti del rilascio | Automatica, con `scripts/installa-aggiorna.sh` o `.ps1` |
| Aggiornamento | A cura della persona (AppImageUpdate per l'AppImage) | Automatico a ogni sessione, sull'ultimo rilascio stabile |
| Canale | Server MCP locale lanciato dall'app o dall'agente | Strumenti MCP se presenti; altrimenti riga di comando |
| Memoria dell'indagine | Conservata nel progetto aperto dal server | Dalla riga di comando usare sempre `--project <cartella>.cany` in una cartella che l'utente può conservare |
| Sessione del browser | Unica per tutta la sessione MCP | Dalla riga di comando ogni comando è una sessione a sé: `web_site_open` seguito da `web-site-capture` non funziona |
| Domande all'utente | Schede con pulsanti nell'app (`core_person_ask`) | Porre la domanda nella conversazione Cowork |
| Approvazioni | Schede dell'app (`core_action_approve`) | Chiedere conferma nella conversazione prima di ogni azione fuori dal progetto |
| Cartella dei progetti | `Documents/Craft Anything` sul computer dell'utente | Indicarla con `--projects-dir` o `--project-folder`, scegliendone una che l'utente raggiunge |
| Modalità | Interruttore nell'app o impostazione `deep_mode` | Preferire le opzioni per singola esecuzione `--clean-room` e `--deep`, che non modificano le impostazioni salvate |

## 8. Il comando `rebuild` in Cowork

La fase Build di `rebuild` non è eseguita dal motore: è affidata a un agente di programmazione che il motore lancia come processo figlio. Secondo `references/originale/docs/claude-code.md`, per Claude Code il motore cerca il programma `claude` sul computer, lo avvia in modalità senza interfaccia con i propri strumenti offerti tramite configurazione MCP, verifica prima l'accesso con `claude auth status` e, se l'utente non ha effettuato l'accesso, si ferma chiedendo di eseguire `claude auth login`. Il motore non legge né conserva credenziali; l'uso ricade sull'accordo dell'utente con il fornitore del modello.

Ne discendono tre conseguenze.

1. Se `craft-anything-cli` gira in una macchina di lavoro priva di un agente installato e autenticato, `rebuild` si ferma prima di costruire. Verificarlo con `doctor`; non procedere per tentativi.
2. Se il programma è installato sul computer dell'utente insieme a Claude Code, `rebuild` va eseguito lì, con una persona che risponda alle domande del costruttore sul terminale.
3. In assenza di tutto ciò, la sessione Cowork può condurre la fase Study, consegnare risultanze e rapporto e, se l'utente lo chiede, scrivere essa stessa un progetto nuovo a partire dalle evidenze. In questo caso dichiarare che la costruzione non è stata eseguita dal motore e che la fase Check del motore non è stata applicata, e rispettare comunque le regole di uso responsabile di `SKILL.md`, paragrafo 2.

I cicli di rifinitura sono limitati per impostazione predefinita (due dalla riga di comando, modificabili con `--rounds`). Non aumentarli senza richiesta dell'utente: ogni ciclo consuma l'utilizzo del suo abbonamento o della sua chiave.

## 9. Modalità Clean room e Deep

La Clean room è predefinita e va mantenuta salvo richiesta esplicita. In Clean room il motore lavora da ciò che è visibile dall'esterno: immagini aggiunte dall'utente, il sito come lo vede un visitatore e, se consentito, un'immagine della finestra dell'applicazione. Riscontro sulla versione 0.6.1: in Clean room l'apertura di un file locale è rifiutata con `feature_missing` e `details.reason` uguale a `clean_room`.

La modalità Deep legge codice e file del programma con i motori interni (e con Ghidra se installato) e il JavaScript di un sito. Prima di attivarla: ottenere la richiesta esplicita dell'utente, ricordargli che è prevista per uso privato su software che possiede o è autorizzato a esaminare, e usare `--deep` per la singola esecuzione. Per un server MCP già avviato lo strumento è `settings_set` con `deep_mode` impostato a `true`; l'operazione modifica un'impostazione salvata e va segnalata all'utente.

Un server MCP può essere avviato con `--restricted`, pensato per macchine condivise: disattiva gli strumenti che agiscono sulla macchina e, salvo `--allow-web` e `--allow-capture`, anche quelli web e di cattura. Se uno strumento è rifiutato per questo motivo, riferire all'utente il rimedio indicato dall'errore. Non riavviare il server con opzioni più permissive di propria iniziativa.

## 10. Consegna dei risultati

1. Il rapporto leggibile si ottiene con `core_report_write` oppure, dalla riga di comando, con `craft-anything-cli report --out <file>` (Markdown) o `report --html --out <file>` (pagina HTML autonoma). L'opzione `--no-evidence` omette l'appendice del registro delle evidenze.
2. Salvare rapporto, cartella di progetto `.cany` e ogni progetto generato in una cartella che l'utente conserva. Le cartelle temporanee della macchina di lavoro non sono una destinazione finale.
3. Prima della consegna rileggere il rapporto alla ricerca di segreti, cookie o dati personali finiti nelle evidenze, e rimuoverli o segnalarli.
4. Nel messaggio di consegna indicare: target e sua provenienza, modalità usata, canale usato, versione del programma, eventuali installazioni o aggiornamenti eseguiti, strumenti con stato Partial o Unverified su cui poggiano le conclusioni, questioni rimaste aperte.

## 11. Che cosa è stato verificato e che cosa no

Verificato il 2026-12-04 in un ambiente Linux x86_64:

1. `installa-aggiorna.sh` ha determinato l'ultimo rilascio stabile (0.6.1), scaricato il pacchetto reale, verificato la somma SHA-256 su `SHA256SUMS.txt`, installato il programma e creato collegamento e registro.
2. Con un rilascio simulato in locale sono stati provati: installazione, ripetizione senza effetti, aggiornamento da una versione alla successiva, scarto di un pacchetto con somma alterata con conservazione della versione precedente, opzione `--controlla`, errore d'uso.
3. Sul programma reale 0.6.1 sono stati eseguiti `--version`, `--help`, `doctor` (esito `healthy`, autoverifica del server MCP con 30 strumenti elencati), `commands` (323 strumenti), `engines-list`, `core-investigation-show` con `--project`, `triage` in Clean room (rifiutato come descritto) e in modalità Deep su un file di prova creato per lo scopo.
4. I nomi dei pacchetti di Linux, macOS e Windows e la struttura dell'archivio portatile di Windows sono stati riscontrati sul rilascio 0.6.1.

Non verificato:

1. La via 2 (compilazione dal sorgente) non è stata eseguita: la logica è stata scritta sulle istruzioni del README originale, ma l'intero percorso non è stato provato.
2. `installa-aggiorna.ps1` non è stato eseguito: nell'ambiente di redazione non era disponibile PowerShell.
3. Il ramo macOS dello script non è stato eseguito.
4. L'aggiornamento è stato provato soltanto con rilasci simulati, perché esiste un solo rilascio stabile più recente di quello installato da confrontare.
5. Il comando `rebuild`, gli strumenti dell'insieme browser, `engines-install` e il funzionamento del server MCP dentro una sessione Cowork reale non sono stati provati.
6. Il comportamento dell'ambiente Cowork (rete, durata massima dei comandi, persistenza, visibilità dei server MCP locali) non è stato verificato e non è descritto qui come un dato di fatto.

Il progetto si dichiara in fase alfa iniziale: strumenti, opzioni e nomi dei pacchetti possono cambiare. In caso di discordanza prevalgono `craft-anything-cli --help`, `craft-anything-cli commands` e l'elenco reale degli strumenti MCP. La documentazione riprodotta in `references/originale/` fotografa il ramo principale al commit `0d0d6c473154ec54cc3550659be63aab222e6d58` del 2026-12-03 (versione di lavoro 0.7.0) e può quindi descrivere funzioni non ancora presenti nel rilascio stabile 0.6.1.

---

IDENTITÀ: craft-anything v2.2.1 — codice C3DA75 — gate 2026-12-07
