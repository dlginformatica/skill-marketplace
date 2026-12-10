# Skill `find-skills` per Cowork

| Campo | Valore |
|---|---|
| Titolo | Skill `find-skills` per ambiente Cowork — README |
| Versione | 1.1.0 |
| Data | 2026-12-07 (prima edizione 2026-12-06) |
| Autori | Adattamento Cowork redatto con Claude per DLG; skill originale `find-skills` di Vercel, Inc. e dei contributori di `vercel-labs/skills` |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Scopo

La skill mette a disposizione di Claude, nell'ambiente Cowork, due capacità collegate.

La prima è quella della skill di origine `find-skills` del repository https://github.com/vercel-labs/skills: cercare skill per agenti nell'indice aperto https://skills.sh/, valutarne la qualità e proporle all'utente.

La seconda è nuova e risponde alla richiesta del committente del 2026-12-06: scelta una skill, accertare se è convertibile per Cowork e, in caso positivo, convertirla in un pacchetto zip caricabile, con controlli eseguiti prima e dopo la conversione. La conversione segue lo stesso principio delle skill `cli-anything`, `rea` e `craft-anything` dello stesso progetto: file di origine identici byte per byte, adattamenti in file nuovi in italiano, hash SHA-256 di ogni file.

La skill non contiene la riga di comando `skills`: lo script `scripts/find-skills-bootstrap.sh` la installa e la aggiorna da sé, insieme a Node.js se occorre, in una cartella privata e senza chiedere conferme.

## Identificazione del repository

La richiesta indicava "la repo find-skills" senza il nome del proprietario. Nel progetto è già installato il plugin `find-skills-cowork` 1.0.0, che dichiara come origine `vercel-labs/skills`, file `skills/find-skills/SKILL.md`. Su questa base il repository è stato identificato in https://github.com/vercel-labs/skills. Se il repository inteso era un altro, il pacchetto va rifatto.

## Contenuto del pacchetto

```
find-skills/
├── SKILL.md                                 Punto di ingresso: attivazione, quattro fasi, regole, limiti
├── FIND-SKILLS.md                           Istruzioni originali di ricerca e valutazione (SKILL.md di origine, in inglese)
├── README.md                                Questo documento
├── MANIFEST.md                              Elenco dei file con dimensione in byte e hash SHA-256
├── NOTICE.md                                Provenienza dei file e dichiarazione di licenza
├── LICENSE                                  Licenza MIT (copia dell'originale)
├── scripts/
│   ├── find-skills-bootstrap.sh             Preparazione automatica dell'ambiente Linux o macOS (nuovo)
│   └── converti_skill.py                    Ricerca, acquisizione, controlli, confezionamento (nuovo)
└── references/
    ├── ambiente-cowork.md                   Adattamenti all'ambiente Cowork (nuovo, in italiano)
    ├── criteri-convertibilita.md            Criteri per il verdetto di convertibilità (nuovo, in italiano)
    ├── procedura-conversione.md             Procedura di conversione e consegna (nuovo, in italiano)
    └── originale/
        ├── README.md                        Descrizione della riga di comando skills (originale)
        └── docs/
            ├── agents.md                    Agenti supportati (originale)
            ├── api.md                       Interfaccia di programmazione (originale)
            ├── commands.md                  Riferimento dei comandi (originale)
            ├── creating-skills.md           Formato delle skill (originale)
            └── troubleshooting.md           Problemi comuni, variabili, telemetria (originale)
```

Il pacchetto contiene 17 file: 16 elencati con hash in `MANIFEST.md`, più `MANIFEST.md` stesso, che non può riportare il proprio hash.

## Installazione

1. Caricare il file `find-skills.zip` nella sezione delle skill di Claude (comando di caricamento di una skill). La posizione esatta della voce dipende dalla versione dell'applicazione in uso.
2. Verificare che la skill `find-skills` compaia nell'elenco e sia attiva.
3. Lo zip contiene un'unica cartella di primo livello, `find-skills/`, con `SKILL.md` al suo interno.
4. Il plugin `find-skills-cowork` 1.0.0, già installato, risponde alle stesse richieste di ricerca e non ha la fase di conversione. Per evitare che le due skill si contendano l'attivazione conviene disattivarlo; la scelta resta al committente.

## Uso

La skill si attiva con richieste in linguaggio naturale. Esempi:

- "Esiste una skill per scrivere changelog? Trovamela e, se si può, convertila per Cowork."
- "Cerca su skills.sh una skill per la revisione dell'accessibilità delle interfacce web."
- "Converti per Cowork la skill `web-design-guidelines` del repository `vercel-labs/agent-skills`."
- "Ho scaricato questo zip di un repository di skill: verifica se la skill `xyz` è convertibile e convertila."

