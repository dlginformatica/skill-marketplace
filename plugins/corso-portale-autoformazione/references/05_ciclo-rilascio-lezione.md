# corso-portale-autoformazione — § 5 — Ciclo di rilascio di ogni lezione

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0.

## 5. Ciclo di rilascio di ogni lezione

1. Verificare sulle fonti ufficiali (§ 1.7) versioni, comandi, valori predefiniti e date. Le versioni vanno in `versioni`, i dubbi in `daVerificare`.
2. Scrivere `lezioni/NN.js` rispettando le soglie del § 1.4.
3. Eseguire il ciclo tecnico dalla radice del corso con `bash bin/ciclo.sh NN` (monografie: `bash bin/ciclo.sh MX`). Lo script esegue in sequenza:
   - costruzione della pagina (`build.mjs` o `mono.mjs`);
   - validatore parametrico;
   - prova in Chrome headless (errori JS, interattività);
   - screenshot di figure e calcolatori;
   - montaggio in `/tmp/montaggio-NN.png`.

   Il montaggio va **guardato**: nessun testo tagliato, nessuna sovrapposizione, etichette leggibili.
4. Validatore a `soglia_validatore` per ogni revisore del § 1.5. L'esito è in `qualita/NN.json`: `punteggi`, `pronta_validatore` e motivo di ogni controllo. Nel comitato predefinito i controlli sono:
   - **studente**: aggancio, obiettivi e Bloom, figure, riquadri, esercizi, laboratorio, flashcard, quiz, chiusura, leggibilità;
   - **sistemista**: versioni datate, comandi reali, terminali commentati, nulla di obsoleto senza contesto, tabelle, errori, rischi, consenso, riservatezza, fonti ufficiali;
   - **sviluppatore**: interattività, calcolatori collaudati, SVG validi, codice o API, agenti, limiti, incertezze, nessuna affermazione assoluta, approfondimenti, video;
   - **professore**: allineamento costruttivo, livelli alti, ripasso, struttura, profondità, distrattori, metadati, fonti annotate, frasi vietate, glossario.
5. Revisione qualitativa a giri: ogni revisore legge per intero lezione e figure, assegna i suoi parametri da 1 a 10, si correggono i rilievi, si ripete fino alla `soglia_uscita` o a `giri_massimi`.
   - La revisione si registra con `python3 bin/rev.py NN 'esito del primo giro' 'rilievo|rilievo' 'correzione|correzione' [giri]`. Lo script prende comitato e parametri da `parametri.json` e scrive approvazione, data, metodo, comitato e giri.
   - Se `revisore_indipendente` è attivo, un agente separato rilegge la lezione dopo il giro finale e il suo esito si registra a parte.
6. Aggiornare `assets/pronte.js` e STATUS, poi sincronizzare su D: (§ 8).
