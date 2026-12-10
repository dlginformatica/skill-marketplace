# Profilo "Ufficio IT" — conservazione dei log e controllo a distanza: riferimento verificato

Tutte le citazioni di questo file sono state verificate sulle fonti indicate nella
colonna "Verifica". Data di verifica: 5 ottobre 2026 (lettura diretta delle pagine
di garanteprivacy.it, normattiva.it, agid.gov.it, acn.gov.it, edpb.europa.eu; dove la
fonte primaria non era leggibile è indicata la fonte secondaria usata).
Questo file alimenta la funzione `log-compliance` di `scripts/dpia_tool.py`: le
regole operative della sezione D sono quelle che lo strumento applica.

## A. Perché i log sono un problema di DPIA

I log (registrazioni di eventi di sistemi, reti, applicazioni, posta elettronica,
videosorveglianza) contengono quasi sempre dati personali: identificativi di utenti,
indirizzi IP, orari, operazioni compiute. Per gli uffici di gestione IT essi
rilevano in tre direzioni, che il profilo tiene distinte:

1. **Obblighi di conservazione minima** imposti da provvedimenti di settore
   (amministratori di sistema, dossier sanitario, perimetro cibernetico): qui il
   rischio è conservare troppo poco.
2. **Limiti di conservazione massima** derivanti dal principio di limitazione
   (art. 5, par. 1, lett. e) GDPR) e dai provvedimenti del Garante in materia di
   lavoro: qui il rischio è conservare troppo, e il Garante lo sanziona.
3. **Controllo a distanza dei lavoratori**: quando dal log "derivi anche la
   possibilità di controllo a distanza dell'attività dei lavoratori", la raccolta è
   lecita solo con le garanzie dell'art. 4 della l. 300/1970 (accordo sindacale o
   autorizzazione dell'Ispettorato), salvo che si tratti di strumenti di lavoro o di
   registrazione delle presenze (art. 4, comma 2) e sempre con l'informativa del
   comma 3.

Nella DPIA i log compaiono nella Fase 2 (tabella dei dati e asset), nella Fase 4
(misura "tracciabilità") e nella Fase 5 (i log sono insieme una misura di sicurezza
e una fonte di rischio per accesso illegittimo). Il profilo aggiunge un inventario
dedicato (Allegato D del documento) e il controllo automatico di conformità.

## B. Tabella dei riferimenti verificati

