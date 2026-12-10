# 02 — Il contratto editoriale (il gate d'ingresso)

## Scopo

Fissare prima di scrivere che cosa il contenuto sostiene, contro che cosa, per chi, con quale conseguenza, in quale forma. Il contratto è un file, `contents/<id>/contract.yaml`, modellato su `assets/contratto.template.yaml`; i campi obbligatori sono `contract.required_fields` del config. Nessuna generazione (03) parte senza contratto completo: `python scripts/run_gate.py pipeline.config.yaml contents/<id>/ --stage contract` verifica campi, riferimenti al config (voce, pillar, tipo di ingresso, principio di hook, tipo di conseguenza, canali, destinazione CTA) e test di contestabilità compilato.

## Ingresso

Il blocco `intake` prodotto da 01 (tipo, fonte, perché ora, angolo, pillar).

## I campi (default della tavola, ridefinibili nel config)

| Campo | Domanda a cui risponde | Fallisce se |
|---|---|---|
| `trigger` | qual è il fatto, il dato, l'episodio che innesca il pezzo? | è generico («oggi si parla molto di…») |
| `thesis` | che cosa sostengo, in una frase che qualcuno potrebbe negare? | nessuno competente può dissentire |
| `contrast` | qual è l'equivoco, il «prima», l'opinione corrente che smonto? | manca un prima/dopo visibile |
| `friction` | in quale punto preciso il lettore-tipo si sente capito? | è un'emozione generica («tutti siamo stanchi») |
| `consequence` | che cosa perde o guadagna, in termini tangibili? tipo ∈ `contract.consequence_types` | è «è importante», «bisogna riflettere» |
| `hook_type` | da quale principio nasce l'apertura? ∈ `contract.hook_principles` | è un template («3 cose che…») |
| `format_channel` | qual è il canale del master e quali i rendering? | il master non è il canale più profondo previsto |
| `closing` | come chiude, in un colpo? | è un riassunto o un invito generico |

## Procedura

1. Compila ogni campo in una o due frasi; i campi non sono paragrafi.
2. **Test di contestabilità** (`contract.contestability_test`): scrivi in `contestability.who_disagrees` chi, con competenza e buona fede, negherebbe la tesi, e perché ha torto o parzialmente ragione. Se non trovi nessuno, la tesi è un'ovvietà: riformula finché qualcuno può dissentire, oppure torna a 01 per un angolo diverso.
3. **Test di tangibilità**: la conseguenza deve essere nominabile come costo, rischio, spreco, leva, vantaggio (o i tipi del config). Riscrivi finché lo è.
4. **Test dell'hook**: l'hook nasce da un principio (dolore, curiosità interrotta, dissonanza, identità), mai da un template ricopiato. Scrivi il principio, non ancora la frase.
5. **Scegli voce e pillar**: `voice` ∈ `voices[].id` (default se non indicato); `pillar` ∈ `memory.pillars[].id`. Se la gap analysis (08) segnala un pillar scoperto, preferiscilo a parità di aggancio e dillo nel ledger.
6. **Decisione CTA preliminare**: `cta.decision` e `cta.destination` fra `routing.destinations`; la giustificazione in una riga o `none`. Sarà confermata in 06 con il dosaggio.
7. **Ledger**: ogni assunzione presa senza chiedere (fonte da verificare, voce scelta per default, pillar scelto per gap) va in `ledger` con nodo → assunzione → perché → come annullarla.
8. Stato: `contract_ready`.

## Uscita

`contract.yaml` completo, validato da `run_gate.py --stage contract`.

## Regola dura

La tesi deve essere contestabile da qualcuno. Se nessuno può dissentire, non è una tesi: è un'ovvietà, e il contratto non passa.

## Fallimento e rotta

- Campo mancante → si completa qui; non si passa a 03 con un campo «da definire».
- Tesi non contestabile dopo due riformulazioni → torna a 01: l'angolo è sbagliato, non la frase.
- Conseguenza non tangibile → quasi sempre la tesi è astratta: riformula la tesi, non la conseguenza.
- `[FONTE DA VERIFICARE]` nel trigger → ammesso qui, bloccante in 07.

## Nel dominio documentale

`trigger` = quesito o evento che richiede il documento; `thesis` = conclusione motivata; `contrast` = orientamento contrario o interpretazione alternativa da confutare; `friction` = il rischio che il decisore riconosce; `consequence` = esposizione, termine, sanzione, opportunità; `hook_type` = tipo di apertura (quesito e risposta breve, fatto e implicazione); `format_channel` = formato di consegna (md/pdf/docx) e destinatario; `closing` = decisione richiesta o raccomandazione.
