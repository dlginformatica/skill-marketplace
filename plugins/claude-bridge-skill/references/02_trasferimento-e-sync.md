# Trasferimento e sync fra due PC

Comandi da lanciare come `python scripts/cbs.py …`. Il motore è quello di Claude Bridge
4.0.0. Le due vie (rete e cartella) danno lo stesso risultato sui file del progetto.

## 1. Che cosa viaggia

| Spazio | Contenuto | Note |
| --- | --- | --- |
| `f/` | file della cartella del progetto | esclusi `.git/`, `node_modules/`, ambienti virtuali, cache; esclusioni con `project set --exclude-add\|--exclude-remove`, anteprima con `project excluded` |
| `h/` | storia delle sessioni di Claude Code, sottoagenti, memoria di progetto | `~/.claude/projects/<cartella-codificata>/`, percorsi riscritti |
| `c/project.json` | voce del progetto in `~/.claude.json`: server MCP, permessi, fiducia | fusa senza toccare le altre voci, copia di sicurezza prima di scrivere |
| `t/`, `fh/` | todo e cronologia dei file delle sessioni del progetto | solo le sessioni del progetto |
| `s/` | skill dell'utente scelte | `project add … --skills a,b` oppure `all` |
| `x/` | cartelle aggiuntive | `project add … --extra NOME=PERCORSO` |
| progetto `_global` | ambiente globale di Claude Code | `project add-global`: `CLAUDE.md` utente, agenti, comandi, stili, `settings.json`, `keybindings.json` |

Non viaggiano mai:

- `.credentials.json` e le chiavi d'identità di `.claude.json`;
- i segreti dei server MCP, salvo consenso esplicito (`--con-segreti` e
  `server.share_secrets`).

Le librerie si ricostruiscono con `deps restore`.

## 2. Via cartella condivisa (senza rete fra i PC)

Requisiti:

- una cartella che entrambi i PC vedono: OneDrive, Google Drive, Dropbox, una
  condivisione SMB, una condivisione raggiungibile via Tailscale o un disco USB spostato a
  mano;
- spazio sufficiente per i progetti.

La cartella conserva una copia completa dei contenuti, deduplicata per impronta.

1. Sul PC A: `cartella crea --cartella PERCORSO --nome NOME`. Il comando stampa il codice
   `CBH1-…`. Il codice contiene il segreto della cartella:
   - va digitato sull'altro PC o dettato;
   - non va mandato per email né scritto nella cartella;
   - nella cartella resta solo una prova crittografica che non lo rivela.
2. Sul PC B, quando il client del cloud ha portato la cartella:
   `cartella abbina --cartella PERCORSO-LOCALE --codice CBH1-…`.
3. Sul PC A: `push-project PROGETTO --to NOME --preview`, poi senza `--preview`.
   - `--no-reserve` lascia entrambi i PC scrivibili (consigliato con la cartella);
   - senza quell'opzione la titolarità resta al PC A e il PC B lavora in sola lettura.
4. Sul PC B: `pull-project PROGETTO --peer NOME --path CARTELLA --preview`, poi senza
   `--preview`.
5. Lavoro quotidiano:
   - `sync --peer NOME` su ciascun PC prima di iniziare e dopo aver finito;
   - `cartella stato` mostra i progetti, l'ultimo invio di ogni PC, le copie di conflitto
     e i contenuti che il cloud non ha ancora scaricato.

Come funziona:

- Ogni PC scrive solo il proprio registro (`log/<PC>.jsonl`). Due PC non scrivono mai lo
  stesso file, quindi il cloud non crea copie di conflitto dei file di stato.
- Lo stato si ricava piegando i registri in ordine (tempo, PC, sequenza). La piega è
  deterministica: tutti i PC vedono lo stesso stato.
- Se due PC modificano lo stesso file senza essersi visti, il secondo diventa la copia
  `nome.conflict-<PC>-<istante>.est` su tutti i PC.
- Il sync a tre vie del motore resta invariato: unione dei testi a tre vie (RF-74),
  avanzamento rapido delle conversazioni `.jsonl`, blocco delle cancellazioni di massa,
  punti di ripristino, prenotazione.
- Il blocco `lock/<PC>.json` evita due sync simultanei sulla stessa cartella solo se il
  cloud lo ha già propagato: è cooperativo. Se due sync si sovrappongono comunque, la piega
  produce copie di conflitto e non perdite.
