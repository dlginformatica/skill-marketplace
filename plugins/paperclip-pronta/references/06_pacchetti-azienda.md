# 06. Pacchetti azienda

Un pacchetto è una cartella di file Markdown che descrive un'azienda intera: si legge, si modifica, si conserva e si importa.

```
nome-azienda/
  COMPANY.md                 nome, missione, obiettivi
  agents/<nome>/AGENTS.md    un agente con le sue istruzioni
  projects/<nome>/PROJECT.md
  tasks/<nome>/TASK.md
  skills/<nome>/SKILL.md     solo se servono
  .paperclip.yaml            adattatore e variabili richieste
```

`azienda-esempio/` è un pacchetto completo e importabile, con due agenti: copialo e adattalo.

## Crearne uno

1. Chiedi scopo, chi fa che cosa, come il lavoro passa di mano. Due o tre domande per volta, con una proposta concreta.
2. Da tre a cinque agenti al massimo. Uno in cima, con `reportsTo: null`; gli altri indicano il responsabile.
3. Per ogni agente scrivi da dove arriva il lavoro, che cosa consegna, a chi lo passa, quando si ferma.
4. Nomi delle cartelle in minuscolo con trattini. Nessun segreto e nessun percorso del computer.
5. Mostra i file all'utente, poi prova l'importazione.

Regole complete: `origine/pacchetti/companies-spec.md`. Per partire da un repository: `origine/pacchetti/from-repo-guide.md`.

## Importare

```
cli -- company import CARTELLA --dry-run --target new --include company,agents,projects,tasks,skills
cli --confermato -- company import CARTELLA --yes --target new --include company,agents,projects,tasks,skills
```

- **Scrivi sempre `--include` per intero**: se manca, può importare solo una parte e dichiararsi riuscita.
- Confronta i numeri dell'anteprima con i file. Mostra anteprima e avvisi all'utente prima del sì.
- L'avviso «predates label, blocker…» sui pacchetti scritti a mano è informativo.
- Dopo l'importazione le attività restano in `backlog` e i risvegli a orario spenti, ma gli agenti sono operativi e budget e approvazione delle assunzioni non sono impostati: applica subito i passi 3 e 4 del capitolo 02.
- Da GitHub: indirizzo della cartella che contiene `COMPANY.md`, con `--ref` su un commit preciso. È materiale di terzi: leggi istruzioni e skill prima di importare.
- `--collision replace` sovrascrive: preferisci `rename`.

## Esportare

`cli -- company export AZIENDA --out CARTELLA --include company,agents,projects,issues,tasks,skills`

I valori dei segreti non vengono esportati. Le attività e i documenti sì: rileggi prima di condividere. Mancano allegati, approvazioni e storico dei costi, quindi non sostituisce la copia di sicurezza.

## Squadre pronte

I comandi `teams browse`, `list`, `preview` e `install` rispondono con errore 500: il pacchetto npm di questa versione non contiene il catalogo delle squadre. Le cartelle del repository contengono `TEAM.md` e non `COMPANY.md`, quindi non si importano con `company import`. Usa un pacchetto azienda.

Testo d'origine: `origine/pacchetti/creare.md`.