| N. | Riferimento (estremi completi) | Contenuto rilevante per i log | Verifica |
|---|---|---|---|
| B1 | Garante, provv. generale 27 novembre 2008, "Misure e accorgimenti prescritti ai titolari dei trattamenti effettuati con strumenti elettronici relativamente alle attribuzioni delle funzioni di amministratore di sistema", doc. web n. 1577499, GU n. 300 del 24 dicembre 2008; modificato dal provv. 25 giugno 2009, doc. web n. 1626595, GU n. 149 del 30 giugno 2009 | Punto 2, lett. f) "Registrazione degli accessi": sistemi idonei alla registrazione degli accessi logici (autenticazione informatica) degli amministratori di sistema; le registrazioni (access log) devono avere completezza, inalterabilità e possibilità di verifica dell'integrità, comprendere riferimenti temporali e descrizione dell'evento, ed essere conservate "per un congruo periodo, non inferiore a sei mesi". Punto 2, lett. e): verifica dell'operato degli amministratori con cadenza almeno annuale. La modifica del 2009 non tocca la lett. f) | Verificato su fonte primaria (testo del provvedimento e della modifica) |
| B2 | Garante, provv. 6 giugno 2024, n. 364, "Documento di indirizzo. Programmi e servizi informatici di gestione della posta elettronica nel contesto lavorativo e trattamento dei metadati", doc. web n. 10026277 (versione aggiornata; sostituisce la versione del 21 dicembre 2023, n. 642, doc. web n. 9978728, la cui efficacia era stata sospesa dal provv. 22 febbraio 2024, n. 127, doc. web n. 9987885) | Par. 3: la raccolta e conservazione dei soli metadati/log necessari al funzionamento dell'infrastruttura di posta può essere effettuata "di norma, per un periodo limitato a pochi giorni; a titolo orientativo, tale conservazione non dovrebbe comunque superare i 21 giorni". Estensione solo "in presenza di particolari condizioni che ne rendano necessaria l'estensione, comprovando adeguatamente" le specificità tecniche e organizzative (accountability). La conservazione generalizzata per un lasso di tempo più esteso "potendo comportare un indiretto controllo a distanza dell'attività dei lavoratori, richiede l'esperimento delle garanzie previste dall'art. 4, comma 1" della l. 300/1970. La versione 2023 prevedeva 7 giorni estensibili di 48 ore: superata | Verificato su fonte primaria (entrambe le versioni). Pubblicazione in GU della versione 2024: [FONTE DA VERIFICARE] |
| B3 | Garante, "Lavoro: le linee guida del Garante per posta elettronica e internet", deliberazione n. 13 del 1° marzo 2007, doc. web n. 1387522, GU n. 58 del 10 marzo 2007 | Par. 3: disciplinare interno chiaro e pubblicizzato. Par. 4: vietati i sistemi preordinati al controllo a distanza, tra cui la registrazione sistematica dei dati esteriori dei messaggi "al di là di quanto tecnicamente necessario" e la memorizzazione sistematica delle pagine web visualizzate. Par. 5.2, lett. a): per la navigazione preferire trattamenti anonimi o aggregati (log del traffico web "su base collettiva o per gruppi sufficientemente ampi di lavoratori"). Par. 6.1: graduazione dei controlli (prima aggregati, poi avviso generalizzato, solo in caso di anomalie controlli individuali; esclusi controlli prolungati, costanti o indiscriminati). Par. 6.2: cancellazione periodica e automatica (rotazione dei log); conservazione temporanea solo per finalità specifica, comprovata e per tempo predeterminato; prolungamento eccezionale per esigenze tecniche o di sicurezza particolari, difesa in giudizio, richiesta dell'autorità giudiziaria o di polizia giudiziaria. Nessuna durata numerica | Verificato su fonte primaria |
| B4 | Legge 20 maggio 1970, n. 300 (GU n. 131 del 27 maggio 1970), art. 4, come sostituito dall'art. 23 del D.Lgs. 14 settembre 2015, n. 151 (testo vigente, con i riferimenti all'Ispettorato nazionale del lavoro) | Comma 1: impianti audiovisivi e altri strumenti "dai quali derivi anche la possibilità di controllo a distanza dell'attività dei lavoratori" impiegabili esclusivamente per esigenze organizzative e produttive, sicurezza del lavoro e tutela del patrimonio aziendale, previo accordo collettivo con RSU o RSA (o con le associazioni comparativamente più rappresentative per imprese pluri-localizzate); in mancanza, autorizzazione della sede territoriale dell'Ispettorato nazionale del lavoro (o della sede centrale). Comma 2: il comma 1 non si applica agli strumenti utilizzati dal lavoratore per rendere la prestazione e agli strumenti di registrazione degli accessi e delle presenze. Comma 3: le informazioni raccolte ai sensi dei commi 1 e 2 sono utilizzabili a tutti i fini connessi al rapporto di lavoro a condizione di adeguata informazione sulle modalità d'uso degli strumenti e di effettuazione dei controlli e nel rispetto del D.Lgs. 196/2003 | Verificato su fonte primaria (Normattiva, testo vigente) |
| B5 | D.Lgs. 30 giugno 2003, n. 196, art. 114 "Garanzie in materia di controllo a distanza" (testo vigente dal 19 settembre 2018) | "Resta fermo quanto disposto dall'articolo 4 della legge 20 maggio 1970, n. 300." Collegamento normativo fra Codice privacy e Statuto dei lavoratori; violato insieme all'art. 113 nei provvedimenti sanzionatori B10 | Verificato su fonte primaria (Normattiva) |
| B6 | D.Lgs. 196/2003, art. 132 "Conservazione di dati di traffico per altre finalità" (testo vigente dal 30 gennaio 2026) e legge 20 novembre 2017, n. 167, art. 24 (GU n. 277 del 27 novembre 2017) | Obblighi del **fornitore** di servizi di comunicazione elettronica accessibili al pubblico (ambito del Titolo X, art. 121): traffico telefonico 24 mesi; traffico telematico (esclusi i contenuti) 12 mesi; chiamate senza risposta 30 giorni (comma 1-bis); 72 mesi per i reati di cui agli artt. 51, comma 3-quater, e 407, comma 2, lett. a) c.p.p. (art. 24 l. 167/2017, richiamato dal comma 5-bis). **Non si applica ai datori di lavoro in quanto tali**: non è una base per conservare i log aziendali | Verificato su fonte primaria (Normattiva) |
| B7 | AgID, circolare 18 aprile 2017, n. 2/2017, "Misure minime di sicurezza ICT per le pubbliche amministrazioni", GU n. 103 del 5 maggio 2017 (sostituisce la circolare n. 1/2017) | Allegato 1 (ABSC): 5.1.2 (livello minimo) "Utilizzare le utenze amministrative solo per effettuare operazioni che ne richiedano i privilegi, registrando ogni accesso effettuato"; 5.1.4 (alto) registrazione delle azioni delle utenze amministrative; 5.4.1 (standard) tracciare aggiunta/soppressione di utenze amministrative; 5.5.1 (standard) tracciare i tentativi falliti di accesso con utenze amministrative; 8.1.3 (standard) eventi inviati a repository centrale (syslog) stabilmente archiviati; 1.3.1 (standard) logging del server DHCP. **Nessuna durata minima di conservazione dei log** | Verificato sul PDF ufficiale AgID che riproduce la GU |
| B8 | D.Lgs. 4 settembre 2024, n. 138 (recepimento della direttiva NIS 2), GU n. 230 del 1° ottobre 2024, artt. 24 e 25; ACN, determinazione del Direttore generale n. 164179 del 14 aprile 2025 ("specifiche di base", in vigore dal 30 aprile 2025), Allegato 1 (soggetti importanti) misura 3.4.2 e Allegato 2 (soggetti essenziali) misura 3.4.4, PR.PS-04 | Art. 24: misure di gestione dei rischi (elenco minimo lett. a)-l)), senza menzione esplicita dei log. Art. 25, comma 5: pre-notifica entro 24 ore, notifica entro 72 ore, relazione finale entro un mese dalla notifica. Misura PR.PS-04: registrazione di tutti gli accessi da remoto e con privilegi amministrativi; conservazione sicura e possibilmente centralizzata dei log necessari al monitoraggio degli eventi di sicurezza; **tempistiche di conservazione definite e documentate** in base alla valutazione del rischio (ID.RA-05); procedure documentate. Nessuna durata numerica: la durata deve essere decisa e scritta dal soggetto. Termini di adeguamento (Guida alla lettura ACN, settembre 2025): misure di base entro 18 mesi e notifiche entro 9 mesi dalla comunicazione di inserimento nell'elenco NIS | Verificato su fonte primaria (Normattiva e allegati ACN); termini 18/9 mesi verificati su fonte secondaria (copia della Guida ACN) |
| B9 | Garante, provvedimento in materia di videosorveglianza, 8 aprile 2010, doc. web n. 1712680, GU n. 99 del 29 aprile 2010; FAQ del Garante sulla videosorveglianza (comunicato 5 dicembre 2020, doc. web n. 9497843); EDPB, Linee guida 3/2019 sul trattamento di dati personali attraverso dispositivi video, versione 2.0 del 29 gennaio 2020 | Provv. 2010, par. 3.4: conservazione "limitata a poche ore o, al massimo, alle ventiquattro ore successive alla rilevazione", salve esigenze di festività/chiusura o richiesta investigativa; per peculiari esigenze tecniche o particolare rischiosità (es. banche) un tempo più ampio che "non debba comunque superare la settimana"; per i Comuni e la sicurezza urbana sette giorni (art. 6, comma 8, D.L. 23 febbraio 2009, n. 11, richiamato nelle FAQ). **Il termine di 72 ore non compare nel provvedimento del 2010**: compare nelle FAQ 2020 (n. 5) e nelle Linee guida EDPB 3/2019, par. 121: più lungo è il periodo, "soprattutto se superiore a 72 ore", più argomentata deve essere l'analisi; 24 ore di regola sufficienti; proroga per fine settimana/festività o per richiesta dell'autorità giudiziaria o di polizia giudiziaria (FAQ n. 6) | Verificato su fonte primaria (tutti e tre gli atti) |
| B10 | Garante, provvedimenti sanzionatori: Regione Lazio, 1° dicembre 2022, n. 409, doc. web n. 9833530 (100.000 EUR; metadati di posta conservati circa 180 giorni senza informativa né garanzie art. 4); Ambiente 2000 S.r.l., 12 dicembre 2024, n. 771, doc. web n. 10096474 (20.000 EUR e divieto; disciplinare con registrazione di log di posta, internet, rete e telefonia); Regione Lombardia, 29 aprile 2025, n. 243, doc. web n. 10134221 (50.000 EUR; log di navigazione 12 mesi e metadati di posta 90 giorni senza accordo sindacale); Sicuritalia S.p.A., 9 ottobre 2025, n. 613, doc. web n. 10185435 (500.000 EUR e divieto; log di posta e navigazione 6 mesi) | Linea costante: conservazione dei log di posta e navigazione oltre il necessario tecnico, senza accordo sindacale o autorizzazione, viola gli artt. 5, par. 1, lett. a), c), e), e 88 GDPR e gli artt. 113-114 del Codice; il Garante applica il limite orientativo dei 21 giorni (B2) e richiede le garanzie dell'art. 4, comma 1, per durate superiori | Verificato su fonte primaria (quattro provvedimenti) |
| B11 | D.P.C.M. 14 aprile 2021, n. 81, GU n. 138 dell'11 giugno 2021 (perimetro di sicurezza nazionale cibernetica), Allegato B, misura 3.6.1 PR.PT-1 e misura 3.5.2 PR.MA-2 | "I log sono conservati in modo sicuro, possibilmente centralizzato, per **almeno 24 mesi**"; documento di dettaglio su politiche, processi e tecnologie per integrità e disponibilità dei log; i log delle sessioni remote custoditi su sistemi separati e non accessibili dalle utenze remote. **Ambito limitato ai soggetti inclusi nel perimetro**, non alle PA in generale | Estremi verificati su Normattiva; testo dell'Allegato B verificato su riproduzione della GU ospitata da fonte secondaria |
| B12 | Garante, "Linee guida in materia di Dossier sanitario", 4 giugno 2015, n. 331, doc. web n. 4084632, GU n. 164 del 17 luglio 2015, Allegato A, par. 7, lett. b) e c) | Registrazione in file di log degli accessi e delle operazioni sul dossier (identificativo dell'incaricato, data e ora, postazione, identificativo del paziente, tipologia dell'operazione, incluse le consultazioni); log "conservati per un periodo **non inferiore a 24 mesi** dalla data di registrazione dell'operazione"; sistemi di audit log | Verificato su fonte primaria |