Le fasi sono quattro: preparazione dell'ambiente, ricerca e scelta, verifica di convertibilità, conversione e consegna. La scelta della skill spetta all'utente; la skill chiede una decisione anche quando la licenza è assente, quando il nome è già usato da una skill installata e quando trova indizi di contenuto ostile. Per il resto procede senza interruzioni.

Il risultato di una conversione è una cartella di consegna con: lo zip, il file `.sha256`, `README.md`, `MANIFEST.md`, `rapporto-pre.md` (controlli prima della conversione, con verdetto) e `rapporto-post.md` (trenta controlli sullo zip).

## Requisiti

- Python 3.9 o successivo, per lo strumento di conversione; soltanto libreria standard.
- git, per acquisire un repository; in mancanza, o se GitHub non è raggiungibile, un archivio zip o una cartella forniti dall'utente.
- Per la riga di comando `skills`: nessun prerequisito da installare a mano. Lo script procura Node.js 22.20.0 o successivo e il pacchetto npm `skills`; occorrono l'accesso di rete a `registry.npmjs.org` e, se Node.js manca, a `nodejs.org`, oltre a `curl` o `wget`, `tar` e `sha256sum`.
- Per la ricerca dall'ambiente di esecuzione: accesso di rete a `skills.sh`. In mancanza, strumenti di navigazione o di ricerca web nella sessione.
- Una cartella collegata del computer dell'utente, per la consegna.

## Collaudo eseguito

Ambiente: contenitore Linux x64 cloud, Python 3.13.18, Node.js v22.23.5, il 2026-12-06.

| Prova | Esito |
|---|---|
| `find-skills-bootstrap.sh`: installazione di `skills` 1.10.1 da zero | Riuscita |
| Seconda esecuzione senza scaricamenti | Riuscita (`SKILLS_CLI_ACTION=none`) |
| Aggiornamento automatico da `skills` 1.9.0, installata apposta, a 1.10.1 | Riuscito |
| Opzione `--no-update` con versione 1.9.0 | Stato `outdated`, nessuna modifica |
| Installazione di Node.js v24.23.0 nella cartella privata con `--force-local-node` | Riuscita, SHA-256 verificato |
| Opzione `--check` su cartella vuota | Nessuna installazione, codice di uscita 3 |
| `converti_skill.py cerca` contro un indice simulato in locale | Riuscita: risultati completi e parziali, caratteri di controllo rimossi, esito distinto per nessun risultato |
| `converti_skill.py cerca` contro skills.sh | Non eseguibile: host respinto dal filtro di rete; esito `NON_RAGGIUNGIBILE` riportato correttamente |
| Conversione completa di `vercel-labs/agent-skills@web-design-guidelines` (commit `5a37a6329fbad3666c3207392a6a7c0110e92efb`) | Verdetto convertibile con adattamenti (B02, B04, D06); 30 controlli su 30 superati dopo il completamento dei testi; pacchetto accettato dallo strumento di validazione della skill `skill-creator` |
| Stessa conversione prima del completamento dei testi | `NON_CONFORME` per segnaposto residui (P19) |
| Alterazione di un file di origine nel pacchetto | `NON_CONFORME` per P13 |
| Acquisizione da archivio zip locale del repository | Riuscita |
| Skill sintetica ostile (esecuzione diretta da rete, formula di manipolazione, lettura di chiave privata, carattere invisibile, eseguibile ELF, collegamento simbolico, `SKILL.md` annidato, nome e descrizione non ammessi) | Verdetto `DA_VALUTARE` con otto rilievi CRITICO; `prepara` rifiutata senza motivazione |
| `SKILL.md` privo di istruzioni | Verdetto `NON_CONVERTIBILE`; `prepara` rifiutata |
| Cartella senza `SKILL.md` | Esito `NESSUNA_SKILL` |

La conversione di prova non fa parte della consegna.

## Limiti e assunzioni

