# 16 — Privacy operativa: data breach, ruoli, registri, DPIA, sanzioni, pseudonimizzazione

Completa il rif. 03 §7 sul piano operativo. Ogni norma va verificata secondo rif. 01; i provvedimenti del Garante si citano per numero di docweb e data.

## 1. Ruoli e accountability

Titolare (art. 24 GDPR: misure tecniche e organizzative, accountability); CONTITOLARI art. 26 (accordo interno con contenuto essenziale disponibile agli interessati); RESPONSABILE art. 28 — il DPA è obbligatorio e ha contenuti minimi tassativi (art. 28, par. 3: materia, durata, natura e finalità, tipo di dati, categorie di interessati, obblighi: istruzioni documentate, riservatezza, misure ex art. 32, sub-responsabili autorizzati, assistenza al titolare, cancellazione/restituzione, audit) — il compliance check (rif. 15 §3) li usa come matrice; sub-responsabili (autorizzazione scritta generale o specifica); persone autorizzate ex art. 29 e art. 2-quaterdecies Codice; DPO artt. 37-39 (obbligo per autorità pubbliche, monitoraggio su larga scala, categorie particolari su larga scala; posizione: indipendenza, no conflitto, contatto pubblicato).

## 2. Registri e misure

Registro dei trattamenti art. 30 (titolare e responsabile; l'esenzione sotto i 250 dipendenti NON opera se il trattamento è non occasionale, rischioso o su categorie particolari: in pratica quasi mai per uno studio o un'impresa strutturata). Misure di sicurezza art. 32 (pseudonimizzazione e cifratura tra le misure nominate; valutazione del rischio documentata). Privacy by design/default art. 25.

## 3. Data breach (artt. 33-34)

NOTIFICA AL GARANTE: senza ingiustificato ritardo e, ove possibile, ENTRO 72 ORE dalla conoscenza, salvo che la violazione sia improbabile fonte di rischio per gli interessati; oltre le 72 ore: con motivazione del ritardo; contenuti minimi art. 33, par. 3 (natura, categorie e numero approssimativo di interessati e registrazioni, contatto DPO, conseguenze probabili, misure adottate/proposte); notifica per fasi ammessa. COMUNICAZIONE AGLI INTERESSATI (art. 34): solo se rischio ELEVATO; senza ingiustificato ritardo; eccezioni: misure che rendono i dati inintelligibili (cifratura), misure successive che escludono il rischio elevato, sforzo sproporzionato (→ comunicazione pubblica). SEMPRE: registro interno delle violazioni (art. 33, par. 5, anche per i breach non notificati, con motivazione). Canale: procedura telematica del Garante [VERIFICA modalità vigente]. Il responsabile informa il titolare senza ingiustificato ritardo. Schema operativo per il parere d'urgenza: (1) qualifica della violazione (confidenzialità/integrità/disponibilità), (2) valutazione del rischio documentata, (3) decisione notifica sì/no con motivazione scritta IN OGNI CASO, (4) decisione comunicazione, (5) misure, (6) registro.

## 4. DPIA: quando è obbligatoria (art. 35)

Criteri normativi: valutazione sistematica e globale con effetti giuridici (profilazione), trattamento su larga scala di categorie particolari o dati giudiziari, sorveglianza sistematica su larga scala di zone pubbliche. INTEGRA l'elenco del Garante delle tipologie soggette a DPIA (provvedimento ex art. 35, par. 4 — [VERIFICA estremi e versione vigente sul sito del Garante: docweb da citare]; vi rientrano tipicamente: biometria su dipendenti, geolocalizzazione sistematica, IoT/wearable, scoring, dati ultra-vulnerabili, monitoraggio sistematico dei lavoratori) e le linee guida WP248. In dubbio: farla (costa meno di un'istruttoria). Scheletro e TRE esiti onesti: rif. 09c §13 (`references/09c_modelli-contratti-impresa.md`). Consultazione preventiva art. 36 se il rischio residuo resta elevato. Raccordo lavoro: per i controlli sui lavoratori la DPIA NON sostituisce l'art. 4 St. lav. (accordo sindacale/autorizzazione INL) né la disciplina dei controlli difensivi [profilo giuslavoristico da trattare sempre insieme].

