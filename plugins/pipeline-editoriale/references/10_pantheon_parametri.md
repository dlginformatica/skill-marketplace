# 10 — Meta-loop di taratura dei parametri

## Scopo

Ogni `parameters_loop.every_n_contents` contenuti approvati, un pantheon distinto (`parameters_loop.experts`) rilegge i dati accumulati (verdetti, round del gate, performance, copertura dei pillar, dosaggio usato) e propone modifiche al config, limitate ai percorsi in `tunable` e a variazioni entro `max_change_per_round`. Le proposte passano da `validate_config.py` e dall'approvazione umana (`proposals_require_approval` è costante `true`). Il loop non scrive contenuti e non modifica il config da solo.

## Ingresso

- memoria (`memory.store`) degli ultimi N contenuti e delle rilevazioni di performance;
- ledger dei contenuti (verdetti per criterio, round, criteri irrisolti);
- config corrente;
- eventuali pesi provvisori proposti dalla memoria (08, passo 3).

## Gli esperti (default del template, ridefinibili)

- **Analista di performance**: correla hook, fonte, pillar, canale, CTA con la fascia di performance; propone pesi delle fonti, finestre, dosaggio.
- **Caporedattore**: giudica la coerenza della linea editoriale e frena le oscillazioni; può opporsi a una proposta che «insegue» un picco.
- **Scettico statistico**: valuta il campione (N piccolo, stagionalità, cause alternative, un solo contenuto virale) e declassa le proposte non sostenute.

## Procedura di un round

1. **Preparazione del campione**: `memory.py <cfg> weights` (pesi proposti per fonti e hook, con numerosità) e `memory.py <cfg> gap` (copertura dei pillar), salvati in un file JSON; `queue.py <cfg> status` per SLA e agganci scaduti. I contenuti senza rilevazione sono esclusi dallo script e il conteggio lo dichiara.
   Poi `pantheon.py <cfg> tuning-prompts <dir> --sample <file.json>` genera un prompt isolato per ciascun esperto di `parameters_loop.experts` con i soli percorsi tunable e i vincoli (tetto di variazione, campione minimo); ogni prompt si esegue in un contesto separato e restituisce osservazioni, obiezioni e veti in JSON.
2. **Osservazioni** (analista): per ciascun parametro tunable, che cosa i dati suggeriscono e con quale forza (numero di casi a supporto, differenza fra fasce).
3. **Obiezioni** (scettico): per ogni osservazione, la spiegazione alternativa e la dimensione minima del campione che la renderebbe credibile. Un'osservazione con meno di `parameters_loop.min_sample` casi non diventa proposta.
4. **Linea** (caporedattore): coerenza con voce e pillar; veto motivato sulle proposte che cambiano l'identità editoriale (es. spostare la quota dei pillar verso ciò che «funziona» a scapito di ciò che si presidia).
5. **Proposte**: per ogni parametro, valore attuale → valore proposto, variazione relativa (≤ `max_change_per_round`), motivazione con i numeri, esperti favorevoli e contrari. Le proposte sono un diff del config, non un nuovo config.
6. **Validazione**: applica le proposte a una copia del config e lancia `validate_config.py`; una proposta che rompe la coerenza (es. dosaggio che non somma) si corregge o si scarta.
7. **Approvazione umana**: presenta il diff al firmatario; solo ciò che approva entra nel config, con nota nel CHANGELOG del progetto («ritaratura n. K del AAAA-MM-GG: parametri, motivazioni, campione»; il CHANGELOG è quello della release corrente del progetto secondo le istruzioni globali dell'utente, o `CHANGELOG.md` nella cartella di progetto se il progetto non è versionato) e archiviazione del config precedente con `validate_config.py --archive "ritaratura K"`.
8. **Registrazione**: il round (campione, osservazioni, obiezioni, proposte, esito) va in `memory/tuning-log.md` (struttura in `assets/tuning-log.template.md`: campione, osservazioni, obiezioni, linea, proposte, validazione, esito), così il round successivo può verificare se le modifiche hanno prodotto l'effetto atteso.

## Che cosa il loop non può toccare

Tutto ciò che non è in `tunable`: la firma, le regole dure, `calendar.auto_publish`, `lateral_source.anonymization.verified_by_script`, i criteri `core`. Se il pantheon ritiene che un criterio o una regola vadano cambiati, lo scrive come raccomandazione, non come proposta di diff.

## Uscita

Diff proposto e motivato; config aggiornato solo dopo approvazione; `tuning-log.md` aggiornato.

## Regola dura

Nessuna modifica del config senza validazione e approvazione umana. Nessuna proposta con campione insufficiente. Una variazione per round per parametro, entro il tetto.

## Fallimento e rotta

- Campione insufficiente per tutti i parametri → il round si chiude con «nessuna proposta» e la data del prossimo; non si abbassa la soglia di evidenza per produrre qualcosa.
- Due round consecutivi in cui una modifica approvata non produce l'effetto atteso → si propone il ritorno al valore precedente (l'oscillazione è peggio del valore imperfetto).
