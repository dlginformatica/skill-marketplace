# Skill `cli-anything` per Cowork

| Campo | Valore |
|---|---|
| Titolo | Skill `cli-anything` per ambiente Cowork — README |
| Versione | 2.1.1 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso; metodologia originale dei contributori di CLI-Anything (HKUDS) |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Scopo

La skill mette a disposizione di Claude, nell'ambiente Cowork, la metodologia del progetto CLI-Anything (https://github.com/HKUDS/CLI-Anything) per costruire, estendere, collaudare, validare ed elencare harness, cioè interfacce a riga di comando che consentono a un agente di pilotare un software reale, e per installare harness già pubblicati tramite il catalogo CLI-Hub.

Dalla versione 2.0 la skill risolve da sola le proprie dipendenze: uno script di bootstrap rileva e installa l'interprete Python, i pacchetti Python, `git` e il software di destinazione. Tutto avviene senza conferma; `--senza-sistema` esclude il gestore di pacchetti del sistema.

## Contenuto del pacchetto

```
cli-anything/
├── SKILL.md                         Punto di ingresso: bootstrap, scelta della modalità, regole
├── README.md                        Questo documento
├── CHANGELOG.md                     Registro delle modifiche tra le versioni
├── MANIFEST.md                      Elenco dei file con dimensione in byte e hash SHA-256
├── NOTICE.md                        Provenienza dei file e dichiarazione di licenza
├── LICENSE                          Apache License 2.0 (copia dell'originale)
├── references/
│   ├── HARNESS.md                   Metodologia completa (originale, in inglese)
│   ├── ambiente-cowork.md           Adattamenti all'ambiente Cowork (nuovo, in italiano)
│   ├── cli-hub-meta-skill.md        Uso di cli-hub e delle matrici di workflow (originale)
│   ├── commands/                    Specifiche delle cinque modalità del plugin (originali)
│   │   ├── cli-anything.md
│   │   ├── refine.md
│   │   ├── test.md
│   │   ├── validate.md
│   │   └── list.md
│   ├── guides/                      Guide tematiche (originali)
│   │   ├── auto-save-dry-run.md
│   │   ├── filter-translation.md
│   │   ├── mcp-backend.md
│   │   ├── preview-methodology.md
│   │   ├── pypi-publishing.md
│   │   ├── session-locking.md
│   │   ├── skill-generation.md
│   │   └── timecode-precision.md
│   └── docs/
│       └── PREVIEW_PROTOCOL.md      Protocollo dei bundle di anteprima (originale)
└── scripts/
    ├── cli-anything-bootstrap.sh    Risoluzione automatica delle dipendenze, Linux e macOS (nuovo)
    ├── cli-anything-bootstrap.ps1   Risoluzione automatica delle dipendenze, Windows (nuovo)
    ├── repl_skin.py                 Interfaccia REPL unificata, da copiare negli harness
    ├── preview_bundle.py            Supporto ai bundle di anteprima, da copiare negli harness
    ├── skill_generator.py           Generatore del SKILL.md dell'harness
    └── templates/
        └── SKILL.md.template        Modello Jinja2 usato dal generatore
```

Il pacchetto contiene 29 file: 28 elencati con hash in `MANIFEST.md`, più `MANIFEST.md` stesso, che non può riportare il proprio hash.

## Installazione

1. Caricare il file `cli-anything.zip` nella sezione delle skill di Claude (Impostazioni, voce relativa alle skill o alle funzionalità, comando di caricamento di una skill). La posizione esatta della voce dipende dalla versione dell'applicazione in uso.
2. Se è presente la versione 1.0, sostituirla: le due versioni hanno lo stesso nome.
3. Verificare che la skill `cli-anything` compaia nell'elenco e sia attiva.

Non occorre altro: alla prima attivazione la skill esegue lo script di bootstrap e prepara l'ambiente.

## Risoluzione automatica delle dipendenze

