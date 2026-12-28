# 04. Attività, piani, risultati

## Stati

`backlog` (in attesa, non parte), `todo` (pronta), `in_progress`, `in_review`, `blocked`, `done`, `cancelled`.

## Creare

```
cli -- project create --name "Sito"
cli -- issue create --title "Scrivere la pagina iniziale" --description "..." --priority high --status backlog
```

Senza assegnatario l'attività non avvia nessuno e passa senza conferma. **Assegnare risveglia subito l'agente**, anche con i risvegli a orario spenti, quindi richiede il sì:

`cli --confermato -- issue update PRO-1 --assignee-agent-id ID --status todo`

Una buona descrizione contiene risultato atteso, materiali, vincoli, criterio per dire che è finita. L'agente non vede questa conversazione.

## Da un piano alle attività

1. Scrivi il piano nel documento `plan` dell'attività principale: `cli -- issue document:put PRO-1 plan --title "Piano" --body "..."`.
2. Fallo approvare all'utente.
3. Dividi solo dove serve un altro responsabile, un lavoro davvero parallelo, un prerequisito o una revisione indipendente. Le fasi di un piano non sono di per sé attività.
4. Collega le attività figlie con `--parent-id`. Il rapporto padre-figlio non impone un ordine: le dipendenze si dichiarano con `tasks deps add` (leggi l'aiuto).
5. Crea tutto in `backlog`, mostra l'elenco, poi assegna dopo il sì.

## Seguire il lavoro

```
cli -- issue get PRO-1
cli -- issue comments PRO-1
cli -- issue documents PRO-1
cli -- issue work-products PRO-1
cli -- issue runs PRO-1
```

Leggi il risultato vero prima di dire che è pronto. `done` è una dichiarazione dell'agente, non una verifica.

`issue comment` può risvegliare l'agente: richiede il sì. Se un'attività è ferma controlla, nell'ordine: approvazioni in attesa, agente in pausa o in errore, budget esaurito, blocco dichiarato nei commenti, risvegli spenti.

## Smistare un arretrato

Per ogni attività non assegnata proponi priorità, responsabile, chiarimenti mancanti, doppioni. Presenta la tabella e applica solo le righe approvate.

Testo d'origine: `origine/piani-in-attivita.md`.
