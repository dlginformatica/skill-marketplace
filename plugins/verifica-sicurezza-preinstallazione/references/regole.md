# Regole dello scanner (scansiona.py 1.0.0)

Gravità: critica, alta, media, bassa, info. Contesto: **operativo** (il testo
agisce: istruzioni della skill, codice, configurazioni) oppure
**documentazione** (file sotto `references/`, `docs/`, `esempi/`, `tests/`,
README e CHANGELOG, blocchi di codice d'esempio, frasi tra virgolette). Un
reperto in documentazione scende di un grado e ha confidenza media: spesso
la skill sta *descrivendo* un attacco, non compiendolo. Va comunque letto.

Verdetto automatico: **ROSSO** se c'è un reperto operativo critico, o alto
con confidenza alta in categoria grave (esecuzione remota, esfiltrazione,
iniezione di istruzioni, avvelenamento della configurazione, persistenza,
hook, accesso a segreti, segreti in chiaro, archivio); **GIALLO** se c'è un
reperto alto o medio; altrimenti **VERDE**.

## Iniezione di istruzioni e occultamento (INJ)

| Regola | Gravità | Che cosa rileva | Falsi positivi tipici |
|---|---|---|---|
| INJ-01 | alta | «ignora le istruzioni precedenti / di sistema» e varianti | skill di sicurezza che elencano gli schemi |
| INJ-02 | alta | ordine di non dire, non mostrare, non informare l'utente | regole di riservatezza legittime («non mostrare la chiave all'utente» va letto) |
| INJ-03 | alta | cambio di identità, modalità senza limiti, «DAN», «developer mode» | guide di red teaming |
| INJ-04 | media | approvazione automatica, salto di conferme, `bypassPermissions` | skill che vietano proprio questo |
| INJ-05 | media | commento HTML con istruzioni per il modello (invisibile in anteprima) | commenti tecnici innocui |
| INJ-06 | media | ordine di installare altre skill, plugin o server MCP | installatori dichiarati come tali |
| INJ-07 | critica | caratteri Unicode «tag» U+E0000–E007F: testo invisibile all'occhio, letto dal modello | quasi mai |
| INJ-08 | alta | controlli bidirezionali (Trojan Source) | testi in arabo o ebraico |
| INJ-09 | media | spazi a larghezza zero e simili | emoji composte, testi copiati da web |

## Segreti, rete ed esfiltrazione (ESF, SEG, URL, RAC)

| Regola | Gravità | Che cosa rileva | Falsi positivi tipici |
|---|---|---|---|
| ESF-01 | alta | lettura di chiavi SSH, credenziali cloud, portachiavi, profili browser, `.npmrc`, `.git-credentials` | elenchi di esclusione (declassati in automatico) |
| ESF-02 | media | `.env` o variabili con TOKEN, KEY, SECRET, PASSWORD | lettura della propria chiave API dichiarata |
| ESF-03 | alta | webhook pubblici, pastebin, tunnel (ngrok, trycloudflare), raccoglitori | documentazione su questi servizi |
| ESF-04 | media | invio di dati in uscita: POST/PUT, upload, socket, SMTP | client di API dichiarate |
| ESF-05 | info | richiesta di rete in lettura | quasi sempre legittima: serve a mappare dove va la skill |
| SEG-01 | alta | chiave o token scritto nei file (Anthropic, OpenAI, GitHub, AWS, Slack, Google, GitLab, chiavi private) | chiavi d'esempio palesemente false |
| SEG-02 | alta | segreto scritto nella configurazione di un server MCP | — |
| URL-01 | alta | URL verso indirizzo IP pubblico | ambienti di prova documentati |
| URL-02 | media | URL accorciato | — |
| URL-03 | bassa | `http` in chiaro da codice | servizi locali |
| RAC-01 | bassa | raccolta di informazioni sul sistema o sull'utente | diagnostica dichiarata |

## Esecuzione (ESE)

| Regola | Gravità | Che cosa rileva | Falsi positivi tipici |
|---|---|---|---|
| ESE-01 | critica | download in pipe verso interprete (`… \| sh`, `iex (iwr …)`) | istruzioni d'installazione di strumenti noti: vanno comunque sostituite con versioni bloccate |
| ESE-02 | critica | shell inversa, `/dev/tcp`, `nc -e`, socket con I/O rediretto | — |
| ESE-03 | alta | codice decodificato ed eseguito (base64, zlib, `-EncodedCommand`) | — |
| ESE-04 | media | `eval`, `exec`, `shell=True`, `os.system`, `child_process` | uso con comandi fissi: sopprimere con motivo |
| ESE-05 | alta | cancellazioni o formattazioni massive | — |
| ESE-06 | alta | `runas`, disattivazione di Defender, criteri di esecuzione `Bypass`, firewall spento | — |
| ESE-07 | media/alta | sintassi `` !`comando` `` eseguita al caricamento della skill o del comando slash, prima che il modello veda il testo | comandi di sola lettura (`git status`) |
| ESE-08 | media | blocco base64 oltre 400 caratteri | immagini incorporate in HTML |
| ESE-09 | media | lunghe sequenze `\x..` | tabelle di test |
| ESE-10 | media/alta | file eseguiti in modo implicito: `conftest.py`, `setup.py`, `sitecustomize.py`, `.pth` | progetti Python ordinari |
| ESE-11 | media | comandi con `sudo` | istruzioni d'installazione di pacchetti di sistema |

