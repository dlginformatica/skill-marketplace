---
titolo: Protocollo operativo di verifica acquistabilità
skill: ricerca-internet (modalità materiale)
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Protocollo operativo di verifica acquistabilità

## Premessa metodologica

Il protocollo descritto qui è il manuale operativo della skill. Definisce i quattro passaggi della verifica di acquistabilità, i criteri di valutazione, le regole di ingresso e uscita dal flusso. È un documento prescrittivo: ogni voce della lista materiali passa per questo protocollo prima di essere registrata.

## Le sette domande del piano di approvvigionamento

Ogni versione di lista materiali apre con un piano scritto. Il piano risponde a sette domande in ordine obbligatorio.

La prima domanda chiede il dominio merceologico. La risposta nomina la categoria di prodotti, l'uso applicativo, il deliverable che ospiterà la lista. Una formulazione corretta è del tipo «ricambi audio e cablaggi per installazione DSP aftermarket su veicoli MG3 Hybrid+ 2025, capitolo CAP-12 del manuale MG3-Extreme-Install»; una errata è «ricambi auto».

La seconda domanda chiede la destinazione di spedizione. La risposta è in forma «paese, città principale» (esempio: «Italia, Roma»; «Italia, Milano area metropolitana»). La destinazione determina l'applicabilità della spedizione e l'azionabilità della garanzia in caso di controversia.

La terza domanda chiede la valuta di pubblicazione del prezzo. Default è euro IVA inclusa. Per liste B2B con partita IVA, può essere richiesto il prezzo IVA esclusa con annotazione esplicita.

La quarta domanda chiede il tier di priorità. Default è gerarchia Italia → Europa → Mondo. Può essere modificato dall'operatore per ragioni specifiche (esempio: «privilegia Europa per ragione di esclusività distribuzione», «Mondo accettato solo se IT/EU non esistono»).

La quinta domanda chiede i requisiti di fattura. Possibili risposte: «elettronica IT obbligatoria» (richiesto per ammortamenti aziendali con partita IVA), «altra fattura accettabile» (qualsiasi tipo di fattura emessa dal venditore), «nessuna fattura ammessa anche per privati» (acquisto senza fattura accettato per consumer).

La sesta domanda chiede il budget complessivo della lista. Il budget è in valuta dichiarata e funge da freno alla divagazione: la skill segnala all'operatore quando il consumo del budget si avvicina al limite.

La settima domanda chiede il cap di voci. Cap tipici: 30-50 per copertura iniziale di una BoM di capitolo, 10-15 per integrazione, 3-5 per aggiornamento mirato.

## Il protocollo di verifica in quattro passaggi

### Passaggio 1 — Presenza pagina prodotto

L'agente esegue una richiesta HTTP HEAD o GET con timeout di 15 secondi sull'URL candidato. L'esito è positivo se: codice di risposta 200, contenuto restituito che contiene marca, modello e prezzo del prodotto cercato. L'esito è negativo se: codice di risposta 404, 410, 403 senza login. L'esito è ambiguo se: codice di risposta 200 ma contenuto che non corrisponde al prodotto cercato (esempio: pagina di categoria invece di pagina prodotto). L'esito ambiguo richiede ricerca alternativa.

In caso di redirezione 3xx, l'URL canonico viene aggiornato e la richiesta viene rieseguita. Sequenze di redirezione superiori a tre passaggi sono considerate sospette e vengono segnalate.

### Passaggio 2 — Spedizione disponibile verso destinazione

L'agente legge dalla pagina prodotto o dalle FAQ dello store le condizioni di spedizione verso la destinazione dichiarata in piano. Le informazioni cercate sono: la spedizione verso destinazione è offerta? entro quanti giorni? a quale costo? con quale corriere? con possibilità di tracking?

Per store italiani: la spedizione verso Italia è quasi sempre offerta. Una eccezione segnalabile è il caso di store regionale che limita la spedizione a poche zone.

Per store europei: la spedizione verso Italia è offerta nella maggior parte dei casi a costo aggiunto. Tempi tipici: 5-10 giorni lavorativi. Eccezione: piccoli store specialistici che spediscono solo in patria.

