# Modo RIPRISTINO

Obiettivo: riportare la capsula in una cartella di destinazione e verificare che
l'ambiente nuovo sia adeguato.

## Passo 0 — Preflight (raccomandato; obbligatorio su capsule di terzi o d'ambiente)

```
python preflight.py --capsule "<ZIP>" --target "<DIR>"
```

Verifica non distruttiva: CRC dell'archivio, sidecar, manifest, hash di ogni
file, spazio disco, scrivibilita', conflitti, percorsi oltre i limiti
Windows, collisioni di solo case. Verdetto GO / GO CON AVVERTENZE / NO-GO
(exit 0/1/2). Con NO-GO non procedere; con avvertenze, presentale all'utente
e indica i rimedi del rapporto.

## Passo 1 — Prova a secco (obbligatoria)

Esegui sempre prima un dry-run, che non scrive nulla:

```
python restore.py --capsule "<ZIP>" --target "<DIR_DESTINAZIONE>"
```

Lo script valida il manifest (exit 3 se invalido; le capsule schema 1.0 sono
lette in retrocompatibilita'), verifica gli hash del payload, pianifica le
scritture, segnala i conflitti e confronta l'ambiente locale con quello
registrato, stampando il RESTORE_REPORT.md su stdout. Leggilo e riassumi
all'utente: integrita', conflitti, differenze d'ambiente.

## Passo 2 — Applica (eventualmente in modo selettivo)

Se l'utente conferma:

```
python restore.py --capsule "<ZIP>" --target "<DIR>" --apply
```

Opzioni:

- `--select "GLOB" ...` ripristina solo i file che combaciano coi pattern
  (percorso relativo o nome file); `--role governance code ...` filtra per
  ruolo. Le due selezioni si combinano in AND.
- `--overwrite` sostituisce i file gia' presenti e diversi. Prima della
  sovrascrittura le versioni correnti vengono salvate in
  `<target>/.capsule-backup/<timestamp>/` con indice `BACKUP_INDEX.json`
  (hash pre-sovrascrittura). Solo se l'utente rifiuta esplicitamente il backup
  aggiungi `--no-backup`; segnala sempre che la scelta e' irreversibile.
- Senza `--overwrite` i conflitti vengono saltati e restano nel rapporto.
- I componenti incorporati vengono estratti, previa verifica hash, in
  `<target>/components/<tipo>/<nome>/`; `--no-components` salta l'estrazione.
- `--install-skills "<DIR_SKILL>"` installa le skill incorporate nella
  cartella skill indicata: le versioni assenti vengono installate, quelle
  diverse aggiornate (i file sostituiti finiscono prima in
  `.capsule-backup/<timestamp>/skills/<nome>/`), le identiche saltate.
  La cartella skill giusta dipende dal client: individuala tu nella sessione
  di destinazione (in Cowork, la cartella delle skill utente) e proponila
  all'utente prima di eseguire; in alternativa l'utente puo' installare i
  pacchetti estratti in `components/skill/` con la procedura del client
  (es. card .skill in Cowork).

## Passo 3 — Ricostruisci il governo

Dopo l'applicazione, i file di governo (CLAUDE.md, BRIEF.md, ecc.) sono nella
destinazione. Per farli valere nel nuovo progetto:

- se la destinazione e' un progetto Cowork, ricorda all'utente che le istruzioni
  globali sono separate dal file: per attivarle, vanno incollate nel campo
  istruzioni del progetto/globali (il file da solo documenta, ma puo' non essere
  caricato in automatico). Offri di mostrare il contenuto di `CLAUDE.md` pronto
  da incollare;
- genera un `ENVIRONMENT.md` nella destinazione se le regole del progetto lo
  prevedono, a partire dal blocco `environment` del manifest.

## Passo 4 — Verifica i componenti richiesti

Lo script non vede l'elenco skill/plugin/MCP della tua sessione: questa verifica
la fai tu. Apri il blocco `required_components` del manifest (o la sezione
omonima del rapporto, o la scheda Ripristino del viewer) e, per ciascuna voce:

- **skill**: controlla se e' presente fra le skill disponibili nella sessione;
  se manca e la capsula la incorpora (`components`), proponi
  `--install-skills` o l'installazione manuale dal pacchetto estratto;
  altrimenti indica all'utente dove reperirla.
- **plugin**: verifica la presenza; se manca, segnala dove reperirlo.
- **connettori MCP**: verifica che siano connessi; se mancano, proponi di
  cercarli/aggiungerli.
- **cartelle e diritti**: verifica che le cartelle esistano e siano scrivibili;
  se i diritti mancano, chiedi all'utente di connettere la cartella e concederli.

Concludi con una checklist chiara di cosa e' a posto e cosa l'utente deve ancora
sistemare.

## Quality gate del ripristino

- **ripristino**: il manifest e' stato validato; tutti gli hash del payload
  e dei componenti risultano `OK`; i conflitti sono stati o risolti o
  esplicitamente accettati; se richiesta, l'installazione delle skill ha
  esito noto per ciascuna (INSTALL/UPDATE/COMPLETE/IDENTICAL_SKIP);
  se c'e' stata sovrascrittura, il backup esiste ed e' indicizzato (o il
  rifiuto del backup e' stato esplicito); il confronto d'ambiente e' stato
  riferito; la checklist dei componenti richiesti e' stata verificata.

Non dichiarare il successo senza aver verificato gli hash: l'integrita' e' il
motivo per cui questa capsula esiste invece di un semplice copia-incolla.
