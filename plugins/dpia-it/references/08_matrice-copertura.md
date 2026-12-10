# Matrice di copertura dei contenuti di una DPIA — riferimento per la Modalità C (relazione specialistica)

**Scopo.** Separare il *contenuto* obbligatorio di una valutazione d'impatto dalla
*forma* del documento. Lo schema CNIL (template `dpia-template.md`) resta la forma
di riferimento della Modalità A; questa matrice è la lista di controllo dei contenuti
che qualunque DPIA deve esibire, indipendentemente dall'indice adottato (relazione in
quattro parti, schema CNIL in forma discorsiva, impianto ISO/ENISA, indice libero o
ereditato da una DPIA esistente).

**Fonti dei contenuti.** Regolamento (UE) 2016/679 (GDPR), art. 35, par. 1, 2, 3, 7,
8, 9, 10 e 11; art. 36, par. 1; considerando 76, 84, 90 e 94; Gruppo di lavoro
art. 29, *Linee guida in materia di valutazione d'impatto sulla protezione dei dati*,
WP 248 rev. 01, 4 ottobre 2017 (fatte proprie dall'EDPB il 25 maggio 2018),
allegato 2 «Criteri per una DPIA accettabile»; Garante per la protezione dei dati
personali, provv. 11 ottobre 2018, n. 467, allegato 1 (elenco delle tipologie di
trattamento soggette a DPIA); D.Lgs. 30 giugno 2003, n. 196 (Codice), artt. 2-sexies,
2-octies, 114; l. 20 maggio 1970, n. 300, art. 4; CNIL, *PIA 1: Methodology* e
*PIA 2: Templates*, ed. febbraio 2018 (per i contenuti non prescritti dalla norma ma
richiesti dalla metodologia di riferimento della skill).

**Avvertenza.** L'allegato 2 delle Linee guida WP 248 è una lista di criteri di
accettabilità, non un indice: ogni suo punto è qui trasposto in una riga con
identificativo stabile. Gli identificativi (C01…C45) non cambiano tra versioni della
skill: eventuali contenuti aggiunti in futuro ricevono numeri successivi, mai il
riuso di un numero dismesso.

## 1. Classi di obbligatorietà

| Classe | Significato | Trattamento nel quality gate (`dpia_tool.py copertura`) |
|---|---|---|
| **M** (obbligatorio) | Richiesto dalla norma o dall'allegato 2 WP 248 per qualunque DPIA. | Deve risultare «coperto». Stato «parziale» o «assente» = difetto bloccante. |
| **C** (condizionato) | Richiesto solo se ricorre la condizione indicata nella riga. | Deve risultare «coperto» oppure «non applicabile» con motivazione nella colonna Note. «Non applicabile» senza motivazione = difetto. |
| **R** (raccomandato) | Non prescritto, ma richiesto dalla metodologia CNIL, dalla prassi delle autorità o dalle regole della skill (tracciabilità, accountability). | Se «assente» genera un avviso, non un difetto bloccante. |

## 2. Stati di copertura

| Stato | Definizione operativa |
|---|---|
| `coperto` | Il contenuto minimo della riga è presente nel capitolo o nei capitoli indicati, in forma verificabile (non un rinvio generico). |
| `parziale` | È presente una parte del contenuto minimo; la colonna Note elenca ciò che manca. |
| `assente` | Nessun capitolo tratta il contenuto. |
| `non applicabile` | Ammesso solo per le righe di classe C; la colonna Note riporta il motivo (es. «nessun responsabile del trattamento designato»). |

## 3. Matrice dei contenuti

Legenda delle colonne: **ID** identificativo stabile; **Contenuto**; **Fonte**
(riferimento puntuale); **Classe**; **Contenuto minimo** (ciò che deve essere
presente perché lo stato sia `coperto`); **Indicatori di presenza** (termini o
strutture che lo strumento usa come euristica quando la mappa di copertura manca o
per proporre la mappa; non sostituiscono il giudizio del compilatore).

### 3.1 Blocco A — Inquadramento e obbligo di valutazione

| ID | Contenuto | Fonte | Classe | Contenuto minimo | Indicatori di presenza |
|---|---|---|---|---|---|
| C01 | Identificazione del trattamento e dei soggetti: denominazione del trattamento, titolare (e contitolari), responsabili designati, DPO | art. 4, nn. 7-8 GDPR; art. 26; art. 28; art. 37; art. 35, par. 7, lett. a | M | Denominazione univoca del trattamento; titolare con contatti istituzionali; elenco dei responsabili (o dichiarazione di assenza); DPO con contatti istituzionali (o motivo della mancata designazione) | «titolare del trattamento», «responsabile del trattamento», «DPO» / «responsabile della protezione dei dati», «contitolar» |
| C02 | Motivazione dell'obbligo di DPIA (triage): caso ex art. 35, par. 3; tipologie dell'elenco del Garante; criteri WP 248; esito | art. 35, par. 1, 3 e 4 GDPR; provv. Garante n. 467/2018, all. 1; WP 248 rev. 01, cap. III.B | M | Indicazione delle lettere dell'art. 35, par. 3 e/o delle tipologie dell'elenco (numerate) e/o dei criteri WP 248 che ricorrono; esito esplicito (DPIA obbligatoria / volontaria con motivo) | «art. 35», «par. 3», «elenco», «467/2018», «WP 248» / «WP248», «criteri», «obbligatori» |
| C03 | Natura, ambito, contesto e finalità del trattamento | cons. 90 GDPR; art. 35, par. 7, lett. a; WP 248, all. 2, punto 1 | M | Descrizione discorsiva che tocchi i quattro elementi: natura (che cosa si fa con i dati), ambito (estensione, volumi, platea), contesto (relazione titolare-interessati, aspettative ragionevoli, settore), finalità | «natura», «ambito», «contesto», «finalità» |
| C04 | Descrizione funzionale del trattamento: fasi, flussi, ciclo di vita del dato (raccolta → uso → conservazione → cancellazione) | art. 35, par. 7, lett. a; WP 248, all. 2, punto 1 («descrizione funzionale»); CNIL PIA 1, sez. 1.2 | M | Sequenza delle operazioni con i soggetti che le compiono; almeno un flusso descritto per ogni canale di ingresso e di uscita dei dati; momento della cancellazione | «ciclo di vita», «flusso», «fasi», «raccolta», «cancellazione», «processo», «modalità di utilizzo», «descrizione funzionale» |
| C05 | Categorie di dati personali e categorie di interessati, con evidenza delle categorie particolari (art. 9) e dei dati relativi a condanne penali e reati (art. 10) | art. 35, par. 7, lett. a; WP 248, all. 2, punto 1; art. 9 e art. 10 GDPR | M | Tabella o elenco: per ogni categoria di interessati le categorie di dati; marcatura esplicita di dati art. 9 e art. 10 (o dichiarazione della loro assenza) | «categorie di dati», «interessati», «art. 9», «art. 10», «particolari», «giudiziari» |
| C06 | Destinatari dei dati: comunicazioni a terzi, responsabili, altri titolari, diffusione | art. 35, par. 7, lett. a; WP 248, all. 2, punto 1 («destinatari»); art. 4, n. 9 | M | Per ogni destinatario (o categoria): ruolo (responsabile / titolare autonomo / autorità), dati comunicati, base della comunicazione; dichiarazione esplicita su eventuale diffusione | «destinatari», «destinatario», «comunicat», «diffus», «terzi», «accedono ai dati», «resi disponibili» |
| C07 | Periodi di conservazione per categoria di dati (compresi log e backup) | art. 35, par. 7, lett. a; WP 248, all. 2, punto 1 («periodo di conservazione»); art. 5, par. 1, lett. e | M | Durata espressa in termini verificabili (anni/giorni, decorrenza, evento di chiusura) per ogni categoria; durata dei log di accesso e dei backup se presenti | «conservazione», «conservati», «giorni», «anni», «decorren», «log», «backup» |
| C08 | Asset di supporto: hardware, software, reti, persone, supporti cartacei e canali di trasmissione; fornitori che li gestiscono | WP 248, all. 2, punto 1 («asset su cui poggiano i dati»); CNIL PIA 1, sez. 1.2 | M | Elenco degli asset con, per ciascuno, chi lo gestisce (interno / fornitore) e dove risiede (sede, data center, cloud e regione) | «asset», «infrastruttur», «server», «cloud», «applicativ», «rete», «cartace», «data center», «risorse di supporto», «piattaform», «portale», «interfacc» |
| C09 | Codici di condotta approvati, certificazioni, standard e policy di sicurezza presi a riferimento | art. 35, par. 8 GDPR; art. 40 e 42; WP 248, all. 2, punto 1 («codici di condotta») | C — se esistono codici di condotta approvati o certificazioni per il settore; in difetto, dichiarazione di assenza | Elenco dei riferimenti applicati con indicazione dell'organo che li ha approvati; oppure dichiarazione «nessun codice di condotta approvato ai sensi dell'art. 40 è applicabile» | «codice di condotta», «certificazion», «ISO», «standard», «policy», «linee guida» |
| C10 | Quadro normativo di settore che fonda o disciplina il trattamento (norme primarie, regolamenti, delibere, convenzioni) | art. 6, par. 3 GDPR; art. 35, par. 10; art. 2-ter Codice | C — obbligatorio quando la base giuridica è l'art. 6, par. 1, lett. c) o e); raccomandato negli altri casi | Citazione puntuale delle norme (atto, articolo, comma) con il nesso tra ciascuna e le operazioni di trattamento che giustifica; verifica ex art. 35, par. 10 se una DPIA è già stata svolta nel contesto dell'adozione della norma | «D.Lgs.», «decreto», «legge», «delibera», «regolamento», «art.», «comma» |

### 3.2 Blocco B — Necessità e proporzionalità (art. 35, par. 7, lett. b)

| ID | Contenuto | Fonte | Classe | Contenuto minimo | Indicatori di presenza |
|---|---|---|---|---|---|
| C11 | Finalità determinate, esplicite e legittime | art. 5, par. 1, lett. b GDPR; WP 248, all. 2, punto 2 | M | Ogni finalità enunciata in forma specifica (non «fini istituzionali» in genere); esclusione di finalità ulteriori incompatibili o loro valutazione ex art. 6, par. 4 | «finalità», «scopo», «compatibil» |
| C12 | Liceità: base giuridica ex art. 6 per ogni finalità; condizione ex art. 9, par. 2 per le categorie particolari; art. 10 e art. 2-octies Codice per i dati giudiziari; art. 2-sexies Codice per l'interesse pubblico rilevante | art. 6; art. 9, par. 2; art. 10 GDPR; artt. 2-sexies e 2-octies Codice; WP 248, all. 2, punto 2 | M (la parte su art. 9/10 è C: solo se tali dati sono trattati) | Per ogni finalità la lettera dell'art. 6, par. 1 invocata; per i dati art. 9 la lettera dell'art. 9, par. 2 e, se del caso, la disposizione nazionale; per i dati art. 10 la norma che autorizza | «base giuridica», «liceità», «art. 6», «art. 9», «art. 10», «2-sexies», «2-octies», «lett.» |
| C13 | Minimizzazione: adeguatezza, pertinenza e limitazione dei dati al necessario | art. 5, par. 1, lett. c GDPR; WP 248, all. 2, punto 2 | M | Giudizio per categoria di dati (perché serve) e indicazione dei dati esclusi o resi facoltativi; misure che impediscono la raccolta di dati eccedenti | «minimizzazion», «adeguati, pertinenti», «limitati», «necessari», «eccedent» |
| C14 | Limitazione della conservazione: giustificazione dei periodi di cui a C07 | art. 5, par. 1, lett. e GDPR; WP 248, all. 2, punto 2 | M | Per ogni durata la ragione (obbligo di legge con riferimento, termine prescrizionale, esigenza operativa) e la modalità di cancellazione o anonimizzazione a scadenza | «limitazione della conservazione», «termine», «prescrizion», «cancellazione», «anonimizzazion» |
| C15 | Esattezza e aggiornamento dei dati; gestione degli errori e dei disallineamenti | art. 5, par. 1, lett. d GDPR; CNIL PIA 1, sez. 2.1 | R | Procedure di verifica e correzione; indicazione di chi corregge i dati provenienti da terzi | «esattezza», «aggiornat», «errori», «rettific» |
| C16 | Giudizio complessivo di necessità e proporzionalità: alternative meno invasive considerate e bilanciamento tra finalità e ingerenza | art. 35, par. 7, lett. b GDPR; cons. 84; WP 248, all. 2, punto 2 | M | Almeno un'alternativa meno invasiva esaminata con il motivo della sua inidoneità (o la dichiarazione motivata che il trattamento è imposto dalla legge senza margini); giudizio esplicito di proporzionalità | «proporzional», «necessità», «alternativ», «meno invasiv», «bilanciament» |
| C17 | Informazione agli interessati (artt. 12, 13 e 14) | WP 248, all. 2, punto 2 | M | Dove e quando è resa l'informativa; contenuti essenziali; caso dell'art. 14 (dati non raccolti presso l'interessato) con termine di informazione o esenzione motivata | «informativa», «art. 13», «art. 14», «informati» |
| C18 | Diritto di accesso e portabilità (artt. 15 e 20) | WP 248, all. 2, punto 2 | M | Canale di ricezione delle richieste, termine di riscontro, modalità; applicabilità della portabilità (solo basi consenso/contratto e trattamento automatizzato) | «accesso», «portabilità», «art. 15», «art. 20», «richieste» |
| C19 | Rettifica e cancellazione (artt. 16, 17 e 19) | WP 248, all. 2, punto 2 | M | Procedura di rettifica e di cancellazione; limiti ex art. 17, par. 3 se invocati; notifica ai destinatari ex art. 19 | «rettifica», «cancellazione», «oblio», «art. 16», «art. 17», «art. 19» |
| C20 | Opposizione e limitazione (artt. 18, 19 e 21) | WP 248, all. 2, punto 2 | M | Applicabilità dell'opposizione alla base giuridica adottata; gestione della limitazione | «opposizione», «oppor», «limitazione del trattamento», «art. 18», «art. 21» |
| C21 | Consenso: modalità di acquisizione, prova e revoca | art. 7 GDPR; art. 8 (minori); CNIL PIA 1, sez. 2.2 | C — se almeno una finalità poggia sul consenso | Modalità di raccolta, registrazione della prova, meccanismo di revoca equivalente per facilità | «consenso», «revoca» |
| C22 | Rapporti con i responsabili del trattamento (art. 28): contratti, istruzioni, sub-responsabili, verifiche | art. 28 GDPR; WP 248, all. 2, punto 2 | C — se esistono responsabili; in difetto dichiarazione di assenza | Per ogni responsabile: atto ex art. 28, par. 3 (data o riferimento), sub-responsabili autorizzati, modalità di verifica (audit, attestazioni) | «responsabile del trattamento», «art. 28», «contratto», «sub-responsabil», «audit» |
| C23 | Trasferimenti verso paesi terzi o organizzazioni internazionali (capo V) | artt. 44-49 GDPR; WP 248, all. 2, punto 2 | C — se i dati sono trasferiti o accessibili da paesi terzi (compresi supporto e manutenzione remoti); in difetto dichiarazione di assenza | Paese, strumento di trasferimento (decisione di adeguatezza, clausole contrattuali tipo con riferimento, norme vincolanti d'impresa), valutazione d'impatto del trasferimento se richiesta | «trasferiment», «paesi terzi», «extra UE», «extra-UE», «adeguatezza», «clausole contrattuali» |
| C24 | Verifica della necessità di consultazione preventiva (art. 36) | art. 36, par. 1 GDPR; WP 248, all. 2, punto 2 e cap. III.E | M | Dichiarazione esplicita se, dopo le misure, residua un rischio elevato e dunque se la consultazione è dovuta; se dovuta, stato della consultazione | «consultazione preventiva», «art. 36», «Garante» |
| C25 | Processo decisionale automatizzato e profilazione (art. 22): logica, significato, conseguenze, intervento umano | art. 22; art. 13, par. 2, lett. f; art. 14, par. 2, lett. g GDPR | C — se il trattamento include decisioni automatizzate o profilazione | Descrizione della logica, dell'effetto sull'interessato, del diritto a ottenere l'intervento umano e a contestare | «automatizzat», «profilazion», «art. 22», «intervento umano» |
| C26 | Controllo a distanza dei lavoratori: accordo sindacale o autorizzazione ex art. 4 l. 300/1970; informativa ex art. 4, comma 3; divieti ex art. 8 l. 300/1970 e art. 113 Codice | art. 4 l. 300/1970; art. 114 Codice; provv. Garante n. 467/2018, all. 1, n. 5 (ove ricorra) | C — se gli interessati includono lavoratori e il trattamento consente, anche indirettamente, il controllo a distanza | Riferimento all'accordo o all'autorizzazione (data, soggetti) o ricostruzione dell'esenzione per strumenti di lavoro; conservazione dei log coerente con l'accordo | «art. 4», «300/1970», «Statuto», «accordo sindacale», «Ispettorato», «lavorator», «dipendent» |
| C27 | Protezione dei dati fin dalla progettazione e per impostazione predefinita (art. 25) | art. 25 GDPR; cons. 78 | R | Scelte di progettazione adottate (pseudonimizzazione, impostazioni predefinite restrittive, separazione dei ruoli) e momento in cui sono state compiute | «by design», «by default», «fin dalla progettazione», «impostazione predefinita», «art. 25» |

### 3.3 Blocco C — Rischi per i diritti e le libertà (art. 35, par. 7, lett. c)

| ID | Contenuto | Fonte | Classe | Contenuto minimo | Indicatori di presenza |
|---|---|---|---|---|---|
| C28 | Metrica del rischio dichiarata: scale di probabilità e gravità, regola di combinazione, soglie di accettabilità e soglia ex art. 36 | cons. 76 e 90 GDPR («valutazione oggettiva»); WP 248, all. 2, punto 3; ISO 31000:2018, cl. 6.4 | M | Nome della metrica (CNIL, ENISA, personalizzata); livelli con descrittore; regola di combinazione (matrice o formula); soglia oltre la quale il rischio residuo è «elevato» (cfr. `references/09_metriche-rischio.md`) | «metrica», «probabilità», «gravità» / «impatto» / «danno», «matrice», «livell», «scala» |
| C29 | Fonti di rischio (chi o che cosa può causare il danno), con la loro origine e particolarità | cons. 84 e 90 GDPR; WP 248, all. 2, punto 3; CNIL PIA 1, sez. 3.2 | M | Almeno le fonti umane interne, umane esterne e non umane esaminate (o escluse con motivo) | «fonti di rischio», «fonte», «minaccia interna», «attaccante», «personale autorizzato», «accidental» |
| C30 | Eventi temuti e impatti potenziali sugli interessati, almeno per: accesso illegittimo, modifica indesiderata, perdita o indisponibilità dei dati | WP 248, all. 2, punto 3; CNIL PIA 1, sez. 3.2 | M | I tre eventi affrontati ciascuno con gli impatti concreti per gli interessati (non per l'organizzazione) | «accesso illegittimo», «accesso non autorizzato», «modifica», «alterazion», «perdita», «indisponibilità», «impatti», «conseguenze per gli interessati» |
| C31 | Minacce (modalità con cui le fonti possono produrre gli eventi temuti) riferite agli asset di C08 | WP 248, all. 2, punto 3; CNIL PIA 3, basi di conoscenza | M | Per ogni evento temuto almeno una minaccia riferita a un asset specifico | «minacc», «vulnerabil», «scenario», «attacco», «errore umano», «guasto» |
| C32 | Stima di probabilità e gravità per ogni rischio, con motivazione, nella metrica dichiarata | cons. 90 GDPR; WP 248, all. 2, punto 3 | M | Per ogni evento temuto: livello di gravità con motivo, livello di probabilità con motivo, livello di rischio risultante; nessun rischio «stimato in blocco» senza distinguere gli eventi | tabelle con colonne di probabilità e gravità/impatto; «gravità», «probabilità», «rischio residuo», «rischio inerente» |
| C33 | Rischio residuo dopo le misure, accettabilità e verifica della soglia ex art. 36 | art. 36, par. 1 GDPR; WP 248, cap. III.E; CNIL PIA 1, sez. 3.2 | M | Per ogni rischio il livello residuo e il giudizio di accettabilità; dichiarazione esplicita se alcun rischio residuo supera la soglia «elevato» | «residuo», «accettabil», «art. 36», «elevato» |

### 3.4 Blocco D — Misure (art. 35, par. 7, lett. d)

| ID | Contenuto | Fonte | Classe | Contenuto minimo | Indicatori di presenza |
|---|---|---|---|---|---|
| C34 | Misure esistenti, tecniche e organizzative, a protezione dei dati (controllo accessi, cifratura, tracciamento, backup, formazione, procedure) | art. 32 GDPR; art. 35, par. 7, lett. d; WP 248, all. 2, punto 3 | M | Elenco delle misure in essere con indicazione dell'asset o del rischio cui si riferiscono; stato (attiva / in corso) | «misure», «cifratur», «autenticazion», «backup», «log», «formazion», «procedur», «controllo degli accessi» |
| C35 | Misure previste (piano d'azione): per ciascuna, responsabile e termine | art. 35, par. 7, lett. d GDPR; WP 248, all. 2, punto 3; CNIL PIA 1, sez. 4 | M (responsabile e termine: R con avviso se mancanti) | Elenco delle misure da attuare; per ciascuna il rischio trattato; responsabile (ruolo) e termine (data o milestone) | «misure previste», «piano d'azione», «piano di azione», «da attuare», «entro», «responsabile», «termine» |
| C36 | Collegamento esplicito tra misure (esistenti e previste) e rischi trattati, con effetto sul livello di rischio | WP 248, all. 2, punto 3 («misure previste per trattare tali rischi»); cons. 90 | M | Per ogni rischio di C32 l'indicazione delle misure che lo riducono e del livello residuo risultante (tabella o prosa riconducibile a ogni rischio) | «misure che riducono», «mitigazion», «tratta il rischio», «rischio trattato», «livello residuo», tabelle con colonne rischio/misure |
| C37 | Garanzie di conformità e dimostrabilità: registro dei trattamenti, procedure di gestione delle violazioni (artt. 33-34), audit, revisioni | art. 5, par. 2; art. 24; art. 30; artt. 33-34 GDPR; art. 35, par. 7, lett. d («meccanismi per garantire ... e dimostrare la conformità») | R | Riferimento alla voce del registro; procedura di notifica delle violazioni; controlli periodici | «registro dei trattamenti», «art. 30», «violazion», «data breach», «audit», «verifiche periodiche» |

### 3.5 Blocco E — Parti coinvolte, decisione e riesame

| ID | Contenuto | Fonte | Classe | Contenuto minimo | Indicatori di presenza |
|---|---|---|---|---|---|
| C38 | Parere del DPO | art. 35, par. 2 GDPR; art. 39, par. 1, lett. c; WP 248, all. 2, punto 4 | C — obbligatorio ove il DPO sia designato (sempre per autorità pubbliche e organismi pubblici ex art. 37, par. 1, lett. a); altrimenti dichiarazione motivata della mancata designazione | Testo del parere o sua sintesi fedele, data, eventuali raccomandazioni e loro recepimento | «parere del DPO», «parere del Responsabile della protezione», «RPD», «art. 35, par. 2» |
| C39 | Opinione degli interessati o dei loro rappresentanti, oppure motivazione documentata della mancata raccolta | art. 35, par. 9 GDPR; WP 248, all. 2, punto 4 e cap. III.D.c | M (nella forma «raccolta» o «non raccolta con motivo») | Modalità di consultazione ed esito; oppure ragione della mancata consultazione (segreto, sproporzione, impossibilità) e sue evidenze | «opinione degli interessati», «opinioni degli interessati», «rappresentanti», «art. 35, par. 9», «consultazione degli interessati», «sindacal» |
| C40 | Decisione del titolare: approvazione della DPIA e del piano, con data e sottoscrizione (o riferimento all'atto di approvazione) | art. 35, par. 1 GDPR; art. 24; CNIL PIA 1, sez. 4 | M | Esito (approvata / approvata con condizioni / respinta), data, ruolo di chi approva; se il documento non è firmato, riferimento all'atto che lo approva | «approva», «decisione del titolare», «firma», «sottoscri», «data» |
| C41 | Riesame: criteri (cambiamenti del trattamento, dei rischi, del contesto normativo), periodicità e responsabile | art. 35, par. 11 GDPR; WP 248, cap. III.C; cons. 90 | M | Periodicità (es. annuale) e almeno tre eventi che impongono il riesame anticipato; responsabile del riesame | «riesame», «revisione», «aggiornamento della DPIA», «periodic», «art. 35, par. 11» |
| C42 | Intestazione documentale: titolo, versione, data, redattori (ruoli), classificazione, base metodologica | art. 5, par. 2 e art. 24 GDPR (accountability); regole di tracciabilità della skill (R3.4) | M | Tabella di intestazione con i campi `Trattamento valutato`, `Titolare del trattamento`, `Versione del documento`, `Data`, `Redatto da`, `Classificazione`, `Base metodologica`, `Metrica del rischio` | tabella in testa al documento |
| C43 | Sintesi direzionale: oggetto, esito del triage, rischi principali, decisione, azioni prioritarie | CNIL PIA 2 (sommario); prassi | R | Mezza pagina leggibile da chi non legge il resto; nessuna informazione assente dal corpo | «sintesi», «executive summary», «in sintesi» |
| C44 | Competenze dei redattori e dei valutatori; metodo di lavoro (interviste, documenti esaminati, sopralluoghi) | art. 24 GDPR; WP 248, cap. III.D (coinvolgimento del DPO e delle funzioni competenti); prassi | R | Ruoli coinvolti e loro competenze; elenco delle fonti documentali interne consultate | «competenze», «redattori», «valutatori», «interviste», «documenti esaminati» |
| C45 | Pubblicazione o sintesi pubblica della DPIA (o decisione motivata di non pubblicare) | WP 248, cap. III.D.d («la pubblicazione non è obbligatoria ... il titolare dovrebbe considerare di pubblicare almeno parti») | R | Decisione sulla pubblicazione e, se positiva, quali parti | «pubblicazion», «sintesi pubblica», «trasparenza» |

## 4. Verifica di completezza della matrice rispetto alle fonti

Ogni punto dell'allegato 2 delle Linee guida WP 248 è coperto da almeno una riga:

| Punto dell'allegato 2 WP 248 | Righe |
|---|---|
| Descrizione sistematica: natura, ambito, contesto, finalità | C03 |
| Dati, destinatari, periodo di conservazione registrati | C05, C06, C07 |
| Descrizione funzionale | C04 |
| Asset su cui poggiano i dati | C08 |
| Codici di condotta approvati (art. 35, par. 8) | C09 |
| Finalità determinate, esplicite e legittime (art. 5, par. 1, lett. b) | C11 |
| Liceità (art. 6) | C12 |
| Dati adeguati, pertinenti, limitati (art. 5, par. 1, lett. c) | C13 |
| Durata di conservazione limitata (art. 5, par. 1, lett. e) | C14 |
| Informazione (artt. 12, 13, 14) | C17 |
| Accesso e portabilità (artt. 15, 20) | C18 |
| Rettifica e cancellazione (artt. 16, 17, 19) | C19 |
| Opposizione e limitazione (artt. 18, 19, 21) | C20 |
| Rapporti con i responsabili (art. 28) | C22 |
| Garanzie per i trasferimenti (capo V) | C23 |
| Consultazione preventiva (art. 36) | C24, C33 |
| Fonti di rischio | C29 |
| Impatti potenziali per accesso illegittimo, modifica, perdita | C30 |
| Minacce | C31 |
| Probabilità e gravità stimate | C28, C32 |
| Misure previste per trattare i rischi | C34, C35, C36 |
| Parere del DPO (art. 35, par. 2) | C38 |
| Opinione degli interessati (art. 35, par. 9) | C39 |

Ogni lettera dell'art. 35, par. 7 è coperta: lett. a) → C01, C03-C08; lett. b) →
C11-C16; lett. c) → C28-C33; lett. d) → C34-C37. I paragrafi 2, 9, 10 e 11 dell'art. 35
sono coperti rispettivamente da C38, C39, C10 e C41; l'art. 36 da C24 e C33; l'obbligo
di DPIA (par. 1, 3, 4 e provv. 467/2018) da C02.

## 5. Mappa di copertura: formato nel documento

Ogni DPIA in Modalità C contiene, come ultimo allegato, la **Mappa di copertura**,
tabella con intestazione esatta:

```
## Allegato — Mappa di copertura

| ID | Contenuto | Capitoli | Stato | Note |
|---|---|---|---|---|
| C01 | Identificazione del trattamento e dei soggetti | I.1 | coperto | |
| C22 | Rapporti con i responsabili (art. 28) | II.10 | non applicabile | nessun responsabile designato |
```

Regole:

1. La colonna **ID** riporta tutti gli identificativi C01…C45, nessuno escluso;
   l'ordine è libero ma si raccomanda quello della matrice.
2. La colonna **Capitoli** elenca, separati da virgola, i capitoli che trattano il
   contenuto, con la **chiave di capitolo**: per una relazione in parti, numero
   romano della parte e numero del capitolo (`II.7`); per un indice numerato senza
   parti, il numero del capitolo (`3.2`); in alternativa il titolo esatto del
   capitolo tra virgolette («"Liceità del trattamento"»). Lo strumento verifica che
   ogni chiave corrisponda a un'intestazione Markdown esistente e non vuota.
3. La colonna **Stato** ammette solo i valori di cui al par. 2.
4. La colonna **Note** è obbligatoria per `parziale` e `non applicabile`.
5. La chiave di capitolo è ricavata dall'intestazione Markdown così: le intestazioni
   di primo livello che iniziano con `Parte` seguito da numero romano definiscono la
   parte corrente; le intestazioni successive che iniziano con un numero (`7.`,
   `7 `, `7)`) ricevono la chiave `<parte>.<numero>`; in assenza di parti, la chiave è
   il numero così come scritto (`3.2`). Un'intestazione di primo livello che non
   inizia con `Parte` (es. `# Allegati`) chiude la parte corrente. Le intestazioni
   non numerate sono referenziabili solo per titolo. La chiave riservata
   `"Intestazione"` designa la tabella di intestazione posta sotto il titolo del
   documento (contenuto C42).

Quando la mappa manca, `dpia_tool.py copertura --proponi` genera una proposta
basata sugli indicatori di presenza e sui titoli dei capitoli; la proposta va
**confermata dal compilatore** riga per riga prima di essere inserita nel documento:
gli indicatori lessicali segnalano la presenza di termini, non la presenza del
contenuto minimo.

## 6. Uso della matrice nelle tre modalità della skill

- **Modalità A** (template CNIL): la copertura è garantita dalla struttura del
  template; la mappa può essere generata automaticamente (`copertura --da-template`)
  per allegarla alla DPIA quando il destinatario la richiede.
- **Modalità B** (triage): usa solo C02.
- **Modalità C** (relazione specialistica): la matrice è il criterio di completezza;
  la mappa è obbligatoria e verificata nel quality gate insieme alla metrica
  dichiarata (C28) e ai controlli di coerenza interna.
