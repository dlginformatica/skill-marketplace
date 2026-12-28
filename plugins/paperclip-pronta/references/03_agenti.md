# 03. Agenti e assunzioni

## Prima di assumere

- Serve davvero un altro agente? Parti da uno, al massimo da tre. Ogni agente in più aggiunge costi e passaggi.
- Guarda chi c'è: `cli -- agent list`, `cli -- org get`.
- Leggi le impostazioni ammesse da questa versione nel pannello o in `/llms/agent-configuration/claude_local.txt` del server.
- Mostra all'utente la scheda completa prima di inviarla: nome, ruolo, responsabile, cartella, modello, budget, istruzioni.

## Assumere

Contenuto da passare a `--payload-json`:

```json
{
  "name": "Ada",
  "role": "ceo",
  "title": "Direttrice",
  "capabilities": "Pianifica e delega",
  "adapterType": "claude_local",
  "adapterConfig": {"cwd": "/percorso/cartella-dedicata"},
  "instructionsBundle": {"files": {"AGENTS.md": "Sei Ada, dirigi l'azienda. ..."}},
  "runtimeConfig": {"heartbeat": {"enabled": false, "wakeOnDemand": true}},
  "budgetMonthlyCents": 1000
}
```

`cli --confermato -- agent hire --json --payload-json '...'`

- Usa `agent hire`, non `agent create`: solo il primo passa dall'approvazione. Se l'approvazione è attiva la risposta contiene `approval` e lo stato è `pending_approval`.
- `reportsTo` è l'identificativo del responsabile; si omette per chi sta in cima.
- Le istruzioni vanno in `instructionsBundle`. Non usare `systemPrompt` né `promptTemplate` dentro `adapterConfig`, anche se il testo d'origine lo mostra.

**Attenzione all'esecutore.** Nella prova fatta il 28 dicembre 2026, `claude_local` è stato trasformato in `paperclip_runner` con modello `claude-opus-5-5` e permessi `approve-all`. Per tenere l'adattatore scritto aggiungi `--runner legacy`; per scegliere il modello scrivi `"model"`. Rileggi sempre il risultato con `cli -- agent configuration ID` e riferisci esecutore, modello e permessi effettivi.

## Istruzioni di un buon agente

Poche righe: chi è, da chi riceve il lavoro, che cosa consegna, a chi lo passa, che cosa non deve fare, quando fermarsi e chiedere. Niente manuali generici. Esempi inglesi di ruoli in `origine/agenti/ruoli/`, controllo finale in `origine/agenti/draft-review-checklist.md`.

## Accesso al modello

L'agente usa l'accesso di Claude Code o Codex già presente sul computer, oppure una chiave salvata dall'utente nel pannello. Senza, l'esecuzione risulta `failed` e l'attività può restare `in_progress`: metti in pausa l'agente e riportala in `backlog`. Non trattare tu la chiave.

## Farlo lavorare e fermarlo

| Azione | Comando (tutti con `--confermato`) |
|---|---|
| Farlo lavorare | `issue update PRO-1 --assignee-agent-id ID --status todo` |
| Risvegliarlo su un'attività già sua | `agent wake NOME`; con l'esecutore `paperclip_runner` senza attività risponde `task_required` e non parte |
| Mettere in pausa | `agent pause ID` |
| Riprendere | `agent resume ID` |
| Cambiare impostazioni | `agent update ID --payload-json '...'` |
| Cambiare istruzioni | `agent instructions-file:put ID` (leggi l'aiuto) |
| Licenziare, senza ritorno | `agent terminate ID` |

Prima di modificare rileggi la configurazione corrente. Ogni modifica si può consultare con `cli -- agent config-revisions ID`. Dopo un risveglio guarda `cli -- run list` e `cli -- run log ID`.

## Skill per gli agenti

`cli -- skills browse` elenca il catalogo di Paperclip; `skills inspect NOME` mostra il contenuto; `skills install NOME` la aggiunge alla libreria, senza assegnarla; `skills agent sync` la assegna. Prima di installare leggi il testo e la colonna `trust`: `scripts_executables` significa che contiene programmi. Non assegnare `complain` né `suggestion-box`.

Testo d'origine: `origine/agenti/assumere.md`.