Per store mondo: la spedizione internazionale è offerta dalla maggior parte dei grandi store; tempi tipici 7-30 giorni; costo variabile; rischio dazi doganali. La voce viene contrassegnata con `nota_dazi`.

L'esito è positivo se la spedizione verso destinazione è confermata e i tempi sono compatibili con il piano. L'esito è negativo se la spedizione non è offerta. L'esito è ambiguo se l'informazione non è in pagina; in questo caso si tenta un'interrogazione delle FAQ generali dello store.

### Passaggio 3 — Fattura emessa

L'agente verifica la dichiarazione esplicita di emissione fattura nella pagina prodotto, nei termini e condizioni, nel footer, nelle FAQ.

Per store italiani con presenza di partita IVA italiana: la fattura elettronica è obbligatoria per legge (D.M. 17 giugno 2014; D.Lgs. 127/2015; D.L. 36/2022 per estensione regime forfettario). Il venditore italiano deve emettere fattura elettronica al SdI se l'acquirente lo richiede. L'esito è positivo `fattura_disponibile = elettronica_it`.

Per store europei con partita IVA UE: la fattura è emessa secondo norme del paese di stabilimento del venditore. Per acquirente italiano consumatore: fattura con IVA del paese venditore. Per acquirente italiano in regime IVA: fattura intracomunitaria con reverse charge se il venditore ha verificato la VIES dell'acquirente; in difetto fattura con IVA del paese venditore. L'esito è positivo `fattura_disponibile = altra_fattura`.

Per store extra-UE: tipicamente commercial invoice in inglese, accompagnatoria all'IOSS per spedizioni sotto 150 euro, oppure liquidazione IVA in dogana per spedizioni oltre. La condizione viene annotata e l'esito è `altra_fattura` se la commercial invoice è effettivamente emessa, `nessuna` se solo packing slip senza valore fiscale.

Per store privati o piattaforme che ammettono venditori privati (alcuni marketplace): la fattura potrebbe non essere disponibile. L'esito è `nessuna` e la voce viene segnalata.

L'esito del passaggio dipende dal requisito dichiarato in piano: se il piano richiede «elettronica IT obbligatoria», solo `elettronica_it` è esito positivo; se il piano richiede «altra fattura accettabile», sono positivi `elettronica_it` e `altra_fattura`; se il piano ammette «nessuna fattura», tutti gli esiti sono positivi.

### Passaggio 4 — Garanzia e reso

L'agente legge le condizioni di garanzia commerciale dichiarate nella pagina prodotto e nei termini di vendita.

Per acquirente consumatore in Italia: la garanzia legale di conformità è di due anni dal D.Lgs. 206/2005 (Codice del Consumo) come modificato dal D.Lgs. 170/2021. Si applica a tutte le vendite verso consumatori effettuate da venditori europei. Il consumatore italiano la aziona presso il proprio foro generale. L'esito è positivo se il venditore dichiara di rispettare il quadro normativo.

Per acquirente con partita IVA: la garanzia segue il contratto di vendita (tipicamente 12 mesi commerciale o quanto previsto dalla casa produttrice). L'esito è positivo se la durata è dichiarata.

Per il reso: il diritto di recesso a 14 giorni dalla consegna si applica a vendite consumer a distanza nell'UE (art. 52 D.Lgs. 206/2005). Per vendite B2B il diritto di recesso segue il contratto. Per vendite extra-UE: la disciplina del recesso è quella del paese del venditore; spesso il reso non è praticamente azionabile in Italia per via dei costi di spedizione internazionale di rientro.

L'esito è positivo se garanzia e reso sono documentati esplicitamente nella pagina o nei termini; ambiguo se uno dei due è assente; negativo se entrambi sono assenti.

### Esito finale e punteggio

I quattro passaggi producono un punteggio da 0 a 4 (somma degli esiti positivi). Voci con punteggio 4 entrano in lista senza riserve. Voci con punteggio 3 entrano con flag annotato sul passaggio ambiguo. Voci con punteggio inferiore a 3 vengono normalmente scartate; il loro ingresso richiede motivazione esplicita dell'operatore.

Quattro esiti finali sono possibili, e vanno distinti: `accettato` (4/4), `accettato_con_riserva` (3/4), `da_verificare_manualmente` e `scartato`.

