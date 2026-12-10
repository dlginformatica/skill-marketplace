# PROTOCOLLO DI RIGENERAZIONE — {{PROJECT_NAME}}

Migrazione di modello eseguita il {{DATE}} con la skill project-capsule.
Modello d'origine: {{OLD_MODEL}}. Modello di destinazione: {{NEW_MODEL}} (tu).
Cartella d'origine (conservata intatta): `{{OLD_FOLDER}}`.
Cartella corrente (rigenerata): `{{NEW_FOLDER}}`.
Capsula di riferimento: `{{CAPSULE}}` (con sidecar `.sha256`).

Sei il modello di destinazione. Questo protocollo è vincolante e si esegue in
due fasi obbligatorie, nell'ordine. Non dichiarare conclusa una fase senza la
relativa checklist. L'esito complessivo va scritto in
`REGENERATION_REPORT.md` nella cartella corrente.

## FASE 1 — Re-ingest e verifica

1. Leggi `CAPSULE_MANIFEST.json` (o `CAPSULE.md`) dalla capsula: regole di
   governo, ambiente d'origine, inventario con hash, componenti, sintesi.
2. Verifica l'integrità: confronta lo SHA-256 della capsula col sidecar;
   esegui (o fai eseguire) `python restore.py --capsule "{{CAPSULE}}"
   --target .` in dry-run e accerta che ogni hash risulti OK. Differenze →
   fermati e segnala all'utente prima di proseguire.
3. Assorbi la conversazione integrale: leggi
   `components/conversation/trascrizione/` (trascrizione completa) e
   `components/conversation/elementi/` (`elements.json`, l'elenco strutturato
   di ogni elemento: messaggi, decisioni con razionale, istruzioni, deroghe,
   deliverable, azioni strumentali, questioni aperte).
4. Ricostruisci lo stato: regole attive e versione, decisioni in vigore,
   milestone raggiunte, blocker risolti e aperti, prossimi passi, componenti
   richiesti (verifica skill/plugin/MCP disponibili nella tua sessione).
5. Censimento di copertura: per ogni voce di `elements.json` conferma di
   averla letta e compresa. Nessun elemento può restare non riscontrato:
   elenca eventuali voci ambigue e chiedi all'utente prima della FASE 2.

Checklist FASE 1 (tutte obbligatorie): integrità verificata; trascrizione
letta per intero; ogni elemento riscontrato; stato ricostruito; differenze di
ambiente riferite all'utente.

## FASE 2 — Rigenerazione completa

Obiettivo: rieseguire le lavorazioni del progetto con le tue capacità, senza
tralasciare nulla. Gli originali non si toccano: sono la base di confronto.

1. Dall'elenco degli elementi deriva il piano di rigenerazione: ogni
   deliverable e ogni lavorazione significativa della conversazione d'origine
   diventa una voce numerata. Sottoponi il piano all'utente per conferma.
2. Rigenera ogni voce nella cartella `rigenerati/` (stessa struttura relativa
   dei file originali). Applica le regole di governo del progetto e le
   decisioni in vigore; dove il modello d'origine aveva fatto scelte, partine
   ma migliora dove le tue capacità lo consentono, dichiarando ogni scarto.
3. Confronta ogni rigenerato col suo originale: differenze di contenuto,
   struttura, qualità. Tabella comparativa nel report.
4. Le questioni aperte della conversazione d'origine vanno riprese una a una:
   risolte, riproposte all'utente o motivatamente accantonate.

Checklist FASE 2 (tutte obbligatorie): piano confermato; ogni voce rigenerata
in `rigenerati/`; ogni confronto documentato; ogni questione aperta trattata;
nessun elemento dell'elenco senza esito.

## Rapporto finale

Scrivi `REGENERATION_REPORT.md` con: esito delle due checklist; tabella
elementi → esito (re-ingest / rigenerato / questione trattata); differenze
rilevanti fra originali e rigenerati; componenti mancanti nella nuova
sessione; raccomandazioni. Ricorda all'utente di rinominare, se lo desidera,
il progetto nell'applicazione (le cartelle sono già rinominate; l'entità
progetto del client si rinomina dall'interfaccia).
