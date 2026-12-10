# 03 — Generazione del master

## Scopo

Dal contratto al master: il testo nel canale più profondo previsto (`fields.format_channel.master`), nella voce del contratto, con una sola tesi. Il master è l'unico testo che verrà giudicato nel merito (04); i rendering (05) ne derivano e non aggiungono tesi.

## Ingresso

`contract.yaml` in stato `contract_ready`, con tutti i campi obbligatori e il test di contestabilità superato.

## Procedura

1. **Rileggi il contratto come vincolo, non come scaletta.** Il master non «svolge» i campi in ordine: li incarna. Il lettore non deve vedere le giunture (trigger, tesi, contrasto…), deve sentire un testo che sa dove va.
2. **Carica la voce** (`voices[]` scelta): registro, tratti distintivi, frasi vietate, `sample_refs` se esistono — leggili prima di scrivere, non dopo. Se i campioni mancano, scrivi seguendo `register` e `signature_traits` e registra nel ledger che la voce è stata inferita dalla descrizione.
3. **Scrivi il trattamento del tipo di ingresso** (`intake.types[].treatment`): una notizia si analizza come mossa strategica; una call rende un solo insight; un caso cliente resta anonimo; un formato ospite conserva nomi e citazioni intoccabili e lascia all'autore la lezione finale.
4. **Apri con l'hook** che nasce dal principio in `hook_type`, specifico di questo pezzo: se l'apertura funzionerebbe anche per un altro contenuto, non è un hook.
5. **Sostieni la tesi con il contrasto** (l'equivoco smontato) e con **una** evidenza concreta (cifra verificata, episodio, esempio); più evidenze diluiscono, non rafforzano.
6. **Nomina la conseguenza** nei termini del contratto (costo, rischio, leva…), in un punto del testo in cui il lettore l'ha già intuita.
7. **Chiudi in un colpo**: la `closing` del contratto, senza riassumere, senza «in conclusione».
8. **Rispetta la struttura e i limiti** del canale master (`channels[].structure`, `limits`), poi esegui `python scripts/run_gate.py pipeline.config.yaml contents/<id>/ --stage master` (segnali AI e limiti del canale master). Correggi ogni FAIL prima di passare a 04: un segnale AI meccanico non deve arrivare al pantheon.
9. Salva `contents/<id>/master.md`; stato del contratto: `generated`.

## Che cosa non fare

- Non elencare: se ti trovi a scrivere tre punti di lunghezza uguale, la tesi non regge il testo. Torna al contratto.
- Non aggiungere una seconda tesi «per completezza»; se serve davvero, è un altro contenuto (nota per la memoria).
- Non usare formule di `review.ai_signals.banned_phrases` né di `voices[].banned_phrases`.
- Non riscrivere il contratto in prosa: il lettore non deve riconoscere lo schema.
- Non inserire cifre non verificate: `[FONTE DA VERIFICARE]` resta visibile nel master finché non è risolto; `run_gate.py --stage master` lo tollera (avviso), `--stage full` lo blocca: si risolve fra 04 e 07, mai «a memoria».

## Uscita

`master.md` che passa i controlli deterministici del canale master, pronto per il gate 04.

## Regola dura

Un contenuto, una tesi. Le liste simmetriche sono quasi sempre il sintomo di una tesi che non c'è.

## Fallimento e rotta

- `check_symmetry.py` ≥ soglia → si riscrive qui, non si lima; se anche la seconda stesura fallisce, il contratto è debole → 02.
- Il testo non riesce a chiudere senza riassumere → la `closing` del contratto è sbagliata → 02.
- Serve una cifra che non c'è → 01 (discovery mirata), non un numero plausibile.

## Nel dominio documentale

Il master è il documento nel formato canonico `.md` con l'header obbligatorio (titolo, versione, data, autori, hash `n/d` fino alla firma, classificazione). Le sezioni seguono `channels[].structure` del formato (es. quesito → risposta breve → motivazione → rischi → raccomandazione). Le citazioni sono puntuali (autore, anno, titolo, riferimento preciso: articolo e comma, pagina, DOI); ciò che non è verificato porta `[FONTE DA VERIFICARE]`.
