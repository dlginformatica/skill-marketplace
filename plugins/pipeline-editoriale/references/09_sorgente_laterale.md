# 09 — Sorgente laterale e anonimizzazione verificata

## Scopo

Portare in pipeline il materiale che viene dal lavoro reale (trascrizioni di sessioni, board di lavoro condivise, knowledge base di metodo) come insight anonimizzati che entrano in 01 con il tipo `lateral_source.feeds_intake_type`. La stazione non scrive contenuti: incrocia, estrae, anonimizza, verifica. Serve anche a decidere cosa fare con un cliente, ma questo uso resta fuori dalla pipeline editoriale.

## Ingresso

File o cartelle in `lateral_source.inputs`, nella cartella di progetto. Materiale con dati personali e riservati: si tratta come RISERVATO fino alla verifica, non lo si copia in memoria, non lo si incolla in chat oltre il necessario. Due posizioni distinte: il materiale grezzo resta in `lateral_source.inputs` (mai dentro `contents/`); l'insight anonimizzato che un contenuto usa va in `contents/<id>/lateral/<nome>.md`, dove `run_gate.py` lo verifica. La denylist sta al percorso `lateral_source.anonymization.denylist_file`, relativo alla cartella in cui vive `pipeline.config.yaml` (la radice di progetto); `run_gate.py --denylist` la sovrascrive per i test.

## Procedura

1. **Estrai l'insight, non il caso.** Da una trascrizione si prende una sola osservazione con conseguenza tangibile (un pattern, un errore ricorrente, una frase che rivela un modo di pensare), mai il racconto del cliente. L'insight deve essere vero anche senza il cliente: se serve il nome per capirlo, non è un insight, è un aneddoto.
2. **Pseudonimizza** con `lateral_source.anonymization.pseudonym_patterns` (es. «Azienda A», «Referente B»); rimuovi o generalizza le entità in `entities` (email, telefoni, partita IVA, codice fiscale, IBAN, URL, indirizzi; importi → fasce, date precise → periodi). Settore e dimensione si generalizzano quanto basta a non identificare («PMI manifatturiera del Nord, 30–60 addetti»).
3. **Verifica con lo script**: `python scripts/check_anonymization.py pipeline.config.yaml lateral/<file>.md --denylist <denylist>`. La denylist (`lateral_source.anonymization.denylist_file`) contiene i nomi propri del progetto (clienti, persone, marchi) e va mantenuta a ogni nuovo cliente. Un FAIL blocca l'ingresso; i WARN (importi, sequenze di nomi propri non in denylist) richiedono una lettura mirata e una decisione registrata nel ledger.
4. **Giudizio residuo**: lo script non vede tutto (un dettaglio unico può identificare anche senza nomi: «l'unica azienda italiana che produce X»). Applica il test dell'identificabilità: un lettore del settore riconoscerebbe l'azienda? Se sì, generalizza ancora.
5. **Consegna a 01** come input di tipo `feeds_intake_type` (default `call_insight`), con `source_ref` = «sessione del [periodo], anonimizzata, verifica script PASS del [data]».

## Uscita

`lateral/<id>.md` in PASS, pronto per la discovery; voce di ledger con esito script e decisioni sui WARN.

## Regola dura

Il controllo è dello script, non dell'autore: «l'ho anonimizzato» non è una verifica. Senza denylist lo script fallisce: una denylist vuota è ammessa, una denylist assente no. Il materiale grezzo non entra mai in memoria né nei rendering, neppure nel formato ospite (che usa un template compilato e autorizzato, non una trascrizione).

## Fallimento e rotta

- FAIL dello script → si corregge e si rilancia; non si passa a 01.
- L'insight non regge senza il caso → non è un insight: torna al materiale, cerca il pattern, o scarta.
- Il cliente ha autorizzato per iscritto l'uso del nome → è il formato ospite (`guest_template`), con autorizzazione registrata nel contratto; resta fuori da questa stazione.

## Nel dominio documentale

Vale identica per fascicoli e trascrizioni usati come base di un parere destinato a terzi; per documenti interni al rapporto con il cliente (dove il nome è necessario) la classificazione sale a RISERVATO e la stazione registra che l'anonimizzazione non si applica, con motivo.
