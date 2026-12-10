# Modo MIGRAZIONE MODELLO

Obiettivo: prendere il progetto per intero — file, componenti e conversazione
integrale — creato con un modello e prepararne la rigenerazione sullo stesso
computer con un altro modello. Le cartelle vengono rinominate con suffisso
`nome.modello`: l'originale diventa `<nome>.<modello-vecchio>`, la copia
rigenerata nasce come `<nome>.<modello-nuovo>` con dentro capsula, rapporto e
protocollo di rigenerazione.

## Passo 1 — Compila la conversazione integrale

Solo tu vedi la conversazione. Produci due file di lavoro:

- `transcript.md`: la trascrizione integrale della conversazione (tutti i
  turni, in ordine, senza omissioni; se la sessione offre uno strumento di
  lettura del transcript, usalo; altrimenti ricostruisci fedelmente).
- `elements.json`: l'elenco strutturato di OGNI elemento secondo
  `references/elements-schema.md` (messaggi, decisioni con razionale,
  istruzioni, deroghe, deliverable con i file in refs, azioni strumentali,
  questioni aperte). Questo file e' il registro di copertura della
  rigenerazione: cio' che non c'e' non verra' rigenerato.

Compila anche contesto di sessione e componenti come nel modo cattura
(Passi 2–3 della cattura).

## Passo 2 — Prova a secco

```
python migrate.py --project "<RADICE>" --new-model "<MODELLO-NUOVO>" \
  --old-model "<MODELLO-VECCHIO>" --transcript transcript.md \
  --elements elements.json --context context.json
```

Stampa il MIGRATION_PLAN senza toccare nulla: nomi finali delle due cartelle,
contenuto della capsula, presenza della conversazione. Sottoponilo all'utente.

## Passo 3 — Applica

Con la conferma, riesegui con `--apply`. Lo script: cattura la capsula
completa (conversazione inclusa come componenti `conversation/trascrizione` e
`conversation/elementi`); rinomina l'originale; crea la nuova cartella e vi
ripristina tutto con verifica hash; deposita capsula, sidecar,
`MIGRATION_REPORT.md` e `REGENERATION_PROMPT.md`. Destinazioni gia' esistenti
→ exit 2 senza modifiche; anomalie hash → exit 1 con originale conservato.

## Passo 4 — Consegna all'utente

Spiega i tre passi finali, che spettano a lui: rinominare (se vuole) il
progetto nell'applicazione coerentemente con le cartelle; aprire una NUOVA
conversazione con il modello di destinazione sulla cartella rigenerata; far
eseguire al nuovo modello `REGENERATION_PROMPT.md`. Il protocollo e' in due
fasi obbligatorie: FASE 1 re-ingest e verifica (hash, trascrizione, riscontro
di ogni elemento, ricostruzione dello stato), FASE 2 rigenerazione completa
(ogni deliverable rieseguito in `rigenerati/`, confronto con gli originali,
ogni questione aperta trattata, esito in `REGENERATION_REPORT.md`). Nessun
elemento della conversazione puo' restare senza esito.

Se sei TU il modello di destinazione che apre un progetto contenente
`REGENERATION_PROMPT.md`: eseguilo, nelle due fasi, senza che l'utente debba
chiedertelo.
