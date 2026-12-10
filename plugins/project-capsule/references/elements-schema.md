# Schema di elements.json (conversazione integrale)

Riferimento dell'elenco strutturato degli elementi della conversazione usato
dal modo MIGRAZIONE MODELLO. Lo compila Claude in sessione (gli script non
vedono la conversazione); il protocollo di rigenerazione lo usa come registro
di copertura: ogni voce deve avere un esito nelle due fasi.

## Struttura

File JSON: oggetto con metadati e lista `elements`.

```
{
  "schema": "project-capsule-elements/1.0",
  "project_name": "nome del progetto",
  "captured_utc": "2026-06-10T08:00:00Z",
  "source_model": "modello d'origine",
  "element_count": 42,
  "elements": [ ... ]
}
```

## Voce di elemento

| Campo | Tipo | Significato |
| --- | --- | --- |
| `seq` | int | Numero progressivo nell'ordine della conversazione. |
| `role` | string | `user` / `assistant` / `system`. |
| `type` | string | `message` / `decision` / `instruction` / `derogation` / `deliverable` / `tool_action` / `open_question`. |
| `summary` | string | Sintesi fedele e specifica dell'elemento. |
| `content` | string? | Contenuto integrale o estratto essenziale, quando la sintesi non basta (sempre per decisioni e istruzioni). |
| `refs` | string[]? | Percorsi relativi dei file toccati o prodotti dall'elemento. |
| `outcome` | string? | Esito noto nella conversazione d'origine (es. consegnato, superato, annullato). |

## Regole di compilazione

La lista copre ogni passaggio della conversazione, nell'ordine: nessun salto
dichiarato come tale. Le decisioni riportano il razionale; le istruzioni
dell'utente sono testuali o quasi; ogni deliverable elenca i file in `refs`;
le questioni aperte chiudono la lista con il loro stato. La fedelta' di
questo file e' il punto di fiducia della migrazione: il protocollo di
rigenerazione impone al modello nuovo di riscontrare ogni `seq` (FASE 1) e di
dare un esito a ogni `deliverable` e `open_question` (FASE 2).

## Collocazione nella capsula

Il file viaggia come componente `conversation/elementi`
(`components/conversation/elementi/elements.json` nel bundle), accanto a
`conversation/trascrizione` (la trascrizione integrale in Markdown). Entrambi
sono hashati nel manifest come ogni altro componente.
