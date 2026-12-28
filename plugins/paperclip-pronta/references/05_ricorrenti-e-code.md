# 05. Attività ricorrenti, code, archivi

## Attività ricorrenti (routine)

Creala in pausa, controllala, attivala dopo il sì:

```
cli --confermato -- routine create --payload-json '{"title":"Riepilogo del lunedì","description":"...","assigneeAgentId":"ID","status":"paused"}'
cli --confermato -- routine trigger:create ROUTINE --payload-json '{"kind":"schedule","cronExpression":"0 9 * * 1","timezone":"Europe/Rome"}'
cli --confermato -- routine update ROUTINE --payload-json '{"status":"active"}'
```

- Senza `timezone` l'orario è UTC.
- Se il computer o il server sono spenti, l'esecuzione saltata non viene recuperata (impostazione predefinita `skip_missed`).
- Se la precedente è ancora in corso, le nuove si uniscono (`coalesce_if_active`).
- Prima di attivare calcola con l'utente quante volte al mese partirà e quanto può costare.
- Controllo: `cli -- routine list`, `cli -- routine runs ROUTINE`.

## Code di lavoro

Un canale (`tasks create canale "testo"`) è una fila di attività non assegnate da cui più lavoratori prelevano. Serve quando lavorano agenti intercambiabili o programmi esterni; per poche attività basta l'assegnazione.

| Scopo | Comando |
|---|---|
| Vedere canali e attività | `channels list`, `tasks list CANALE` |
| Aggiungere una voce | `tasks create CANALE "..."` |
| Prelevare | `tasks claim --ready CANALE` |
| Passare di mano | `tasks handoff ID --channel ALTRO` |
| Chiudere, bloccare | `tasks complete ID`, `tasks block ID` |

`channels` senza altro mostra invece le versioni pubblicate di Paperclip: usa `channels list`. `tasks run ... -- comando` esegue un programma a ripetizione: mostralo per intero prima del sì. Nel testo d'origine il comando è abbreviato `pc`.

## Archivi di dati (records)

Tabelle con colonne tipizzate, collegate alle attività: contatti, candidati, concorrenti. `cli -- records list ARCHIVIO` legge; creazione e modifica richiedono il sì (`records db --help`, `records upsert --help`). Le pagine del pannello compaiono solo attivando la funzione sperimentale Record Databases. Questa parte non è stata collaudata in questa versione della skill. Evita dati personali non necessari.

Testo d'origine: `origine/code/code.md`, ricette complete in `origine/code/esempi.md`.
