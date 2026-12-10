# 06 — Instradamento e CTA

## Scopo

Decidere se il contenuto deve portare da qualche parte e, se sì, dove. La CTA è un'azione che si chiede al lettore; se ha bisogno di una spiegazione per sembrare pertinente, non lo è. Il contenuto puro (analisi, pensiero, riflessione) è ammesso e funziona da solo (`routing.no_cta_allowed`).

## Ingresso

Rendering in PASS; `cta.decision` preliminare del contratto; stato del dosaggio nella finestra corrente (dal calendario, scheda 12, o dalla memoria).

## Procedura

1. **Rileggi la conseguenza del contratto.** La CTA pertinente è il proseguimento naturale della conseguenza: se il pezzo ha fatto realizzare un costo invisibile, lo strumento che lo quantifica è pertinente; se il tema è identità e direzione, il diagnostico; se il problema è articolato, la call. Le destinazioni con la loro condizione sono in `routing.destinations[].when`.
2. **Applica la regola di giustificazione** (`routing.cta_justification_rule`): scrivi in `cta.justification` una riga. Se la riga non regge senza «perché», la decisione è `none`.
3. **Controlla il dosaggio** (`routing.dosage`): nella finestra di `window_days` giorni, sui canali in `applies_to_channels`, i contenuti sono al massimo `total`, di cui `pure`, `tool_cta` e `call_cta`. La quota di una destinazione dipende dal suo `kind`: `none`, `subscribe`, `community` contano come `pure`; `tool`, `diagnostic`, `page` come `tool_cta`; `call` come `call_cta`. Se la quota della categoria è esaurita, la decisione diventa `none` o slitta di finestra (nota nel calendario). Il dosaggio è un tetto, non un obiettivo: non si aggiunge una CTA per «riempire» la quota.
4. **Posizione**: rispetta `channels[].cta_position`. Su un canale `first_comment` la CTA vive nel commento e il corpo resta pulito; su `link_is_cta` il link è l'unica azione; su `none` non c'è azione.
5. **Iscrizione**: quando la CTA è l'iscrizione alla newsletter, la regola della tavola vale in generale: il lettore resta sulla piattaforma in cui è (chi legge su LinkedIn si iscrive su LinkedIn), quindi entrambi i link se esistono più edizioni.
6. **Pagina di destinazione**: mai la home; sempre la pagina specifica (metodo, strumento, posizionamento).
7. Aggiorna `cta` nel contratto e il ledger (decisione, giustificazione, quota di dosaggio usata). Stato: `routed`.

## Uscita

Contratto con `cta` definitiva; rendering con la CTA nella posizione del canale; conteggio del dosaggio aggiornato.

## Regola dura

Se devi spiegare perché la CTA è rilevante, non lo è. Massimo `routing.dosage.tool_cta + call_cta` CTA commerciali per finestra.

## Fallimento e rotta

- La CTA è pertinente ma la quota è esaurita → `none` ora, oppure il contenuto slitta alla finestra successiva se l'aggancio lo consente (dipende da `intake.freshness_days`).
- La CTA sembra necessaria per «chiudere» il pezzo → la `closing` del contratto è debole: torna a 02, non aggiungere la CTA come chiusura.
- Nessuna destinazione in `routing.destinations` è pertinente e l'utente ne propone una nuova → è una modifica del config (scheda 11), non un'eccezione silenziosa.

## Nel dominio documentale

La CTA è quasi sempre `none`. Quando il documento richiede una decisione al destinatario, la «CTA» è la sezione «Decisione richiesta» in chiusura, prevista dalla `structure` del formato, senza link né inviti.
