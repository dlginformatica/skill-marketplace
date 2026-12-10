# 07 — Revisione finale, verdetti e firma umana

## Scopo

Il filtro che può rimandare tutto indietro. Ogni rendering è giudicato contro i criteri di `review.criteria` (tutti necessari), con le diagnosi di `review.diagnoses` come vocabolario dei difetti e i verdetti di `review.verdicts` come esito, ciascuno con la sua rotta (`route_to`). Dopo questa stazione c'è solo il gate finale: la firma del `project.owner`.

## Ingresso

Contenuto in stato `routed`, con `python scripts/run_gate.py pipeline.config.yaml contents/<id>/` in PASS (nessun fallimento meccanico, nessun `[FONTE DA VERIFICARE]` residuo, anonimizzazione verificata, tipografia e OCR in PASS per i rendering documentali).

## I criteri (default della tavola; il config può ridefinirli)

| Criterio | Test | Core |
|---|---|---|
| hook | ferma lo scroll ed è specifico di questo pezzo | sì |
| thesis | qualcuno competente potrebbe contestarla | sì |
| contrast | c'è un prima/dopo o un equivoco smontato, visibile | sì |
| friction | il lettore-tipo si sente capito in un punto preciso | sì |
| consequence | è nominata una conseguenza tangibile | sì |
| voice | c'è una frase che solo questa voce scriverebbe | sì |
| no_ai_signals | nessuna formula standard, lista simmetrica, ritmo piatto (deterministico + giudizio) | no |
| closing | chiude in un colpo, senza riassunto | no |
| cta | se c'è, è proseguimento naturale; se non c'è, era la scelta giusta | no |

## Le quattro diagnosi

Segnali AI (formule, liste perfette, tono da assistente, titoli col due punti); drift di voce (neutro, educato, corporate, posizione assente); debolezza strategica (tesi mancante, nessun contrasto, nessuna conseguenza); ritmo e chiarezza (testo piatto, chiusura debole, CTA incoerente). Una diagnosi non è un verdetto: dice dove guardare.

## Procedura per ogni rendering

1. Rispondi SÌ/NO a ogni criterio con una motivazione che cita il punto del testo. Il criterio `no_ai_signals` parte dall'esito di `check_symmetry.py` (numero di segnali e fascia di verdetto calcolata con `polish_max_ai_signals` e `ai_signals_rewrite_at`) e aggiunge il giudizio sul tono.
2. **Applica le soglie** (`review.thresholds`): manca anche un solo criterio `core` → verdetto minimo `missing_core_min_verdict` (default `rewrite_partial`); segnali AI ≥ `ai_signals_rewrite_at` → il testo si riscrive, non si lima (`rewrite_partial` almeno; `rewrite_full` se la tesi non regge).
3. **Assegna il verdetto** fra `review.verdicts`: `approve_ready` (tutti SÌ); `polish` (solo criteri non core mancanti e segnali AI ≤ `thresholds.polish_max_ai_signals`); `rewrite_partial` (un criterio core mancante, oppure segnali AI fra `polish_max_ai_signals` e `ai_signals_rewrite_at`); `rewrite_full` (tesi che non regge, o segnali AI ≥ `ai_signals_rewrite_at` insieme a un criterio core mancante). Le rotte sono quelle del config (`route_to`), e vanno scritte nel ledger insieme ai criteri mancanti e alla diagnosi.
4. **Rilevamento delle contraddizioni**: se un rendering passa e un altro fallisce sul criterio `thesis`, il problema è nel master, non nel rendering: rotta a 03 per tutti, non a 05 per uno.
5. Aggiorna il ledger (tabella verdetti) e lo stato del contratto: `reviewed`.

## Il gate finale — firma umana

Il sistema produce bozze. La versione ufficiale è quella che il `project.owner` pubblica, ed è l'unica che entra in memoria. La skill:

- presenta al firmatario, per ogni rendering «pronto», il testo, la CTA, il ledger sintetico (assunzioni ad alto impatto, fonti verificate, controlli eseguiti) e la data/slot proposti dal calendario;
- registra la decisione: approvata così, approvata con modifiche (il testo finale lo scrive il firmatario e va registrato integralmente in memoria), rimandata (con verdetto e rotta), scartata;
- non pubblica, non programma pubblicazioni, non simula l'approvazione. `calendar.auto_publish` è costante `false`.
- misura il tempo tra «pronta» e decisione contro `calendar.human_signature_sla_hours` (scheda 12): il superamento non forza nulla, ma viene riportato.

## Uscita

Verdetto per rendering con rotta; per le approvate, la versione finale firmata, con hash SHA-256 registrato nel ledger e nella memoria (08).

## Regola dura

Manca anche uno solo dei criteri core → almeno `missing_core_min_verdict`. Segnali AI ≥ `ai_signals_rewrite_at` → il testo si riscrive, non si lima. Nessuna bozza esce senza passare di qui, e nessuna esce senza la firma.

## Fallimento e rotta

Le rotte sono nel config. Se un contenuto colleziona due `rewrite_full` consecutivi, il problema è a monte del contratto: torna a 01 con nota, e il meta-loop (10) riceve il caso come segnale.

## Nel dominio documentale

Ai criteri si aggiunge il fact-check delle fonti (ogni cifra, riferimento normativo, data, nome verificati): un `[FONTE DA VERIFICARE]` residuo è un NO su `thesis`. La lectio criticae (almeno tre punti deboli o assunzioni fragili del documento) va scritta nel ledger del documento; se il progetto adotta release versionate, anche nel file di revisione della release.
