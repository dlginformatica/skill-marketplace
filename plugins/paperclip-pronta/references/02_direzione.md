# 02. Dirigere l'azienda dalla chat

Gli esempi omettono `python scripts/paperclip.py`. `AZIENDA` è l'identificativo dato da `stato`. Con una sola azienda lo script lo imposta da sé; con più aziende aggiungi `-C AZIENDA`.

## Inizio di ogni conversazione

```
stato
cli -- dashboard get
cli -- approval list
cli -- issue list --status blocked
```

Riferisci: agenti attivi e in pausa, attività aperte e bloccate, spesa del mese, approvazioni in attesa. Se manca un'azienda, proponi di crearla.

## Primo avvio di un'azienda

1. Chiedi nome, missione in una frase, budget mensile, cartella di lavoro. Non inventare il budget.
2. `avvia --azienda "Nome"` oppure, per una seconda azienda, `cli --confermato -- company create --payload-json '{"name":"Nome","description":"Missione"}'`.
3. Rendi obbligatoria l'approvazione delle assunzioni, che per impostazione predefinita è spenta:
   `cli --confermato -- company update AZIENDA --payload-json '{"requireBoardApprovalForNewAgents":true}'`
4. Imposta il budget, in centesimi di dollaro (5000 = 50 dollari):
   `cli --confermato -- budget policy:upsert --payload-json '{"scopeType":"company","scopeId":"AZIENDA","windowKind":"calendar_month_utc","amount":5000}'`
5. Scrivi l'obiettivo: `cli -- goal create --title "..." --level company --status active`.
6. Assumi il primo agente (capitolo 03). Il testo d'origine suggerisce di approvare da soli questa assunzione e di risvegliare subito l'agente: qui si chiede.

Per Windows le virgolette del JSON cambiano secondo la shell: è più sicuro lanciare il comando da un breve script Python con `subprocess.run([...])` e `json.dumps`.

## Approvazioni

`cli -- approval get ID` mostra che cosa si approva. Presenta richiedente, effetto e costo, poi agisci solo sulla scelta dell'utente:

```
cli --confermato -- approval approve ID --decision-note "Motivo"
cli --confermato -- approval reject ID --decision-note "Motivo"
cli --confermato -- approval request-revision ID --decision-note "Che cosa cambiare"
```

Con più approvazioni, elencale numerate e raccogli una decisione per ciascuna. Approvare un'assunzione rende l'agente operativo.

## Costi

`cli -- cost summary`, `cost by-agent`, `cost by-project`, `budget overview`.

- Avviso all'80 per cento, arresto al 100. L'arresto mette in pausa e chiede di fermarsi al lavoro in corso; la spesa può superare di poco il limite.
- I consumi in abbonamento valgono zero dollari. Se `eventCount` cresce e la spesa resta a zero, spiegalo.
- `unpricedEventCount` maggiore di zero: ci sono usi senza prezzo certo, quindi il totale è parziale.
- Il mese è quello UTC. La fattura vera è quella del fornitore.

## Registro delle decisioni

Per ritrovare il filo tra conversazioni, crea un'attività non assegnata «Registro delle decisioni» e tienine il testo nel documento `decision-log`:

```
cli -- issue create --title "Registro delle decisioni" --status backlog
cli -- issue document:get ID decision-log
cli -- issue document:put ID decision-log --title "Registro" --body "..." --base-revision-id REVISIONE
```

Rileggi sempre il documento prima di riscriverlo e conserva le voci precedenti. Annota assunzioni, budget, approvazioni, scelte strategiche.

## Dove trovare le cose nel pannello

Ricerca rapida con Ctrl+K (Cmd+K su Mac). Indirizzi: `/PREFISSO/dashboard`, `/PREFISSO/issues/PRO-1`, `/PREFISSO/approvals/ID`, `/PREFISSO/agents/NOME`. Tu non puoi premere tasti nel browser dell'utente: descrivi i passi.

## Cancellare

`company delete` elimina l'azienda e richiede anche `--yes --confirm PREFISSO`. Proponi prima `company export`, poi mostra che cosa si perde.

Testo d'origine: `origine/direzione.md`.
