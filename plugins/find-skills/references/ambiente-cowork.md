# Adattamenti all'ambiente Cowork

| Campo | Valore |
|---|---|
| Titolo | Adattamenti della skill `find-skills` all'ambiente Cowork |
| Versione | 1.1.0 |
| Data | 2026-12-07 (prima edizione 2026-12-06) |
| Autori | Adattamento Cowork redatto con Claude per DLG |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

Questo documento dice in che cosa l'ambiente Cowork differisce da quello presupposto da `FIND-SKILLS.md` e come si procede di conseguenza. Il testo di origine non è modificato: dove diverge da quanto scritto qui, sulle questioni di ambiente prevale questo documento.

## 1. Che cosa presuppone l'origine e che cosa offre Cowork

| Presupposto di `FIND-SKILLS.md` | Situazione in Cowork | Come si procede |
|---|---|---|
| Un terminale con Node.js 22.20 o successivo e `npx` | L'ambiente di esecuzione è una macchina Linux senza privilegi di amministratore; la presenza e la versione di Node.js non sono garantite | `scripts/find-skills-bootstrap.sh` verifica, installa e aggiorna Node.js e il pacchetto `skills` in una cartella privata, senza conferme |
| Accesso libero a skills.sh, GitHub e npm | La rete dell'ambiente passa da un filtro che ammette soltanto gli host consentiti dall'account | Sezioni 2 e 3 |
| Installazione con `npx skills add PACCHETTO -g -y` | Il comando copia la skill nelle cartelle degli agenti da riga di comando (per esempio `.claude/skills`), che l'applicazione Cowork non legge; inoltre l'ambiente di esecuzione non è permanente | La skill si installa caricando uno zip dall'applicazione: fasi 2, 3 e 4 di `SKILL.md` |
| Ricerca interattiva con `npx skills find` senza argomenti | Non c'è terminale interattivo | Usare sempre la forma con i termini di ricerca |
| `npx skills init` per creare una skill nuova | Crea un modello in una cartella di progetto di codice | Proporre gli strumenti di creazione delle skill disponibili nella sessione |
| Aggiornamento con `npx skills update` | Non si applica alle skill caricate come zip | Per aggiornare una skill convertita si ripete la conversione e si carica il nuovo zip, come indica `references/procedura-conversione.md`, sezione 8 |

Il passo 6 di `FIND-SKILLS.md` ("Offer to Install") in Cowork diventa: offrire la verifica di convertibilità e la conversione. Non eseguire `skills add` nell'ambiente di Cowork per installare una skill: l'effetto sull'applicazione non è accertato e l'operazione scriverebbe codice di terzi senza i controlli di questa skill.

## 2. Ricerca quando skills.sh non è raggiungibile

Constatazione del 2026-12-06: sia nell'ambiente cloud in cui la skill è stata collaudata, sia nell'ambiente di esecuzione Cowork del computer del committente, le richieste a `skills.sh` sono state respinte dal filtro di rete con codice 403. La situazione dipende dalle impostazioni di rete dell'account e può cambiare.

In questo caso:

1. `converti_skill.py cerca` stampa `ESITO=NON_RAGGIUNGIBILE`. Non interpretare l'esito come assenza di skill. Il comando `skills find` di origine, invece, in questa situazione stampa "No skills found": il suo esito negativo non è attendibile se `NET_SKILLS_SH=blocked`.
2. Usa gli strumenti di navigazione della sessione (browser dell'applicazione o estensione del browser dell'utente) sulla pagina https://skills.sh/, con la casella di ricerca della classifica; le schede delle skill hanno indirizzo `https://skills.sh/PROPRIETARIO/REPOSITORY/NOME` e riportano installazioni e verifiche di sicurezza.
3. In mancanza di strumenti di navigazione, usa la ricerca web della sessione con il nome del compito e la parola `skills.sh`, oppure cerca direttamente su GitHub i repository di skill citati in `FIND-SKILLS.md`.
4. Se nessuna via è disponibile, dillo all'utente e chiedigli di indicare il repository o di consentire l'host `skills.sh` nelle impostazioni di rete del proprio account.

La variabile d'ambiente `SKILLS_API_URL`, letta sia dalla riga di comando di origine sia da `converti_skill.py cerca`, permette di indicare un indirizzo diverso per l'indice.

## 3. Acquisizione quando GitHub non è raggiungibile

`converti_skill.py preleva PROPRIETARIO/REPOSITORY@NOME` usa `git clone`. Se `NET_GITHUB=blocked`, il comando fallisce con un messaggio di clonazione non riuscita. In tal caso:

