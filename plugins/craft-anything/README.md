# Skill `craft-anything` per Cowork

| Campo | Valore |
|---|---|
| Titolo | Skill `craft-anything` per ambiente Cowork — README |
| Versione | 2.2.1 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso; motore, strumenti e metodo originali dell'ArtCraft Team e dei contributori di Craft Anything |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Scopo

La skill mette a disposizione di Claude, nell'ambiente Cowork, il metodo di indagine e la mappa degli strumenti del progetto Craft Anything (https://github.com/storytold/craft-anything): un motore open source in Rust che studia come funziona un software già distribuito (sito web, programma, app, gioco, pacchetto, firmware, cattura di rete) e ne guida la ricostruzione in un progetto nuovo, con risposte fondate su evidenze.

La skill non contiene il programma, ma lo procura da sé. All'inizio di ogni sessione d'uso verifica se `craft-anything-cli` è presente e aggiornato; se manca lo installa, se è superato lo aggiorna, senza chiedere conferma e riferendo in una riga che cosa ha fatto.

## Novità della versione 2.1

Correzione del caricamento: due file dell'opera di origine sono stati rinominati (`skill.md` in `skill-originale.md`, `prompts.rs` in `prompts-rs.txt`) e `SKILL.md` è ora la prima voce dell'archivio. Il contenuto dei file è invariato. Il dettaglio è in `CHANGELOG.md`.

## Novità della versione 2.0

1. Installazione e aggiornamento automatici del programma: `scripts/installa-aggiorna.sh` per Linux e macOS, `scripts/installa-aggiorna.ps1` per Windows.
2. Installazione automatica, su richiesta dell'indagine, dei motori esterni che il programma sa installare da sé.
3. Riscontro dei comandi sul programma reale, versione 0.6.1, in ambiente Linux.

Il dettaglio è in `CHANGELOG.md`.

## Contenuto del pacchetto

```
craft-anything/
├── SKILL.md                              Punto di ingresso: regole, automazione, metodo, ricostruzione
├── README.md                             Questo documento
├── CHANGELOG.md                          Modifiche rispetto alla versione 1.0
├── MANIFEST.md                           Elenco dei file con dimensione in byte e hash SHA-256
├── NOTICE.md                             Provenienza dei file e dichiarazione di licenza
├── LICENSE-APACHE                        Apache License 2.0 (copia dell'originale)
├── LICENSE-MIT                           Licenza MIT (copia dell'originale)
├── references/
│   ├── ambiente-cowork.md                Automazione e adattamenti all'ambiente Cowork (nuovo, in italiano)
│   └── originale/                        File dell'opera di origine, invariati, in inglese
│       ├── NOTICE                        Avvisi di licenza dell'opera di origine
│       ├── README.md                     README originale
│       ├── README.it.md                  Traduzione italiana ufficiale del README
│       ├── SECURITY.md                   Politica di sicurezza
│       ├── skill-originale.md                    Skill originale del progetto, versione 2
│       ├── recovery.md                   Connessione e ripristino
│       ├── prompts-rs.txt                   I sei percorsi guidati del server MCP (sorgente Rust)
│       └── docs/
│           ├── tools.md                  Elenco generato degli strumenti per insieme
│           ├── tool-ids.md               Schema dei nomi degli strumenti
│           ├── tool-status.md            Stato di verifica degli strumenti
│           ├── claude-code.md            Uso di Claude Code come costruttore
│           └── schemas/
│               └── craft.schema.json     Schema del file di progetto craft.json
└── scripts/
    ├── installa-aggiorna.sh              Installa o aggiorna il programma su Linux e macOS (nuovo)
    ├── installa-aggiorna.ps1             Installa o aggiorna il programma su Windows (nuovo)
    └── verifica-ambiente.sh              Controllo di sola lettura della presenza del programma (nuovo)
```

Il pacchetto contiene 23 file: 22 elencati con hash in `MANIFEST.md`, più `MANIFEST.md` stesso, che non può riportare il proprio hash.

## Installazione della skill