## C. Riferimenti non inclusi nelle regole automatiche

- **Codice privacy, art. 2-septies** (misure di garanzia per dati genetici, biometrici e
  relativi alla salute): rilevante per i log dei sistemi sanitari oltre il dossier;
  le misure del Garante adottate in attuazione non sono state verificate in questa
  sessione: [FONTE DA VERIFICARE].
- **FAQ del Garante sugli amministratori di sistema** (n. 9: "cosa si intende per
  access log"): verificato solo il titolo su fonte secondaria; il contenuto non è
  stato letto: [FONTE DA VERIFICARE].
- **Contratti collettivi di settore** con clausole sui controlli a distanza: variano
  per comparto e non sono censiti qui; il compilatore li indica nell'inventario.

## D. Regole operative applicate dalla funzione `log-compliance`

Ogni riga dell'inventario dei log (Allegato D del documento, template
`templates/profilo-it-inventario-log.md`) è classificata per **categoria** e
valutata con queste regole. Le durate sono espresse in giorni (1 mese = 30 giorni,
1 anno = 365 giorni, convenzione dello strumento, dichiarata nell'output).

| Categoria (valore della colonna "Categoria") | Regola | Esito e riferimento |
|---|---|---|
| `ads` — access log degli amministratori di sistema | durata ≥ 180 giorni | < 180: DIFFORME (sotto il minimo, B1); ≥ 180: CONFORME; verificare completezza/inalterabilità (non misurabile automaticamente) |
| `posta` — metadati/log della posta elettronica dei lavoratori | durata ≤ 21 giorni, oppure > 21 con garanzie art. 4, comma 1 (accordo o autorizzazione) | ≤ 21: CONFORME (B2); > 21 con garanzie e motivazione: CONFORME CON CONDIZIONI; > 21 senza garanzie: DIFFORME (B2, B10) → proposta di accordo sindacale |
| `navigazione` — log di navigazione internet/proxy riferibili a singoli lavoratori | log aggregati/anonimi: nessun limite numerico (B3); log individuali: stesso trattamento della posta per analogia applicata dal Garante nei provvedimenti B10 | individuale > 21 giorni senza garanzie: DIFFORME; individuale ≤ 21: CONFORME CON CONDIZIONI (graduazione dei controlli, B3 par. 6.1); aggregato: CONFORME |
| `videosorveglianza` — immagini e metadati di videosorveglianza | ≤ 24 ore (1 giorno): CONFORME; 2-3 giorni: CONFORME CON CONDIZIONI (motivazione, B9 FAQ 5); 4-7 giorni: CONFORME CON CONDIZIONI (argomentazione rafforzata; per la sicurezza urbana comunale 7 giorni ex art. 6, comma 8, D.L. 11/2009); > 7 giorni: DIFFORME salvo norma specifica indicata nella colonna "Base" | B9 |
| `dossier-sanitario` — log degli accessi al dossier sanitario | durata ≥ 730 giorni | < 730: DIFFORME (sotto il minimo, B12) |
| `perimetro` — log dei soggetti del perimetro di sicurezza nazionale cibernetica | durata ≥ 730 giorni | < 730: DIFFORME (sotto il minimo, B11) |
| `nis2` — log di sicurezza di soggetti NIS 2 | durata definita e documentata (qualsiasi valore numerico) | durata assente o "indefinita": DIFFORME (B8, PR.PS-04); definita: CONFORME CON CONDIZIONI (documentazione della valutazione del rischio) |
| `traffico-fornitore` — dati di traffico di un fornitore di comunicazioni elettroniche | telematico 365 giorni; telefonico 730; chiamate senza risposta 30 | scostamenti: DIFFORME (B6). Categoria non applicabile ai datori di lavoro: se usata da un'organizzazione non fornitore, l'esito è NON VALUTABILE con avvertenza |
| `applicativo`, `sistema`, `rete`, `altro` — log applicativi, di sistema operativo, di rete non riconducibili alle categorie precedenti | durata definita e finita; se "controllo a distanza possibile" = sì e lo strumento non è di lavoro, servono garanzie art. 4, comma 1 | durata indefinita/illimitata: DIFFORME (art. 5, par. 1, lett. e) GDPR; B3 par. 6.2); controllo possibile senza garanzie: DIFFORME (B4) → proposta di accordo; altrimenti CONFORME CON CONDIZIONI (durata da motivare in Fase 2) |

