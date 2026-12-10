# 12 — Calendario, coda e SLA della firma

## Scopo

Dare un tempo al contenuto senza togliere la firma all'umano. Il calendario tiene la coda dei contenuti pronti, propone lo slot (`calendar.slots`), misura il tempo di attesa della firma contro `calendar.human_signature_sla_hours` e conta il dosaggio per finestra. Non pubblica: `calendar.auto_publish` è costante `false` e nessuno script della skill sa connettersi a un canale.

## Ingresso

Contenuti in stato `reviewed` con verdetto `approve_ready` (in attesa di firma) o `approved` (firmati, da collocare).

## Il file della coda

`calendar.queue_file` (default `calendar/queue.jsonl`), una riga per rendering:

```json
{"content_id": "…", "channel": "linkedin_personal", "state": "awaiting_signature", "ready_at": "2026-09-11T09:10",
 "signed_at": null, "proposed_slot": "2026-09-14T08:30", "cta_kind": "tool", "pillar": "strategic_debt",
 "dosage_window": "2026-W38", "notes": ""}
```

Stati: `awaiting_signature` → `approved` → `scheduled` (slot confermato dal firmatario) → `published` (data comunicata dal firmatario) oppure `returned` (rimandato con verdetto) / `dropped`.

## Procedura (con `scripts/queue.py`, che scrive e legge `calendar.queue_file`)

1. **Ingresso in coda** quando un rendering è «pronto»: `queue.py <cfg> enqueue contents/<id>/ <canale>` fissa `ready_at`, aggiorna lo `status` del contratto a `awaiting_signature`, propone il primo slot libero del canale da `calendar.slots` (settimanali o mensili) non prima di `ready_at` + SLA del canale (il firmatario ha tutto lo SLA per decidere; senza slot configurati lo dice in `warnings`) e verifica il dosaggio della finestra (quota per tipo di CTA e tetto totale: se esauriti, lo dice in `warnings` e la decisione torna a 06). Prima di decidere una CTA, 06 può chiedere `queue.py <cfg> dosage <canale> <kind>` (exit 1 = quota esaurita). Distanza fra contenuti dello stesso pillar: regola editoriale, da controllare con `queue.py <cfg> week`.
2. **Attesa della firma**: a ogni sessione `queue.py <cfg> status` elenca i contenuti in `awaiting_signature` con le ore trascorse, quelli oltre lo SLA e gli agganci scaduti; oltre lo SLA, segnalalo in testa al riepilogo senza forzare nulla. Un contenuto con aggancio all'attualità che supera la finestra `intake.freshness_days.news` in coda viene segnalato come «aggancio scaduto»: torna a 01 per un nuovo «perché ora» o si scarta.
3. **Dopo la firma**: `queue.py <cfg> sign <id> <canale>` → `approved` (ogni transizione aggiorna anche lo `status` nel `contract.yaml` del contenuto); `queue.py <cfg> schedule <id> <canale> <slot>` quando il firmatario conferma o cambia lo slot → `scheduled`. Rimandato: `queue.py <cfg> return <id> <canale> <verdetto>`; scartato: `drop`.
4. **Pubblicazione**: è un atto del firmatario fuori dal sistema; quando la comunica, `queue.py <cfg> publish <id> <canale> <data>` e `memory.py <cfg> publish <id> <canale> <data>` (08).
5. **Vista settimanale**: `queue.py <cfg> week` produce la finestra corrente (slot, canale, contenuto, pillar, CTA, stato) e il dosaggio usati/tetto per categoria.

## Uscita

Coda aggiornata; proposta di slot per ogni contenuto pronto; segnalazioni di SLA superato e agganci scaduti.

## Regola dura

Nessuna pubblicazione automatica, nessuna programmazione su piattaforme esterne da parte della skill. Il calendario propone; il firmatario dispone.

## Fallimento e rotta

- Nessuno slot libero nella finestra → il contenuto slitta con nota; se l'aggancio non regge lo slittamento, torna a 01.
- Dosaggio esaurito per la categoria di CTA → la decisione di 06 va rivista (`none` o slittamento).
- SLA superato ripetutamente → è un dato per il meta-loop (10): il collo di bottiglia è la firma, non la produzione; la raccomandazione tipica è ridurre il totale del dosaggio, non accelerare la firma.