1. Caricare il file `craft-anything.zip` nella sezione delle skill di Claude (Impostazioni, voce relativa alle skill o alle funzionalità, comando di caricamento di una skill). La posizione esatta della voce dipende dalla versione dell'applicazione in uso.
2. Se è presente la versione 1.0, sostituirla.
3. Verificare che la skill `craft-anything` compaia nell'elenco e sia attiva.
4. Lo zip contiene un'unica cartella di primo livello, `craft-anything/`, con `SKILL.md` al suo interno.

Non occorre installare a mano il programma Craft Anything: provvede la skill al primo uso.

## Che cosa fa l'automazione

| Situazione rilevata | Azione della skill |
|---|---|
| Programma assente | Scarica il pacchetto dell'ultimo rilascio stabile, ne verifica la somma SHA-256 e lo installa nella cartella dell'utente |
| Programma superato | Installa il rilascio più recente accanto al precedente e sposta il collegamento stabile |
| Programma aggiornato | Nessuna azione |
| Pacchetto non disponibile o non avviabile (Linux, macOS) | Compila dal sorgente all'etichetta del rilascio, installando o aggiornando Rust se serve |
| Somma di controllo assente o diversa | Scarta il pacchetto; non installa nulla di non verificato |
| Motore esterno mancante e richiesto dall'indagine | Lo installa con `engines-install`, che verifica la somma pubblicata |
| Rete negata o installazione fallita | Riferisce la causa; se esiste una versione precedente prosegue con quella |

L'automazione non richiede privilegi di amministratore e non modifica `PATH`, profili di shell o configurazioni di altre applicazioni. Cartelle usate: su Linux e macOS `~/.local/share/craft-anything` e il collegamento `~/.local/bin/craft-anything-cli`; su Windows `%LOCALAPPDATA%\Programs\craft-anything` con l'avviatore `craft-anything-cli.cmd`.

Restano fuori dall'automazione, e richiedono una decisione dell'utente: la modalità Deep, l'esecuzione del codice del software esaminato, la registrazione del server MCP nei file di configurazione di altre applicazioni, l'accesso con credenziali a un agente di programmazione e ogni spesa.

## Uso

La skill si attiva con richieste in linguaggio naturale. Esempi:

- "Con Craft Anything, dimmi che cos'è questo eseguibile e quali funzioni espone."
- "Spiega come funziona il salvataggio dei file in questa mia applicazione, con le evidenze di ogni passaggio."
- "Confronta queste due versioni della mia app e dimmi che cosa è cambiato."
- "Studia in Clean room il sito della mia azienda e prepara il rapporto per ricostruirlo."
- "Verifica che Craft Anything sia installato e aggiornato."

Per ogni richiesta la skill accerta la titolarità o l'autorizzazione sul software da esaminare.

## Requisiti

- Esecuzione di comandi nell'ambiente della sessione e accesso di rete a github.com per scaricare i rilasci.
- Per la compilazione dal sorgente, usata soltanto come ripiego: `git`, un compilatore C, accesso di rete a crates.io e a static.rust-lang.org, alcuni gigabyte di spazio e molti minuti.
- Per la ricostruzione completa con il comando `rebuild`: un agente di programmazione installato e autenticato sullo stesso computer del programma. Il progetto supporta per primo Claude Code. La skill non installa agenti e non esegue accessi.
- Per lo studio di siti web: un browser basato su Chromium sul computer in cui gira il programma.

## Limiti e assunzioni

