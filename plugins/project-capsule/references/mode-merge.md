# Modo MERGE

Obiettivo: fondere da due a tre progetti — o capsule .zip, e quindi anche
conversazioni migrate — in un progetto unico che condivide base documentale,
allegati, conoscenza e produzione. La destinazione (nome e percorso) la
sceglie l'utente; le sorgenti restano intatte di default.

## Passo 1 — Raccogli sorgenti e destinazione

Chiedi all'utente: le 2-3 sorgenti (cartelle o capsule; l'ordine conta per la
strategia `priority`), il percorso e nome del progetto unito, e se al termine
le sorgenti vanno conservate (default) o eliminate. L'eliminazione e' sempre
preceduta dalla sigillatura di ogni sorgente in una capsula in
`merge-archive\` dentro il progetto unito: dichiaralo.

## Passo 2 — Prova a secco

```
python merge.py --source "<S1>" --source "<S2>" [--source "<S3>"] \
  --target "<DESTINAZIONE>" --plan-out merge-conflicts.json
```

Nessuna scrittura. Ottieni il MERGE_PLAN (voci senza conflitto, conflitti,
ambiguita') e il file macchina dei conflitti
(`references/merge-resolutions-schema.md` documenta entrambi i formati).

## Passo 3 — Media i conflitti con l'utente

Per ogni conflitto (stesso percorso, contenuto diverso) presenta le varianti
con le differenze sostanziali (sorgente, dimensione, data, e se utile il
contenuto). Raggruppa i conflitti simili. Per ciascuno l'utente decide:
`take` (vince una sorgente), `keep-all` (tutte le varianti, rinominate con
l'etichetta di sorgente), `skip`. I conflitti marcati `governance` (CLAUDE.md,
BRIEF.md, ...) trattali sempre uno a uno: dopo il merge sara' tuo compito
proporre la sintesi del governo unificato. Presenta anche le ambiguita':
collisioni di sole maiuscole/minuscole (pericolose su Windows), file non
incorporati nelle capsule (non fondibili), contenuti duplicati sotto percorsi
diversi. Scrivi le decisioni in `merge-resolutions.json` (schema
`project-capsule-merge-resolutions/1.0`). In alternativa, se l'utente
preferisce una regola automatica: `--strategy newest` o `--strategy priority`.

## Passo 4 — Applica

```
python merge.py --source ... --target "<DEST>" --resolve merge-resolutions.json \
  --apply [--delete-sources]
```

Con strategia `manual`, conflitti non coperti → exit 1 senza alcuna
scrittura. A buon fine la destinazione contiene il progetto unito,
`MERGE_REPORT.md`, `merge-provenance.json` (ogni file con hash, sorgenti e
risoluzione) e `merge-conflicts.json`; le conversazioni delle sorgenti
convivono integre in `components/conversation/<etichetta>/`; gli artefatti di
provenienza in `merge-archive/provenance/<etichetta>/`. `--delete-sources`
elimina le sorgenti solo dopo averle archiviate in capsule verificate;
chiedi sempre conferma esplicita prima di usarlo.

## Passo 5 — Unifica la conoscenza (compito tuo)

Il merge dei file e' dello script; l'unificazione intellettuale e' tua:
proponi all'utente il governo unificato (un solo CLAUDE.md/BRIEF a partire
dalle varianti), consolida la conoscenza delle conversazioni per sorgente in
una sintesi unica, valuta i duplicati segnalati. Chiudi con il quality gate.