| Dipendenza | Risoluzione |
|---|---|
| Python 3.10 o successivo | Di sistema se adeguato; altrimenti gestore di pacchetti; altrimenti `uv` scaricato con verifica SHA-256 e Python gestito, senza privilegi di amministratore |
| `click`, `prompt_toolkit`, `jinja2`, `pytest`, `setuptools`, `wheel`, `cli-anything-hub` | Installati in un ambiente virtuale privato |
| Pacchetti Python aggiuntivi dell'harness | Opzione `--pip` |
| `git` | Gestore di pacchetti |
| Software di destinazione (LibreOffice, Blender, GIMP e altri quindici nomi noti, oppure qualunque altro con `--exec` e `--package`) | Gestore di pacchetti, opzione `--software` |

Caratteristiche: esecuzione senza domande; idempotenza (una seconda esecuzione non modifica nulla); scrittura limitata alla cartella privata `~/.cli-anything` (su Windows `%LOCALAPPDATA%\cli-anything`), salvo i pacchetti di sistema; riepilogo finale in righe `CHIAVE=valore`; codici di uscita 0 (tutto risolto), 3 (manca un software richiesto), 4 (mancano le dipendenze di base), 2 (errore d'uso).

Uso diretto, fuori dalla skill:

```bash
bash scripts/cli-anything-bootstrap.sh --software libreoffice
```

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\cli-anything-bootstrap.ps1 -Software libreoffice
```

## Uso

La skill si attiva con richieste in linguaggio naturale. Esempi:

- "Costruisci un harness CLI-Anything per il repository https://github.com/<organizzazione>/<progetto>."
- "Estendi l'harness in questa cartella con le funzioni di esportazione in PDF."
- "Esegui i test dell'harness e aggiorna TEST.md."
- "Valida l'harness rispetto allo standard CLI-Anything."
- "Quali CLI cli-anything sono installate?"
- "Cerca nel catalogo CLI-Hub una CLI per il montaggio video e installala."

Per le modalità di costruzione ed estensione occorre fornire il percorso locale del sorgente del software oppure l'URL del repository: il solo nome del software non è sufficiente.

## Requisiti residui

Lo script risolve le dipendenze, ma non può creare le condizioni seguenti, che restano requisiti dell'ambiente:

- la possibilità di eseguire comandi (shell `bash` su Linux e macOS, PowerShell 5.1 o successivo su Windows);
- l'accesso di rete a PyPI e, per `uv` e per i sorgenti, a GitHub;
- per i pacchetti di sistema, privilegi di amministratore già disponibili senza password (Linux) oppure l'approvazione della richiesta di elevazione (Windows).

## Collaudo effettuato

| Prova | Ambiente | Esito |
|---|---|---|
| Verifica su ambiente vuoto (`--check`) | Linux x86_64, contenitore | Codice 4, come atteso |
| Installazione completa con Python di sistema | Linux x86_64 | Codice 0 |
| Seconda esecuzione | Linux x86_64 | Codice 0, nessuna modifica, circa 1 secondo |
| Aggiornamento (`--upgrade`) | Linux x86_64 | Codice 0 |
| Installazione reale di `sox` e di `xvfb` con `apt-get`, pacchetto aggiuntivo `mcp` con `--pip` | Linux x86_64 | Installati |
| Software sconosciuto | Linux x86_64 | Codice 3, motivo riportato |
| Assenza di Python, di `uv` e di gestore di pacchetti | Linux x86_64, `PATH` ridotto | `uv` scaricato e verificato, Python 3.12 gestito, pacchetti installati |
| Analisi sintattica dello script PowerShell | Windows, PowerShell 5.1 | Nessun errore |
| Verifica (`-Check`) con LibreOffice, GIMP, FFmpeg | Windows | Individuati fuori dal `PATH` |
| Installazione completa in cartella temporanea, poi rimossa | Windows, Python di sistema | Codice 0; seconda esecuzione circa 3 secondi |
| `skill_generator.py` su un harness di prova minimo | Linux x86_64 | SKILL.md generato |

## Limiti e assunzioni

1. I file di metodologia sono riprodotti in lingua inglese e senza modifiche, per conservare la fedeltà all'originale e la verificabilità tramite hash.
2. La skill fotografa il repository al commit `34f519533bc175d2fe287ab8316b0dd99bb9cc43` del 2026-09-22. Aggiornamenti successivi della metodologia non sono inclusi; i pacchetti Python, invece, vengono installati nella versione corrente al momento dell'esecuzione.
3. La skill nel suo insieme non è stata provata in una sessione Cowork reale né sottoposta a una valutazione comparativa con e senza skill. Sono stati collaudati gli script, come da tabella precedente.
4. Non sono stati collaudati: macOS; i gestori di pacchetti diversi da `apt-get`; l'uso di `sudo -n` da utente non amministratore; su Windows, l'installazione tramite `winget` e il percorso tramite `uv`. Queste parti sono scritte secondo la documentazione degli strumenti ma non eseguite.
5. I nomi dei pacchetti di sistema e gli identificativi `winget` dei software noti possono differire tra distribuzioni e cambiare nel tempo. Quando un'installazione non riesce lo script lo segnala e la skill prescrive vie alternative.
6. L'automazione ha un confine che non dipende dallo script: se l'ambiente non concede privilegi di amministratore, se la rete è bloccata, o se il software esiste soltanto per un altro sistema operativo o richiede una licenza commerciale, il software reale non può essere installato. In quel caso la skill si ferma e lo segnala, senza ripieghi.
7. L'installazione automatica comporta l'esecuzione di codice di terzi senza conferma preventiva: pacchetti da PyPI (entro intervalli di versione fissati dalla 2.1.0), (tra cui `cli-anything-hub` e gli eventuali `cli-anything-<software>`, mantenuti da una comunità di contributori), `uv`, pacchetti di sistema. La somma di controllo è verificata soltanto per `uv`. La skill riporta nel rapporto finale nome e versione di quanto installato.
8. Un harness collaudato in Cowork è dimostrato funzionante in quell'ambiente e non sul computer dell'utente, in particolare se questo usa Windows.
9. Sono escluse dal pacchetto le parti del repository non necessarie alla metodologia: gli harness già pronti per i singoli software, le skill specifiche nella cartella `skills/`, il codice di `cli-hub`, gli adattatori per altri agenti, la documentazione del sito e i test del generatore.

## Deroghe alle regole operative Cowork del committente

| Regola | Deroga | Motivo |
|---|---|---|
| R3.5, denominazione `NN_titolo-snake-case` | I file conservano i nomi richiesti dal formato delle skill (`SKILL.md`) e dall'opera di origine | Il formato delle skill impone `SKILL.md`; rinominare i file di origine romperebbe i riferimenti incrociati interni |
| R4.3, fine riga CRLF | Tutti i file usano LF, compreso lo script PowerShell | I file riprodotti devono restare identici byte per byte agli originali; l'intestazione YAML e gli script di shell richiedono LF; PowerShell accetta entrambi |
| R3.4, hash nell'intestazione | L'intestazione rinvia a `MANIFEST.md` | Un file non può contenere il proprio hash; i file riprodotti non ricevono alcuna intestazione aggiunta, per non alterarli |
| R3.3, meta-file DIFF e REVIEW | Non prodotti come file separati | La sintesi tematica delle differenze è in `CHANGELOG.md`; i punti deboli sono nella sezione "Limiti e assunzioni" |
| R2.2, conferma del piano prima dell'esecuzione | La skill installa le dipendenze senza conferma, comprese quelle di sistema | Istruzione puntuale del committente del 2026-12-04, confermata il 2026-12-07; la conferma resta per la scrittura nelle cartelle dell'utente |
| Codifica dei messaggi dello script PowerShell | Soltanto caratteri ASCII, senza lettere accentate | Windows PowerShell 5.1 legge i file UTF-8 senza BOM con la code page di sistema |

## Verifica di integrità

Dalla cartella `cli-anything/`, in PowerShell:

```powershell
Get-ChildItem -Recurse -File | Where-Object Name -ne 'MANIFEST.md' | Get-FileHash -Algorithm SHA256
```

oppure, in una shell Linux:

```bash
find . -type f ! -name MANIFEST.md | sort | xargs sha256sum
```

I valori ottenuti devono coincidere con quelli riportati in `MANIFEST.md`.
