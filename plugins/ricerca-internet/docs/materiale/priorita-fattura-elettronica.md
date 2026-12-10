---
titolo: Priorità della fattura elettronica italiana
skill: ricerca-internet (modalità materiale)
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Priorità della fattura elettronica italiana

## Sintesi del quadro normativo

La fattura elettronica in Italia è disciplinata da quattro provvedimenti principali. Il D.M. 17 giugno 2014 ha definito gli aspetti tecnici. Il D.Lgs. 5 agosto 2015 n. 127 ha introdotto la fattura elettronica obbligatoria fra soggetti privati a decorrere dal 1 gennaio 2019. Il D.L. 8 aprile 2022 n. 36 (Decreto PNRR-2, convertito con L. 79/2022, art. 18) ha esteso l'obbligo ai forfettari: dal 1° luglio 2022 per i soggetti con ricavi o compensi superiori a 25.000 euro nel 2021, e dal 1° gennaio 2024 per tutti gli altri. La L. 30 dicembre 2024 n. 207 (Legge di Bilancio 2025) non è intervenuta sulla fattura elettronica: in materia di forfettari ha soltanto innalzato, per il solo anno 2025, da 30.000 a 35.000 euro la soglia di redditi di lavoro dipendente e assimilati quale causa di esclusione dal regime (🟢 verificato 2026-08-06).

Il Sistema di Interscambio (SdI) gestito da Sogei e Agenzia delle Entrate è il canale obbligatorio di trasmissione. Le fatture elettroniche italiane sono in formato FatturaPA versione 1.2.2, trasmesse tramite SdI, identificate dal codice destinatario o PEC del cessionario/committente.

## Implicazioni per la skill

L'acquirente con partita IVA italiana che vuole portare un acquisto in ammortamento o in detrazione IVA ha bisogno di fattura elettronica al SdI emessa dal venditore. La skill privilegia gli store che emettono fattura elettronica IT certificata.

L'acquirente consumatore (codice fiscale, no partita IVA) ha diritto allo scontrino fiscale o alla fattura elettronica se richiesta esplicitamente. La fattura elettronica al SdI a codice destinatario consumer di default `0000000` è ammessa.

L'acquirente con partita IVA UE non italiana ha diritto a fattura non imponibile per cessione intracomunitaria (art. 41 D.L. 331/1993) se il venditore italiano verifica il numero VIES e procede correttamente; l'acquirente UE assolve l'IVA nel proprio paese con il meccanismo del reverse charge (per l'ordinamento italiano: integrazione e registrazione ex artt. 46-47 D.L. 331/1993) (🟢 verificato 2026-08-06).

## Tre regimi di fattura ammessi nella skill

Il campo `fattura_disponibile` della voce di lista materiali assume uno dei tre valori del vocabolario chiuso.

### elettronica_it

Fattura elettronica italiana al SdI in formato FatturaPA. Si applica quando il venditore ha partita IVA italiana operante ed emette la fattura su richiesta. Stato di certificazione: piena. Il valore di registrazione contabile è immediato. Il valore probatorio è massimo. Le piattaforme italiane della whitelist (tier 1) emettono di norma fattura elettronica IT su richiesta dell'acquirente.

### altra_fattura

Fattura comunitaria o internazionale non al SdI. Si applica quando il venditore non ha partita IVA italiana (tipicamente venditore UE o extra-UE) e emette fattura nel formato del suo paese. Per acquirente italiano consumatore: la fattura ha valore probatorio ma non valore di registrazione automatica al SdI. Per acquirente con partita IVA italiana: la fattura va registrata manualmente con codice IVA reverse charge (se UE) o con integrazione doganale (se extra-UE).

Piattaforme della whitelist tier 2 emettono fattura del paese di stabilimento del venditore. Piattaforme della whitelist tier 3 emettono commercial invoice in lingua inglese.

### nessuna

