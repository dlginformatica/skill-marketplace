# 04 — Gate sul master e pantheon di critica

## Scopo

Giudicare il master una volta, prima che venga confezionato in N rendering: un «riscrivi da capo» qui costa un testo, dopo il fan-out ne costa dieci. Il gate è attivo se `gate_master.enabled` è vero (default consigliato).

## Ingresso

`master.md` che ha già superato i controlli deterministici (nessun FAIL da `check_symmetry.py` e `check_rendering.py`). Se non li ha superati, il gate non si apre: prima si correggono.

## Il pantheon sul contenuto

Gli esperti sono in `gate_master.pantheon.experts`; ciascuno ha `role`, `focus` (che cosa giudica e che cosa ignora), `criteria` (gli id di `review.criteria` su cui può votare) e opzionalmente `veto`. Il fuoco è vincolante: l'editor di voce non discute la tesi, lo stratega non discute il ritmo, il lettore-tipo non conosce la teoria. Questa separazione è ciò che rende i round informativi invece che ridondanti.

### Procedura di un round

1. **Ogni esperto legge il master e il contratto** e risponde, per ciascuno dei propri criteri, alla domanda `test` del criterio con SÌ/NO e una motivazione di una o due frasi che cita il punto esatto del testo. Nessun esperto propone riscritture complete: indica il difetto e, al più, la direzione della correzione.
2. **L'esperto con `veto: true`** (tipicamente stratega e compliance) può bloccare da solo con un NO motivato, anche se gli altri approvano.
3. **Regola di passaggio** (`pass_rule`): `all_criteria` = tutti i criteri votati devono essere SÌ; `majority` = maggioranza dei voti per ciascun criterio; `weighted` è riservato a una versione futura dello schema con pesi per esperto e oggi equivale a `majority`. I criteri `core` del config passano solo con `all_criteria`, qualunque sia la regola: un criterio core mancante non si compensa.
4. **Se il round passa**: stato `gate_master_passed`; nel ledger si registrano voti e motivazioni per criterio.
5. **Se non passa**: si correggono i soli punti indicati (03, con le motivazioni come vincolo) e si apre un nuovo round, fino a `max_round`. Con `stop_on_no_progress: true`, se un round non cambia nessun voto rispetto al precedente, ci si ferma prima del tetto: si sta girando a vuoto.
6. **Al tetto senza passaggio**: la rotta la decide il criterio irrisolto, come in SKILL.md: tesi, contrasto o conseguenza → 02 (il contratto è sbagliato); aggancio giudicato debole dallo stratega → 01. Nota nel ledger con i criteri irrisolti.

### Procedura con gli script (obbligatoria)

1. `python scripts/pantheon.py pipeline.config.yaml prompts contents/<id>/ --round N` scrive `contents/<id>/pantheon/round-N/<expert>.prompt.md`: ciascun prompt contiene ruolo, fuoco, i soli criteri assegnati con il loro `test`, il contratto, il master, e lo schema JSON della risposta. Nessun prompt contiene i voti degli altri.
2. Esegui ogni prompt in un contesto separato: con il Task tool, un sub-agente per esperto in parallelo (passa il file del prompt, chiedi solo il JSON); senza sub-agenti, una conversazione distinta per esperto, o — ultima scelta, da dichiarare nel ledger — lo stesso modello che risponde a un prompt per volta senza rileggere le risposte precedenti. Salva ogni risposta come `<expert>.votes.json`.
3. `python scripts/pantheon.py pipeline.config.yaml tally contents/<id>/ --round N` verifica che tutti gli esperti abbiano risposto, che nessuno abbia votato fuori dal proprio fuoco, che ogni voto abbia una motivazione; applica `pass_rule`, la regola dei core e i veti; scrive `tally.json` (verdetto, rotta, criteri falliti) e appende la tabella del round a `pantheon/ledger-rounds.md`. Exit 0 = passa.
4. I criteri non assegnati a nessun esperto (`unvoted_criteria`, nel template `cta`) non bloccano il gate: sono giudicati in 06 e 07.

## Uscita

Master approvato dal gate; ledger con la tabella dei round (round, esperto, criterio, voto, motivazione).

## Regola dura

Il gate sul master non si salta neanche per contenuti brevi: un post di tre righe che fallisce la tesi produce dieci confezioni sbagliate quanto una newsletter.

## Fallimento e rotta

- Un criterio `core` NO entro il tetto → verdetto minimo `review.thresholds.missing_core_min_verdict` (nel template `rewrite_partial`, cioè rotta `generate` → 03); al tetto vale il passo 6.
- Veto di compliance (dato personale, cifra non verificata, nome reale non autorizzato) → il testo non avanza finché il punto non è rimosso; se il dato viene dal materiale laterale torna a 09, altrimenti a 02.
- Nessun progresso fra due round → stop anticipato, rotta come al tetto.

## Esempio di voto (registrato nel ledger)

| Round | Esperto | Criterio | Voto | Motivazione |
|---|---|---|---|---|
| 1 | strategist | thesis | NO | «le ferie non godute sono un problema» non è contestabile; la versione «sono la prova che l'azienda non funziona senza quella persona» lo è: usare la seconda |
| 1 | voice_editor | closing | SÌ | chiusura in una frase secca, nessun riassunto |
| 1 | reader | friction | SÌ | riga 1 parla al titolare che non va in ferie da anni |
| 1 | compliance | — | SÌ (nessun veto) | nessun nome reale; cifra marcata da verificare, da risolvere prima di 07 |