Regola trasversale: se la colonna "Controllo a distanza possibile" vale `sì` e la
colonna "Garanzie art. 4" vale `nessuna`, e lo strumento non rientra nel comma 2
(colonna "Strumento di lavoro" = `no`), l'esito è DIFFORME per difetto di garanzie
indipendentemente dalla durata, e la funzione propone il testo dell'accordo
sindacale (`templates/accordo-sindacale-art4.md`) elencando i servizi interessati.
Se la colonna "Strumento di lavoro" vale `sì`, la raccolta è lecita ex comma 2 ma
resta l'obbligo di informativa del comma 3 e il limite di conservazione del
"necessario tecnico" (B2, B3): l'esito è CONFORME CON CONDIZIONI con l'indicazione
dell'informativa.

## E. Che cosa l'accordo sindacale deve contenere (per il template)

Dal combinato di B2, B3, B4 e B10, un accordo ex art. 4, comma 1, su log e metadati
che il Garante possa ritenere adeguato indica almeno: le finalità ammesse (fra le
tre del comma 1); gli strumenti e i log interessati, con i dati registrati; la
durata di conservazione per ciascun log e la motivazione tecnica; chi può accedere,
con quale procedura e con quale tracciamento; la graduazione dei controlli (prima
aggregati, poi individuali solo su anomalia); il divieto di uso per finalità
diverse e, in particolare, per il controllo della prestazione; le modalità
dell'informativa ai lavoratori (comma 3); la durata dell'accordo e il riesame. Il
template `templates/accordo-sindacale-art4.md` è costruito su questo elenco e va
sempre negoziato con le rappresentanze: la skill ne propone la base, non lo
sostituisce.