Nessuna fattura formale emessa. Si applica a venditori privati su marketplace (alcuni venditori privati su eBay, Subito, Vinted), a piccole piattaforme che non hanno partita IVA verificabile, ad acquisti a banco senza richiesta esplicita di fattura. Il valore probatorio è limitato allo scontrino o all'ordine email. La voce con `fattura_disponibile = nessuna` viene accettata in lista solo se il piano di approvvigionamento ammette esplicitamente «nessuna fattura ammessa».

## Filtro nel piano di approvvigionamento

La quinta domanda del piano di approvvigionamento chiede i requisiti di fattura. Le risposte ammesse sono tre:

«elettronica IT obbligatoria»: solo voci con `fattura_disponibile = elettronica_it` entrano in lista. Tipico per acquirenti business con partita IVA italiana.

«altra fattura accettabile»: voci con `fattura_disponibile` in `{elettronica_it, altra_fattura}` entrano in lista. Tipico per acquirenti business con possibilità di gestire integrazione contabile, o per consumer che vogliono comunque fattura.

«nessuna fattura ammessa»: voci con qualsiasi valore di `fattura_disponibile` entrano. Tipico per consumer privati che cercano il miglior prezzo senza vincoli fiscali.

Il filtro è applicato da `build_registro.py --modalita materiale --filter fattura_min={valore}` dove `valore` è il livello minimo accettato.

## Verifica della partita IVA italiana del venditore

La skill verifica la presenza di partita IVA italiana del venditore tramite tre vie. Prima via: presenza nei dati legali in footer del sito (partita IVA dichiarata in formato `IT12345678901`). Seconda via: interrogazione del servizio Agenzia delle Entrate per verifica numero IVA. Terza via: presenza nella whitelist tier 1 della skill (lista verificata dal titolare della skill).

Quando la dichiarazione di partita IVA è ambigua o non verificabile, la voce viene segnalata con `flag_verifica_iva_manuale` e l'operatore decide.

## Avvertenza sul reverse charge intracomunitario

Per acquirente con partita IVA italiana che acquista da venditore con partita IVA in altro paese UE, l'IVA non si applica nella fattura del venditore se questi verifica preventivamente il numero VIES dell'acquirente: l'operazione è un acquisto intracomunitario ex art. 38 D.L. 331/1993 e l'acquirente italiano assolve l'IVA con integrazione e registrazione della fattura ai sensi degli artt. 46-47 D.L. 331/1993 (il riferimento all'art. 41 D.P.R. 633/1972, citato nella versione 1.0, era errato: norma abrogata dal D.Lgs. 471/1997 ed estranea agli scambi intracomunitari) (🟢 verificato 2026-08-06). L'acquirente italiano integra la fattura con IVA nazionale e la registra come operazione passiva intracomunitaria (autofattura interna in regime di reverse charge).

In pratica: una partita IVA italiana che acquista da Conrad.de comunica il proprio numero IVA al checkout; Conrad.de verifica VIES e fattura senza IVA tedesca; lo studio del commercialista italiano integra la fattura con IVA al 22% e registra il reverse charge.

Quando la partita IVA italiana non viene comunicata o non viene verificata, la fattura tedesca include IVA tedesca al 19% (Mehrwertsteuer). L'IVA tedesca è recuperabile via VAT refund (Direttiva 2008/9/CE) con procedura amministrativa pesante; di norma l'acquirente preferisce evitare e fornire il numero IVA al checkout.

## Implementazione nella skill

Lo script `verifica_link.py` esegue il terzo passaggio (fattura emessa) e popola il campo `fattura_disponibile` della voce. Lo script `classifica_piattaforma.py` consulta la whitelist e ritorna il tier e la dichiarazione attesa di fattura. Lo script `build_registro.py --modalita materiale` applica il filtro `fattura_min` dichiarato nel piano.

Fine documento priorità fattura elettronica, versione 1.0.1.