## 5. Sanzioni e tutele

Sanzioni amministrative art. 83: due fasce (fino a 10 mln/2% fatturato mondiale per violazioni «organizzative»: 8, 11, 25-39, 42-43; fino a 20 mln/4% per violazioni «sostanziali»: principi 5-7 e 9, diritti 12-22, trasferimenti 44-49, ordini del Garante); criteri di commisurazione par. 2; il procedimento sanzionatorio del Garante segue il Codice e il regolamento interno [VERIFICA: rinvio parziale alla L. 689/1981 per quanto compatibile]. Tutele dell'interessato: reclamo al Garante art. 77; ricorso giurisdizionale art. 79 e art. 152 Codice → rito ex art. 10 D.Lgs. 150/2011: rito del lavoro (co. 1) davanti al tribunale del luogo in cui ha la RESIDENZA IL TITOLARE DEL TRATTAMENTO (co. 2), salvo il foro del consumatore nei rapporti B2C (orientamento di legittimità [VERIFICA estremi]); opposizione ai provvedimenti del Garante entro 30 giorni dalla comunicazione (co. 3 [VERIFICA]); alternatività reclamo/ricorso sulla stessa vicenda; risarcimento art. 82 (danno anche non patrimoniale; responsabilità del responsabile nei limiti dei suoi obblighi). Provvedimenti correttivi art. 58.

## 6. Checklist di pseudonimizzazione operativa (per la regola 1.7 e per la redazione su documenti)

Voci da trattare SEMPRE prima di ogni passaggio verso strumenti esterni, e nella funzione di offuscamento di documenti su richiesta:

| Voce | Trattamento |
|---|---|
| Nomi e cognomi di persone fisiche | pseudonimo coerente (Alfa, Beta...; mantieni la mappa SOLO nel fascicolo locale) |
| Denominazioni sociali riconoscibili | pseudonimo (Alfa S.r.l.) salvo che siano la controparte pubblica notoria e il dato sia necessario |
| C.F., P.IVA, numeri di documento, IBAN, targhe | rimozione o troncamento (XXX...ultime 2 cifre solo se serve distinguere) |
| Indirizzi e geolocalizzazioni | città o provincia, mai via e civico |
| Date di nascita e dati anagrafici | età approssimata o decade |
| Importi puntuali identificanti | arrotondamento dichiarato |
| Dati sanitari, orientamenti, opinioni, dati giudiziari (artt. 9-10) | MAI verso strumenti esterni in chiaro: categoria descritta in astratto («patologia cronica», «procedimento penale pendente») |
| MINORI | massima protezione: mai nome, mai scuola/luoghi frequentati, solo iniziale di fantasia ed età |
| Numeri di ruolo, CIG, protocolli | sostituire con [R.G. ___] se il caso è identificabile a ritroso |
| Metadati dei file caricati | attenzione ad autore/percorsi nelle proprietà dei documenti |

Regole: la pseudonimizzazione è COERENTE entro il caso (Alfa resta Alfa); la mappa di corrispondenza vive solo nel fascicolo locale (rif. 15 §1) e non si trasmette; il reinserimento dei dati reali avviene solo nel documento finale locale; dopo il reinserimento, controllo residui (cerca pseudonimi dimenticati E dati reali sfuggiti nelle parti generate); l'avvocato resta titolare delle proprie valutazioni ex art. 2-undecies sui diritti dell'interessato nei dati trattati per ragioni di giustizia [VERIFICA portata].

## 7. Insidie ricorrenti

- «Sotto i 250 dipendenti niente registro»: l'eccezione quasi mai opera davvero.
- Notificare il breach «entro 72 ore» dimenticando «senza ingiustificato ritardo»: se sai dopo 2 ore, non aspetti la 71esima.
- DPIA biometrica dipendenti con esito favorevole disinvolto: rif. 09c §13, esito tipico negativo o art. 36.
- Trattare il DPA come allegato di stile: i contenuti del 28.3 sono tassativi e il compliance check li verifica uno a uno.
- Dimenticare il profilo art. 4 St. lav. nei controlli sui lavoratori: la privacy non assorbe il giuslavoro.
- Comunicare al DPO della controparte atti non-GDPR (regola del gate, rif. 08 punto 4-bis).