1. Verifiche eseguite il 2026-12-04 in un ambiente Linux x86_64: lo script di installazione ha scaricato, verificato e installato il rilascio reale 0.6.1; con rilasci simulati sono stati provati installazione, ripetizione senza effetti, aggiornamento e scarto di un pacchetto alterato; sul programma reale sono stati eseguiti i comandi di servizio (`doctor` con esito `healthy`, `commands`, `engines-list`, strumenti di memoria dell'indagine, `triage` in Clean room e in Deep su un file di prova). L'elenco completo è in `references/ambiente-cowork.md`, paragrafo 11.
2. Non verificati: la compilazione dal sorgente, lo script per Windows (PowerShell non era disponibile), il ramo macOS, l'aggiornamento fra due rilasci reali, il comando `rebuild`, gli strumenti per i siti web, `engines-install` e il funzionamento dentro una sessione Cowork reale. Lo script per Windows va considerato da collaudare al primo uso.
3. Non è noto se l'ambiente Cowork consenta l'accesso di rete a github.com, quanto possa durare un comando e se le installazioni sopravvivano alla sessione. Gli script riferiscono l'esito in ogni caso; se l'installazione non sopravvive, viene ripetuta alla sessione successiva.
4. La documentazione riprodotta fotografa il ramo principale del repository al commit `92fb575e7288e8c63dfeae67f6d38f9d691130a5` del ramo principale al 2026-12-07 (versione di lavoro 0.7.0), mentre l'ultimo rilascio stabile installabile è ancora lo 0.6.1. Alcune funzioni descritte possono non essere ancora presenti nel rilascio. In caso di discordanza prevalgono l'aiuto del programma e l'elenco reale degli strumenti.
5. Il progetto si dichiara in fase alfa iniziale: nomi dei pacchetti, opzioni e strumenti possono cambiare, e con essi può smettere di funzionare l'automazione. Lo script cerca il programma dentro il pacchetto per nome, per ridurre la dipendenza dalla struttura dell'archivio.
6. La skill installa ed esegue codice di terzi scaricato dalla rete. La protezione applicata è la verifica della somma SHA-256 pubblicata nello stesso rilascio: garantisce l'integrità dello scaricamento, non l'affidabilità del contenuto. La firma OpenPGP dei pacchetti, pure pubblicata dal progetto, non viene verificata.
7. L'ambito è sensibile. L'analisi di software altrui può incontrare limiti di legge e di contratto (diritto d'autore, condizioni di licenza del software esaminato, condizioni d'uso dei siti). La skill impone le regole di uso responsabile dichiarate dal progetto, ma non svolge alcuna valutazione giuridica del singolo caso, che resta a carico dell'utente.
8. Il comando `rebuild` richiede un agente di programmazione locale e una persona che risponda alle domande sul terminale. Dove mancano, la skill lo dichiara e limita il lavoro alla fase di studio.
9. I file dell'opera di origine sono riprodotti in inglese e senza modifiche. Le copie dei README contengono riferimenti a immagini non incluse. Sono escluse le parti del repository non necessarie al metodo: codice del motore, file di stato e pianificazione, documentazione degli altri agenti, marchi e immagini.
10. Il programma di origine installa nelle applicazioni che configura una propria skill con lo stesso nome `craft-anything`. Se questo pacchetto venisse estratto in una cartella di skill gestita da `craft-anything-cli setup`, il programma lo sostituirebbe con la propria, conservandone una copia con suffisso `.craft-anything.backup`. Il caricamento dello zip tra le skill di Claude non comporta questo effetto.

## Deroghe alle regole operative Cowork del committente

| Regola | Deroga | Motivo |
|---|---|---|
| R3.5, denominazione `NN_titolo-snake-case` | I file conservano i nomi richiesti dal formato delle skill (`SKILL.md`) e dall'opera di origine | Il formato delle skill impone `SKILL.md`; rinominare i file di origine ne ostacolerebbe il confronto con il repository |
| R4.3, fine riga CRLF | Tutti i file usano LF | I file riprodotti devono restare identici byte per byte agli originali; l'intestazione YAML e gli script per shell sono destinati a un ambiente Linux |
| R3.4, hash nell'intestazione | L'intestazione rinvia a `MANIFEST.md` | Un file non può contenere il proprio hash; i file riprodotti non ricevono alcuna intestazione aggiunta, per non alterarli |
| R3.3, meta-file DIFF e REVIEW | Non prodotti come file separati; `CHANGELOG.md` contiene la sintesi delle differenze e questo README i punti deboli | Pacchetto di piccole dimensioni, per il quale tre documenti distinti ripeterebbero lo stesso contenuto |
| R2.4 e R9.6, conferma prima di installare | L'installazione e l'aggiornamento del programma avvengono senza conferma | Istruzione esplicita del committente del 2026-12-04 |

## Verifica di integrità

Dalla cartella `craft-anything/`, in PowerShell:

```powershell
Get-ChildItem -Recurse -File | Where-Object Name -ne 'MANIFEST.md' | Get-FileHash -Algorithm SHA256
```

oppure, in una shell Linux:

```bash
find . -type f ! -name MANIFEST.md | sort | xargs sha256sum
```

I valori ottenuti devono coincidere con quelli riportati in `MANIFEST.md`.