1. Chiedi all'utente di scaricare l'archivio zip del repository dalla pagina GitHub (comando "Download ZIP" del pulsante "Code") in una cartella collegata alla sessione, oppure di consentire l'host `github.com` nelle impostazioni di rete.
2. Esegui `preleva` sull'archivio locale, indicando l'indirizzo di provenienza perché resti registrato:

```bash
python3 "$SKILL_DIR/scripts/converti_skill.py" preleva /percorso/dell/archivio.zip --skill NOME \
  --url-origine https://github.com/PROPRIETARIO/REPOSITORY --lavoro "$LAVORO"
```

L'estrazione non segue collegamenti simbolici, rifiuta i percorsi che escono dalla cartella di destinazione e registra le voci non estratte. Con un archivio locale il commit di origine non è accertabile dallo strumento: se l'utente lo conosce, passalo con `--commit-origine`; altrimenti in `NOTICE.md` resta scritto "non accertato".

`preleva` accetta anche una cartella locale, utile quando l'utente ha già la skill sul proprio computer.

## 4. Cartelle

- La cartella della skill è di sola lettura: non scrivere al suo interno e non usarla come cartella di lavoro.
- La cartella di lavoro (`--lavoro`) va creata in uno spazio scrivibile dell'ambiente, per esempio `$HOME/find-skills-lavoro/NOME`. Contiene la quarantena (`repo/`, `origine/`), i rapporti, il pacchetto e la consegna. Non è permanente: ciò che l'utente deve ricevere va copiato nella sua cartella.
- La consegna va copiata in una cartella collegata del computer dell'utente, in una sottocartella `NOME/v.1.0/`. Se nessuna cartella è collegata, consegna i file con gli strumenti della sessione e dichiaralo.
- La cartella privata dello script di preparazione è `${XDG_DATA_HOME:-$HOME/.local/share}/find-skills-cowork`, modificabile con `--home` o con la variabile `FIND_SKILLS_COWORK_HOME`.

## 5. Che cosa si fa senza conferma e che cosa no

Senza conferma, per istruzione permanente del committente: installazione e aggiornamento di Node.js e del pacchetto `skills` nella cartella privata; interrogazione dell'indice; acquisizione della skill in quarantena; controlli; conversione; confezionamento.

Con decisione dell'utente: la scelta della skill da convertire fra più candidate; la prosecuzione quando la licenza è assente; la scelta del nome quando quello di origine è già usato da una skill installata; la prosecuzione in presenza di indizi di contenuto ostile, che di regola comporta di non convertire.

Mai: esecuzione di codice della skill esaminata; installazione di skill o modifica di configurazioni sul computer dell'utente; scrittura di credenziali in un file.

## 6. Telemetria

La riga di comando `skills` invia dati d'uso anonimi a skills.sh, compresi i termini di ricerca. Il file `env.sh` generato dallo script di preparazione imposta `DISABLE_TELEMETRY=1`, per il principio di minimizzazione. Secondo la documentazione di origine (`references/originale/docs/troubleshooting.md`) la stessa variabile disattiva anche le richieste di verifica di sicurezza a skills.sh; le verifiche restano consultabili sulla scheda della skill. L'opzione `--telemetry` dello script lascia la telemetria attiva. Il sottocomando `cerca` di `converti_skill.py` invia a skills.sh soltanto i termini di ricerca.

## 7. Dati dell'ambiente accertati e non accertati

| Dato | Stato | Fonte |
|---|---|---|
| Requisito di Node.js del pacchetto `skills` 1.10.1: 22.20.0 o successivo | Verificato | Campo `engines` di `package.json` al commit di origine |
| API di ricerca: `GET https://skills.sh/api/search?q=TERMINI[&owner=PROPRIETARIO]`, risposta con elenco `skills` di voci `id`, `name`, `installs`, `source` | Verificato sul codice sorgente; non provato contro il servizio | `src/sources/search.ts` al commit di origine |
| L'ambiente di esecuzione Cowork del committente dispone di python3 3.10, git, node, npm, curl, unzip | Verificato il 2026-12-06 | Comandi eseguiti nell'ambiente |
| Lo stesso ambiente non raggiunge skills.sh, github.com e registry.npmjs.org | Verificato il 2026-12-06; dipende dalle impostazioni dell'account | Comandi eseguiti nell'ambiente |
| L'applicazione Cowork carica le skill installate con `skills add` | Non accertato | Nessuna prova eseguita |
| Posizione del comando di caricamento delle skill nell'applicazione | Non accertata: dipende dalla versione | Nessuna |

---

IDENTITÀ: find-skills v1.1.0 — codice 512D48 — gate 2026-12-07