1. **Rete dell'ambiente Cowork del committente.** Il 2026-12-06 l'ambiente di esecuzione Cowork del computer del committente respingeva le richieste a `skills.sh`, `github.com` e `registry.npmjs.org` (codice 403 dal filtro di rete). In queste condizioni, in quell'ambiente: lo script di preparazione non può installare la riga di comando `skills`; la ricerca funziona soltanto con gli strumenti di navigazione o di ricerca web della sessione; l'acquisizione richiede un archivio zip scaricato dall'utente. La verifica di convertibilità e la conversione, che non usano la rete, restano eseguibili. La situazione cambia se gli host vengono consentiti nelle impostazioni di rete dell'account. Nelle sessioni cloud, come quella del collaudo, GitHub e npm erano raggiungibili e skills.sh no.
2. **Ricerca non provata contro il servizio reale.** L'interrogazione di skills.sh è stata scritta sul codice sorgente della riga di comando al commit di origine e provata soltanto contro un indice simulato. Se il servizio risponde in forma diversa, il sottocomando `cerca` va corretto.
3. **Nessuna prova in una sessione Cowork reale.** Non sono stati provati l'attivazione della skill, l'esecuzione degli script nell'ambiente Cowork (dove la cartella collegata non si è montata e Python è alla versione 3.10.12) e il caricamento dello zip nell'applicazione. Per Python è stata verificata soltanto la compatibilità sintattica con la versione 3.9. Lo script di preparazione non è stato provato su macOS.
4. **Controlli meccanici.** I controlli prima della conversione riconoscono formule ricorrenti con espressioni regolari: possono segnalare passi innocui e non vedere dipendenze o passi ostili scritti in modo insolito. Il verdetto definitivo dipende dalla lettura integrale della skill da parte di Claude, che resta un giudizio e può sbagliare.
5. **Controlli dopo la conversione.** Accertano forma, integrità e completezza del pacchetto, non che la skill convertita funzioni: occorre una prova d'uso dopo il caricamento. La qualità dei testi di adattamento, scritti da Claude a ogni conversione, non è verificata dallo strumento, che controlla soltanto che ogni rilievo abbia una sezione e che non restino segnaposto.
6. **Licenze.** Il riconoscimento copre le licenze più diffuse e si basa su frasi caratteristiche; non costituisce consulenza legale. La valutazione della liceità di riproduzione e modifica resta a carico dell'utente.
7. **Un solo collaudo reale.** La conversione è stata provata per intero su una sola skill reale, di due file e priva di script. Skill con molti file, script, binari o dipendenze non sono state convertite in prova.
8. **Soglia di dimensione.** La soglia di 20 MB è una prudenza dello strumento; il limite effettivo del caricamento nell'applicazione non è stato accertato.
9. **Fotografia dell'origine.** La skill riproduce il repository al commit del 2026-12-04; il progetto è in sviluppo attivo e la riga di comando installata dallo script, sempre all'ultima versione, può divergere dalla documentazione inclusa.
10. **Codice di terzi.** Node.js e il pacchetto `skills` sono scaricati ed eseguiti senza conferma preventiva, per istruzione del committente. Tutele: sole fonti ufficiali, SHA-256 verificato per Node.js, verifica di integrità di npm, script di installazione delle dipendenze disattivati, nessun privilegio di amministratore, cartella privata. Il codice delle skill esaminate non viene mai eseguito.
11. **Telemetria.** Per impostazione dello script la telemetria della riga di comando è disattivata; secondo la documentazione di origine ciò disattiva anche le richieste di verifica di sicurezza a skills.sh.

## Deroghe alle regole operative del committente

| Regola | Deroga | Motivo |
|---|---|---|
| R3.5, denominazione `NN_titolo-snake-case` | I file conservano i nomi richiesti dal formato delle skill e dall'opera di origine | Il formato impone `SKILL.md`; rinominare i file di origine romperebbe i riferimenti interni |
| R4.3, fine riga CRLF | Tutti i file usano LF | I file riprodotti devono restare identici agli originali; gli script sono destinati a un ambiente Linux |
| R3.4, hash nell'intestazione | L'intestazione rinvia a `MANIFEST.md` | Un file non può contenere il proprio hash; i file riprodotti non ricevono intestazioni aggiunte |
| R1 e R2, BRIEF e PLAN con conferma preventiva; R0, ENVIRONMENT | Non prodotti | Lavoro eseguito su richiesta diretta, secondo l'impostazione già adottata per le skill `cli-anything`, `rea` e `craft-anything` |
| R3.3, meta-file DIFF, REVIEW e CHANGELOG | Non prodotti come file separati | Prima versione; i punti deboli sono nella sezione "Limiti e assunzioni" |
| R2.2 e R9.6, conferma prima di installare | La skill installa e aggiorna il codice occorrente senza conferma | Istruzione del committente del 2026-12-04: la skill deve automatizzare tutto ciò che occorre quando l'ambiente ne è privo o non è aggiornato |

## Verifica di integrità

Dalla cartella `find-skills/`, in PowerShell:

```powershell
Get-ChildItem -Recurse -File | Where-Object Name -ne 'MANIFEST.md' | Get-FileHash -Algorithm SHA256
```

oppure, in una shell Linux:

```bash
find . -type f ! -name MANIFEST.md | sort | xargs sha256sum
```

I valori ottenuti devono coincidere con quelli riportati in `MANIFEST.md`.