`da_verificare_manualmente` e' lo **stato intermedio**: la pagina risponde ma la verifica automatica e' impedita. Due i casi riconosciuti da `scripts/verifica_link.py` (campo `motivo_verifica`): `bot_block` — challenge anti-bot o captcha nel corpo della risposta, oppure stato di blocco (401, 403, 406, 409, 429, 503) — e `contenuto_non_analizzabile` — HTTP 200 con corpo troppo breve per contenere testo utile, tipica shell JavaScript. Non e' un rifiuto: uno store legittimo in whitelist che si difende dagli scraper non e' uno store morto. La voce resta nel registro con `esito_verifica: da_verificare_manualmente`, `motivo_verifica` valorizzato e `flag_verifica_manuale: true`; il buyer completa a mano i passaggi 2-4 e riporta l'esito nelle note. Il quality gate della modalita' materiale tratta queste voci come warning (stato GIALLO) e non applica il blocco sul punteggio, che in quel caso non e' probante. Codice di uscita 2 dello script.

`scartato` copre invece due condizioni diverse fra loro ma equivalenti nell'effetto: pagina inesistente o rimossa (400, 404, 410, 451, timeout, DNS) e store non idoneo (pagina leggibile e analizzata, requisiti non soddisfatti). La voce va sostituita con un'alternativa. Codice di uscita 1.

Il corpo della risposta viene conservato e analizzato **anche per le risposte di errore 4xx/5xx**: e' l'informazione che distingue la challenge anti-bot dalla pagina 404 reale, e nel rapporto ne viene riportato un estratto testuale (campo `estratto_corpo` del passaggio 1).

## Strategia di alternative

Per ogni voce non monopolista (il prodotto è disponibile presso più piattaforme), la skill registra almeno una seconda alternativa. La seconda alternativa è una voce separata nel registro YAML con il campo `alternativa_di: <id_voce_primaria>`.

La seconda alternativa serve a tre scopi: protezione contro out-of-stock improvviso al momento dell'acquisto, protezione contro variazioni di prezzo sostanziali fra primaria e secondaria, copertura geografica (se primaria è IT, alternativa europea offre fallback).

Quando la voce è monopolista (singola fonte di approvvigionamento) la skill segnala la condizione e annota `monopolista: true` nella voce. La condizione monopolista è da segnalare in deliverable perché aumenta il rischio per il lettore finale.

## Versionamento delle liste

Ogni versione di lista ha codice `l.x.y`. Le versioni formano un grafo orientato con un solo predecessore per nodo. `l.1.0` è la prima versione; `l.x.0` segnala ampliamento significativo (nuova categoria merceologica, nuovo deliverable, nuova destinazione); `l.x.y` con y>0 segnala approfondimento o correzione.

Lo SHA-256 dello snapshot YAML viene calcolato in chiusura versione e archiviato in DB. Le versioni passate restano navigabili attraverso la tabella `links_acquisto_versionati`.

## Chiusura della versione

La versione si chiude quando si verifica una delle tre condizioni: cap voci raggiunto, budget saturato, dichiarazione esplicita dell'operatore.

La chiusura formale richiede cinque azioni nell'ordine. Lancio di `build_registro.py --modalita materiale --versione l.x.y`. Lancio di `quality_gate.py --modalita materiale --versione l.x.y` con archiviazione del rapporto. Aggiornamento di `STATUS.md` del progetto chiamante. Aggiornamento del budget consumato. Commit Git delle modifiche se il progetto chiamante è versionato.

## Note finali

Il buyer professionale che opera questa skill è responsabile della catena di acquisto tracciabile del progetto. Ogni voce della lista è una promessa al lettore finale del deliverable: «questo prodotto è acquistabile, alla data X, presso piattaforma Y, al prezzo Z, con fattura W». La qualità della lista si misura sulla solidità delle verifiche di acquistabilità, sulla presenza di alternative, sulla puntualità del versionamento. Non sulla quantità di voci raccolte.

Fine protocollo di verifica acquistabilità, versione 1.0 (stato intermedio `da_verificare_manualmente` introdotto con la correzione post-collaudo del 2026-08-11).