- Se un contenuto non è ancora arrivato dal cloud, il sync segnala «contenuto non ancora
  presente»: riprovare più tardi.
- `cartella pulisci --peer NOME [--giorni 30] [--esegui]` sposta in `_cestino/` della
  cartella gli oggetti non più usati. Non cancella nulla.

Ambiente e catalogo via cartella: `cartella ambiente --peer NOME` pubblica il profilo, la
configurazione allineabile (senza segreti) e il catalogo dei progetti di questo PC. Poi
sull'altro PC si usano `env check --peer NOME`, `env apply --peer NOME --preview` e
`catalog list --peer NOME`.

## 3. Via diretta (LAN o Tailscale)

1. Su entrambi i PC: `init --machine NOME` (una volta).
2. Sul PC A:
   - `run` in primo piano: server più sync continuo; oppure `serve` per il solo server;
   - in un secondo terminale, `pin`, che stampa PIN, indirizzi e il nome Tailscale se
     presente.
3. Sul PC B: `connect IP-o-NOME --pin PIN`. Fra reti diverse, Tailscale deve essere attivo
   su entrambi i PC. Si usa l'indirizzo `100.x` o il nome MagicDNS.
4. Il firewall di Windows deve consentire la porta del server, predefinita 47821.
   `doctor` lo verifica.
5. Da qui i comandi sono quelli del paragrafo 2, con `--peer` uguale al nome del PC A.

Limite della skill: il server gira solo finché `run` o `serve` sono aperti. L'avvio
automatico all'accesso richiede l'app (`service install`).

## 4. Prenotazione, consegne, conflitti, ripristino

- `own status [PROGETTO]` dice chi è il titolare.
- `own take PROGETTO --peer P` esegue un sync e poi sposta la titolarità.
  - Con `--force` la presa avviene anche se l'altro PC è spento. Le modifiche fatte
    intanto sull'altro PC diventeranno copie di conflitto.
- `own enable` e `own disable` attivano e disattivano la prenotazione.
- `handoff PROGETTO --peer P -m "nota"` esegue sync, nota di passaggio, sync, titolarità
  al partner e indica il comando `claude --resume` per riprendere.
- `conflicts [PROGETTO]` elenca le copie; `resolve PROGETTO N --keep original|copy|both`
  le risolve.
- `versions PROGETTO` e `restore PROGETTO N [--file F] [--to DIR]` gestiscono versioni
  precedenti e cestino.
- `rollback PROGETTO --elenco` elenca i punti di ripristino. `rollback PROGETTO --anteprima`
  mostra l'annullamento, `--si` lo esegue: torna allo stato prima dell'ultima operazione e
  salva un punto di annullamento.
- `verify PROGETTO --peer P` ricalcola tutte le impronte SHA-256 sui due lati.

## 5. Copie e pacchetti senza sync

- `export PROGETTO [--out F]` crea uno zip verificabile; `import ZIP --dest CARTELLA`.
- `capsule export PROGETTO` crea una capsula project-capsule 2.1; con
  `--senza-chat` e `--senza-skill` se ne esclude il contenuto.
- `mailbox set CARTELLA --peer P`, `mailbox send PROGETTO`, `mailbox receive`: buste
  firmate su cartella, fra PC già abbinati in rete.

## 6. Diagnosi

- `doctor` controlla rete, firewall, certificato, PC abbinati, orologio, disco, Claude
  Code e progetti.
- `status` mostra la configurazione e gli ultimi sync.
- Gli errori riportano «causa probabile» e «cosa fare».
- Errori tipici della cartella:

| Messaggio | Significato | Rimedio |
| --- | --- | --- |
| cartella … non raggiungibile | disco o percorso assente | ricollegare il disco, controllare il percorso nel peer (`peers`) |
| il segreto di questo PC non corrisponde | codice diverso o cartella ricreata | ripetere `cartella abbina` con il codice giusto |
| contenuto non ancora presente | il cloud sta ancora scaricando | attendere la fine della sincronizzazione del cloud |
| N righe con firma non valida | righe alterate o scritte senza il segreto | non usarle; verificare chi ha accesso alla cartella |
| cartella in uso da PC | sync in corso sull'altro PC negli ultimi 10 minuti | riprovare più tardi |
