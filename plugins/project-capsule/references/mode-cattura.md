# Modo CATTURA
IDENTITÀ: project-capsule v2.19.0 — codice F5393E — gate 2026-12-07

Obiettivo: produrre il bundle .zip secondo il template di naming (default
`PROJECT_CAPSULE_<nome>_<timestamp>.zip`).

## Passo 1 — Scegli o costruisci la configurazione

Se l'utente non esprime esigenze particolari, proponi un profilo secondo lo
scopo dichiarato (trasporto completo → `backup-completo`; migrazione regole →
`solo-governo`; capsula leggera → `trasporto-leggero`). Se servono esclusioni,
soglie o naming specifici, costruisci il `capsule.config.json` (configuratore o
elicitazione) e validalo.

## Passo 2 — Raccogli i componenti usati dal progetto

Ricostruisci dalla sessione (e chiedendo all'utente cio' che non vedi) l'elenco
dei componenti da incorporare:

- **skill**: per ogni skill usata dal progetto, individua la cartella della
  skill (preferibile: al ripristino e' installabile file per file) o il file
  `.skill`. In Cowork le skill di sessione vivono nei percorsi indicati in
  `<available_skills>`; verifica che il percorso esista prima di dichiararlo.
- **attachment**: i file caricati in chat (cartella uploads della sessione) che
  il progetto ha effettivamente usato.
- **document**: documenti rilevanti che vivono fuori dalla radice del progetto.
- **tool**: script o utility locali richiamati dal progetto.

Scrivi l'elenco nel campo `components` della config oppure in un JSON a parte
da passare con `--components`. Non dichiarare componenti che non esistono sul
filesystem: un percorso inesistente produce un avviso e una voce
`missing_at_capture` nel manifest. Server MCP e plugin vanno invece in
`required_components` del contesto (Passo 3): non sono incorporabili.

## Passo 3 — Raccogli il contesto di sessione

Copia `assets/context-template.json` in un file di lavoro e compilalo con cio'
che sai della sessione corrente. In particolare:

- `client`, `model`: identifica client e modello attuali.
- `rules_version`, `classification`, `derogations`: leggi le regole di governo
  attive (es. la versione delle istruzioni globali) e le eventuali deroghe.
- `session_mcp_connectors`: elenca i connettori MCP attivi che vedi disponibili.
- `session_skills_loaded`: elenca le skill caricate/disponibili rilevanti.
- `session_plugins`: elenca i plugin attivi.
- `conversation_synthesis`: questo e' il valore aggiunto umano. Ricostruisci dai
  messaggi le decisioni con il loro razionale, i blocker risolti, le milestone,
  i prossimi passi e le domande aperte. Sii specifico e conciso.
- `required_components`: elenca cosa servira' nel nuovo ambiente perche' il
  progetto funzioni — quali skill, plugin, connettori e cartelle (con i diritti).

Compila solo cio' che e' reale; lascia vuoti gli elenchi che non si applicano.
Non inventare connettori o skill non presenti. Le chiavi `_doc*` del template
sono documentazione: puoi lasciarle, gli script le ignorano.

## Passo 4 — Esegui la cattura

```
python capture.py \
  --project "<RADICE_PROGETTO>" \
  --out "<CARTELLA_OUTPUT>" \
  --config "<capsule.config.json>" \
  --context "<context.json>" \
  --components "<components.json>" \
  --name "<nome simbolico>"
```

(`--components` e' alternativo o aggiuntivo al campo `components` della
config: le voci si sommano.)

In alternativa al file config: `--profile backup-completo` (o altro profilo).
Le scorciatoie v1 restano valide: `--embed all|governance|none` equivale ai
profili `backup-completo`/`solo-governo`/`inventario`; `--max-embed-mb N`
applica la soglia a tutti i ruoli; `--no-viewer` esclude il viewer.

Lo script stampa su stdout il percorso del bundle e su stderr lo SHA-256 dello
zip, salvato anche nel sidecar `<bundle>.zip.sha256`. Verifica che il file
esista e riporta all'utente nome, dimensione, numero di file catturati e hash.

## Passo 5 — Presenta

Mostra all'utente il bundle .zip. Riporta il riepilogo dei componenti
incorporati (tipo, nome, file, eventuali voci mancanti alla cattura).
Ricordagli che dentro c'e' `CAPSULE_VIEWER.html`: estratto e aperto nel
browser, mostra inventario filtrabile, componenti, ambiente, sintesi e
checklist di ripristino, tutto offline. Se utile, mostra `CAPSULE.md` come
anteprima testuale.

## Quality gate della cattura

- **cattura**: il .zip esiste, contiene `CAPSULE_MANIFEST.json`, `CAPSULE.md`,
  `RESTORE_GUIDE.md` e (salvo esclusione) `CAPSULE_VIEWER.html`; il numero di
  file e gli hash sono coerenti con il progetto; lo SHA-256 del bundle e' stato
  riportato all'utente; il contesto di sessione e' stato compilato per quanto
  noto; la configurazione usata e' registrata nel manifest (`config_used`);
  i componenti dichiarati risultano incorporati (o le voci mancanti alla
  cattura sono state riferite all'utente).

Non dichiarare il successo senza aver verificato gli hash: l'integrita' e' il
motivo per cui questa capsula esiste invece di un semplice copia-incolla.
