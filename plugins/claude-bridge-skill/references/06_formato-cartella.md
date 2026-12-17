# Formato della cartella condivisa `cbridge-hub/1`

Realizzazione: `scripts/cbs_cartella.py`. Il formato è della skill, non dell'app Claude
Bridge: l'app 4.0.0 non legge questa cartella. Lo legge la skill su ogni PC, e la skill
usa gli stessi dati e la stessa configurazione dell'app (`~/.claude-bridge`).

## 1. Struttura

```
<cartella>/claude-bridge-hub/
    hub.json                          {"format","name","created","by","check"}
    LEGGIMI.txt
    progetti/<nome>/progetto.json     componenti, ambito, tipo, dirname (firmato)
    progetti/<nome>/log/<PC>.jsonl    registro delle operazioni del PC (righe firmate)
    progetti/<nome>/objects/ab/<sha>  contenuti in forma canonica, per impronta SHA-256
    progetti/<nome>/lock/<PC>.json    blocco cooperativo, scadenza 600 s (firmato)
    ambiente/<PC>.json                profilo e configurazione allineabile (firmato)
    catalogo/<PC>.json                progetti Claude del PC (firmato)
    _cestino/<istante>/…              oggetti spostati da `cartella pulisci`
```

## 2. Righe del registro

Ogni riga è un oggetto JSON firmato: `sig = HMAC-SHA256(segreto, JSON canonico senza sig)`.

| op | Campi | Effetto nella piega |
| --- | --- | --- |
| `put` | `k` chiave, `h` impronta, `s` dimensione, `m` mtime, `x` impronta attesa | applicata se lo stato corrente è `x` (o già `h`); altrimenti il contenuto va in `k.conflict-<PC>-<istante>.est` |
| `del` | `k`, `x` | applicata se lo stato è `x`; altrimenti ignorata e il contenuto resta |
| `own` | `owner`, `epoch` | vince l'epoca più alta |

Campi comuni:

- `by`: il PC;
- `seq`: numero progressivo del PC;
- `t`: istante.

L'ordine della piega è (t, by, seq). Le righe duplicate, per esempio nelle copie
«PC (1).jsonl» create dal cloud, si riconoscono da (by, seq).

## 3. Proprietà

- **Un solo scrittore per file.** Ogni PC scrive solo il proprio registro, il proprio
  blocco e i propri file d'ambiente e catalogo. Gli oggetti hanno il nome dell'impronta,
  quindi due PC che scrivono lo stesso oggetto scrivono lo stesso contenuto.
- **Determinismo.** Con gli stessi registri, ogni PC ricava lo stesso stato.
- **Compare-and-swap.** Prima di scrivere, il PC rilegge i registri. Se lo stato non è
  quello atteso, il motore riceve `Conflict` e salta l'elemento, che riprende al giro
  successivo. La stessa regola vale nella piega per le scritture concorrenti che nessuno
  dei due PC poteva vedere.
- **Contenuti incompleti.** Se un oggetto citato nei registri non è ancora arrivato dal
  cloud, il sync lo segnala e riprova al giro successivo.
- **Peer nella configurazione.** La voce è
  `peers.<nome> = {url: "cartella:<radice>", secret, machine, via: "cartella", projects: "*"}`.
  `install_hooks()` fa sì che il motore usi `FolderRemote` per questi peer al posto del
  client HTTP. Il ritrovamento automatico dell'indirizzo è disattivato.

## 4. Manutenzione

- `cartella stato` mostra, per ogni progetto:
  - l'ultimo invio di ogni PC;
  - il titolare;
  - le copie di conflitto;
  - le righe con firma non valida;
  - gli oggetti mancanti.
- `cartella pulisci --peer NOME --giorni 30` mostra gli oggetti non più usati.
  `--esegui` li sposta nel cestino della cartella. Il cestino si svuota a mano, dopo aver
  controllato.
- Per ricominciare da capo:
  - creare una nuova cartella con `cartella crea`;
  - abbinare di nuovo i PC;
  - rimuovere il vecchio peer con `peers --remove NOME`.

  Non cancellare a mano i registri.
