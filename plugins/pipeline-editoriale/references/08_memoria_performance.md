# 08 — Memoria editoriale e performance

## Scopo

Il pubblicato torna materia prima. La memoria registra la versione approvata (non la bozza), misura la performance a distanza fissa con soglie dichiarate, dichiara quando un contenuto è riproponibile e con quale cornice, e ogni N giorni calcola i pillar scoperti. Le soglie e i pesi retroagiscono sulla discovery (01) e alimentano il meta-loop (10).

## Ingresso

Versione firmata di ogni rendering approvato, con hash; date di pubblicazione comunicate dal firmatario; metriche di canale comunicate o importate.

## Il file di memoria

`memory.store` (default `memory/content-memory.jsonl`): una riga JSON per rendering approvato.

```json
{"content_id": "2026-09-10-debito-strategico-ferie", "channel": "linkedin_personal", "pillar": "strategic_debt",
 "thesis": "…", "hook_type": "dissonanza", "cta": "tool:debt_calculator", "voice": "andrea",
 "approved_at": "2026-09-11", "published_at": "2026-09-14", "sha256": "…",
 "final_text_path": "contents/2026-09-10-debito-strategico-ferie/final/linkedin_personal.md",
 "verdict_history": ["rewrite_partial", "approve_ready"], "gate_rounds": 2,
 "performance": {"checked_at": "2026-09-21", "metric": "engagement_rate", "value": 0.052, "band": "medium"},
 "sources": [{"id": "sole24ore", "ref": "…"}], "frames_used": [], "republishable_after": "2026-11-13"}
```

Minimizzazione: nella memoria non entrano dati personali né il materiale laterale grezzo, solo gli id e i testi approvati (già anonimi per costruzione).

## Procedura (con `scripts/memory.py`, che scrive e legge `memory.store`)

1. **Registrazione** (subito dopo la firma): `memory.py <cfg> register contents/<id>/ <canale> --final <file firmato>` scrive la riga con hash SHA-256 del file finale (se il firmatario ha modificato la bozza, si registra la sua versione, integralmente). Alla pubblicazione: `memory.py <cfg> publish <id> <canale> <data>` fissa `published_at`, la data di rilevazione e la data di riproponibilità.
2. **Rilevazione della performance**: `memory.py <cfg> due` elenca le rilevazioni scadute; `memory.py <cfg> perf <id> <canale> <valore>` registra il valore e calcola la fascia dalle soglie (`high` se ≥ high, `medium` se ≥ medium, altrimenti `low`). Nessuna fascia «a occhio».
3. **Retroazione** (`feeds_discovery_weights: true`): `memory.py <cfg> weights` calcola i pesi proposti per fonti e hook dalle fasce (variazione ≤ `parameters_loop.max_change_per_round`, campione ≥ `min_sample`, altrimenti «campione insufficiente») come proposta al meta-loop (10). La memoria non modifica il config.
4. **Riproponibilità**: `memory.py <cfg> suggest` elenca i contenuti con più di `memory.republish_after_days` giorni, ordinati per fascia, e i pillar scoperti; un contenuto è riproponibile con variante (angolo nuovo, formato diverso, aggiornamento, controparte, approfondimento). La discovery (01) deve prima cercare sviluppi e scegliere una cornice fra `memory.frames`; senza sviluppo verificato, nessuna riproposta.
5. **Gap analysis** ogni `memory.gap_analysis_every_days` giorni: `memory.py <cfg> gap` calcola la quota effettiva di ciascun pillar negli ultimi `memory.gap_analysis_window_days` giorni contro `target_share`; i pillar scoperti diventano suggerimenti di ingresso (`memory_suggestion`) con priorità, e un input per il meta-loop.
6. **Ricerca in memoria** all'ingresso di ogni nuovo contenuto (01, passo 6): `memory.py <cfg> lookup <parole>` — temi già trattati, cosa aggiungere.

## Uscita

Memoria aggiornata; elenco dei suggerimenti (riproposte e pillar scoperti) per la discovery; dati aggregati per il meta-loop.

## Regola dura

Si registra l'approvato, mai la bozza. Si ripropone solo con cornice e dopo aver verificato gli sviluppi.

## Fallimento e rotta

- Metrica non disponibile alla data → la riga resta senza `performance` e il meta-loop la esclude dal campione, dichiarandolo.
- Il firmatario ha pubblicato una versione diversa da quella approvata → si registra quella pubblicata (è l'unica reale), con nota nel ledger.
- Pillar con `target_share` che non sommano a 1 → `validate_config.py` fallisce: correggere il config, non la gap analysis.

## Nel dominio documentale

La «performance» può essere sostituita da un esito (accolto, respinto, modificato, decisione presa) e `metric` da un valore ordinale dichiarato nel config; la riproponibilità diventa «aggiornamento del documento» quando cambia la norma o il fatto.