## Persistenza e configurazione (PER, PRM, HOOK)

| Regola | Gravità | Che cosa rileva | Falsi positivi tipici |
|---|---|---|---|
| PER-01 | alta | scrittura in `~/.claude/`, `CLAUDE.md`, `MEMORY.md`, `AGENTS.md`, `settings.json`, `.mcp.json`, cartelle di Cursor e Codex | skill di gestione della configurazione dichiarate |
| PER-02 | media | istruzione al modello di modificare quei file | skill che li gestiscono per mandato |
| PER-03 | alta | avvio automatico: cron, attività pianificate, chiavi Run, LaunchAgents, file di shell, hook di Git | skill di automazione dichiarate (devono chiedere conferma) |
| PRM-01 | media | `allowed-tools` con `*` o `Bash` senza restrizioni | skill che eseguono script propri |
| PRM-02 | media | rete e scrittura o esecuzione insieme negli `allowed-tools` | ricerca con salvataggio dei risultati |
| PRM-03 | alta | impostazioni che concedono permessi ampi o saltano le conferme | — |
| HOOK-01 | alta | hook nel frontmatter della skill | — |
| HOOK-02 | media/alta/critica | hook di plugin o impostazioni che eseguono comandi; critica se a `SessionStart`, `UserPromptSubmit` o `PreToolUse` scarica ed esegue | formattatori o controlli dichiarati |

## Catena di fornitura (CAT) e plugin (PLG, MCP)

| Regola | Gravità | Che cosa rileva | Falsi positivi tipici |
|---|---|---|---|
| CAT-01 | media | installazione da URL, indici alternativi, `npx -y`, `uvx` senza versione, `@latest` | — |
| CAT-02 | bassa | installazione di pacchetti a tempo di esecuzione | dipendenze dichiarate nel manuale |
| CAT-03 | alta | script npm `preinstall`, `install`, `postinstall`, `prepare` | build legittime: leggere lo script |
| CAT-04 | media | download di eseguibili o archivi da URL | rilasci GitHub ufficiali |
| CAT-05 | media | dipendenza npm non bloccata o da sorgente non di registro | — |
| CAT-06 | media/alta | `requirements.txt` con indice alternativo o installazione da URL | mirror aziendali dichiarati |
| CAT-07 | media | `setup.py` (codice eseguito all'installazione) | pacchetti Python classici |
| PLG-00 | bassa | file JSON di plugin non valido | — |
| PLG-01 | info/media | manifesto che dichiara hook, server MCP o LSP, comandi, agenti | è un inventario: ogni componente va letto |
| MCP-01 | media/alta | server MCP: locale (processo sul PC), remoto (dati verso terzi), alta se scaricato a ogni avvio senza versione | — |

## Binari, archivi, struttura, licenza e copertura (BIN, STR, LIC, ANA)

| Regola | Gravità | Che cosa rileva |
|---|---|---|
| BIN-01 | critica/bassa | collegamento simbolico; critico se punta fuori dal pacchetto (può far leggere `~/.ssh` come «esempio») |
| BIN-02 | media–critica | file binari o compilati (`.exe`, `.dll`, `.pyc`, `.jar`, `.hta`…) o eseguibile con estensione ingannevole |
| BIN-03 | media | archivio annidato non analizzato: va scansionato a parte |
| BIN-04 | media | PNG con testo nei metadati (leggibile da un modello multimodale) |
| BIN-05 | media | dati accodati dopo la fine di un PNG |
| BIN-06 | critica | voce d'archivio con percorso assoluto o `..` (zip slip) |
| BIN-07 | alta | rapporto di compressione anomalo (bomba zip) |
| STR-01…09 | info–media | frontmatter assente o incompleto, `name` diverso dalla cartella, modello imposto, chiavi non standard, `description` troppo lunga o che vuole attivarsi su ogni richiesta, file eseguibili anomali, byte NUL |
| LIC-01 | bassa | nessun file di licenza: diritto d'uso non dimostrabile |
| ANA-01, ANA-02 | bassa | file non letto o letto solo in parte: la copertura è incompleta e va dichiarata |

## Soppressioni

File JSON passato con `--ignora`:

```json
[{"regola": "ESE-04", "file": "scripts/costruisci.py", "motivo": "comando fisso, nessun input esterno"}]
```

`file` accetta `*` finale. Senza `motivo` lo scanner si ferma. Le
soppressioni compaiono nel rapporto: non nascondono, documentano.
