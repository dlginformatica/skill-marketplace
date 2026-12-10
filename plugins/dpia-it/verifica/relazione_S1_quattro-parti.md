# Geolocalizzazione della flotta — Valutazione d'impatto sulla protezione dei dati (DPIA)

| Campo | Valore |
|---|---|
| Trattamento valutato | Geolocalizzazione della flotta di consegna (25 furgoni, app di bordo) |
| Titolare del trattamento | Società Alfa S.r.l., Roma, nella persona dell'amministratore unico |
| Versione del documento | v. 1.0 (bozza per la decisione del titolare) |
| Data | 07/10/2026 |
| Redatto da | Responsabile dei sistemi informativi, su delega del titolare, con il DPO |
| DPO (se designato) | Consulente esterno designato; contatto istituzionale dpo@alfa.example |
| Classificazione | USO INTERNO |
| Base metodologica | Relazione in quattro parti; art. 35-36 GDPR; WP 248 rev. 01, all. 2; provv. Garante n. 467/2018; stima del rischio con metrica ENISA (2017) |
| Metrica del rischio | ENISA |

## Sintesi

Società Alfa S.r.l., PMI di logistica con 60 dipendenti, intende installare su 25
furgoni un sistema di geolocalizzazione con app su tablet di bordo, fornito in
modalità SaaS da Fornitore Beta (Italia) con hosting presso il sub-responsabile Gamma
Cloud (Irlanda, data center nell'Unione europea). Le finalità sono l'ottimizzazione
dei percorsi, la prova documentale delle consegne e la sicurezza del conducente e del
carico. Il trattamento è in progettazione, con avvio previsto fra tre mesi: la
valutazione precede l'inizio del trattamento, come richiede l'art. 35, par. 1 GDPR.

La DPIA è obbligatoria: ricorrono le tipologie 5 e 3 dell'elenco del Garante (provv.
n. 467/2018) e tre criteri delle Linee guida WP 248. Il rischio più rilevante è
l'accesso illegittimo ai tracciati degli autisti, stimato di livello alto prima
delle misure e medio dopo il piano d'azione; modifica indesiderata e perdita dei dati
scendono rispettivamente a medio e basso. Nessun rischio residuo è elevato: la
consultazione preventiva del Garante non è dovuta. Il titolare approva la
valutazione a condizione del completamento del piano d'azione entro il trimestre e,
in particolare, della conclusione dell'accordo sindacale ex art. 4 l. 300/1970 prima
dell'avvio.

# Parte I — Descrizione del trattamento

## 1. Natura, ambito e contesto del trattamento

Il trattamento consiste nella rilevazione della posizione dei 25 furgoni della flotta
ogni 30 secondi durante il turno di servizio, tramite un'app installata sul tablet di
bordo, nella trasmissione delle posizioni alla piattaforma SaaS del fornitore e nella
loro associazione alla targa, all'identificativo del turno e al nome dell'autista
assegnato. L'ufficio logistica (2 addetti) consulta tracciati e report via browser;
il responsabile della sicurezza riceve gli allarmi di sosta anomala. La
localizzazione si spegne automaticamente fuori dall'orario di servizio e durante la
pausa pranzo registrata sull'app. Il trattamento è in fase di progettazione.

Gli interessati sono i 25 autisti, lavoratori subordinati in posizione di squilibrio
rispetto al titolare, e, limitatamente all'esito della consegna, circa 1.800 clienti
l'anno. Il contesto è quello del rapporto di lavoro: oltre al GDPR e al Codice si
applica l'art. 4 della l. 300/1970. Titolare è Società Alfa S.r.l. nella persona
dell'amministratore unico; non vi sono contitolari; il DPO è un consulente esterno
designato. Responsabile del trattamento è Fornitore Beta (piattaforma SaaS, app di
bordo, hosting applicativo), con sub-responsabile Gamma Cloud per il data center.

## 2. Quadro normativo di riferimento

- Regolamento (UE) 2016/679, artt. 5, 6, par. 1, lett. c) ed f), 13, 25, 28, 32, 35,
  36 e 88.
- D.Lgs. 30 giugno 2003, n. 196, artt. 2-quaterdecies e 114.
- L. 20 maggio 1970, n. 300, art. 4, commi 1 e 3 (controllo a distanza; informazione
  ai lavoratori), come sostituito dall'art. 23 del D.Lgs. 14 settembre 2015, n. 151.
- Provv. Garante 11 ottobre 2018, n. 467, all. 1, tipologie 3 e 5.
- Linee guida del Garante per posta elettronica e internet, deliberazione n. 13 del 1°
  marzo 2007 (graduazione dei controlli, applicata per analogia).
- Normativa sulla sicurezza del lavoro invocata per l'allarme di sosta anomala: D.Lgs.
  81/2008 [FONTE DA VERIFICARE].

Nessuna delle norme citate è accompagnata da una DPIA svolta in sede legislativa:
l'esenzione dell'art. 35, par. 10 GDPR non si applica.

## 3. Finalità del trattamento

1. Ottimizzazione dei percorsi di consegna.
2. Prova documentale delle consegne verso i clienti (orario, luogo, esito).
3. Sicurezza del conducente e del carico, mediante allarme in caso di sosta anomala.

La direzione ha escluso l'uso dei dati per finalità disciplinari; l'esclusione sarà
formalizzata in una policy scritta prima dell'avvio (piano d'azione). Nessuna
finalità ulteriore è prevista; ogni riuso incompatibile è escluso.

## 4. Dati trattati, interessati, destinatari e tempi di conservazione

| Categoria di dati | Interessati | Destinatari | Conservazione | Giustificazione |
|---|---|---|---|---|
| Posizione del veicolo ogni 30 secondi in turno (coordinate, data e ora, veicolo) | 25 autisti | Ufficio logistica; Fornitore Beta (responsabile); Gamma Cloud (sub-responsabile) | 90 giorni | Le contestazioni dei clienti pervengono entro 60-90 giorni; oltre, le posizioni puntuali non servono alla prova né all'ottimizzazione |
| Targa, identificativo del turno, nome dell'autista | 25 autisti | Ufficio logistica; Fornitore Beta; Gamma Cloud | 12 mesi | Necessari a ricondurre i report al turno per il ciclo annuale delle statistiche e per le richieste degli interessati |
| Report aggregati di consegna (orario, luogo, esito) | 25 autisti; clienti destinatari | Ufficio logistica; ciascun cliente per la propria consegna | 12 mesi | Ciclo annuale delle statistiche e prova verso i clienti; nessun tracciato puntuale |
| Allarmi di sosta anomala | 25 autisti | Ufficio logistica; responsabile sicurezza | 90 giorni | Estrazione delle posizioni puntuali; l'evento è gestito e documentato entro tale termine |
| Log degli accessi alla piattaforma | Addetti dell'ufficio logistica | Fornitore Beta; titolare in sede di audit | 12 mesi | Verifica degli accessi e audit semestrale |

Categorie particolari (art. 9): nessuna. Dati relativi a condanne penali e reati
(art. 10): nessuno. Dati di minori: nessuno. Nessuna diffusione; nessuna
comunicazione a terzi oltre ai destinatari indicati. I backup del file server seguono
la durata degli export (12 mesi).

## 5. Ciclo di vita del dato, flussi e asset di supporto

Raccolta: l'app di bordo rileva la posizione ogni 30 secondi durante il turno, la
associa a targa, turno e autista e genera gli allarmi di sosta anomala; spegnimento
automatico fuori orario e in pausa. Trasmissione: rete mobile 4G con cifratura TLS
verso la piattaforma SaaS. Conservazione: posizioni e allarmi 90 giorni, associazioni
e report 12 mesi sulla piattaforma (cifratura a riposo AES-256 dichiarata dal
fornitore); export mensile dei report aggregati sul file server aziendale con backup
giornaliero. Consultazione: ufficio logistica via browser su canale TLS con
autenticazione a due fattori; responsabile sicurezza per gli allarmi; cliente per
l'esito della propria consegna. Cancellazione: automatica sulla piattaforma alle
scadenze; cancellazione degli export e dei backup a 12 mesi secondo procedura da
documentare (piano d'azione). Nessun supporto cartaceo.

Asset di supporto: tablet di bordo con app del fornitore e ricevitore GPS (gestiti
dal titolare, fissati ai veicoli); rete mobile 4G; piattaforma SaaS di Fornitore Beta
ospitata nel data center di Gamma Cloud in Irlanda; postazioni non condivise
dell'ufficio logistica; rete aziendale; file server aziendale e sistema di backup
(sede di Roma); persone: autisti, addetti dell'ufficio logistica, responsabile
sicurezza, personale tecnico del fornitore.

## 6. Standard, codici di condotta e riferimenti applicati

Nessun codice di condotta approvato ai sensi dell'art. 40 GDPR né certificazione ex
art. 42 è invocato dal titolare o dal fornitore. Le certificazioni di sicurezza del
fornitore e del data center sono da verificare e la loro acquisizione è nel piano
d'azione. Lo standard di riferimento interno per le misure di sicurezza è la policy
aziendale sulla sicurezza delle informazioni.

# Parte II — Necessità e proporzionalità

## 1. Obbligo di valutazione d'impatto

Nessun caso dell'art. 35, par. 3 GDPR ricorre direttamente. Ricorrono le tipologie 5
(controllo a distanza dei dipendenti mediante geolocalizzazione) e 3 (monitoraggio
sistematico degli interessati) dell'elenco del Garante (provv. n. 467/2018, all. 1),
ciascuna motivata dalla natura del trattamento descritta nella Parte I. Dei nove
criteri delle Linee guida WP 248 rev. 01 ne ricorrono tre: monitoraggio sistematico;
dati altamente personali (ubicazione); interessati vulnerabili (lavoratori). Esito:
DPIA obbligatoria. Nessuna esenzione è applicabile.

## 2. Piano di riesame della valutazione

Riesame programmato a 12 mesi dall'avvio del trattamento (indicativamente gennaio
2028) a cura del responsabile dei sistemi informativi con il DPO; riesame anticipato
in caso di modifica del perimetro (numero di veicoli, frequenza di rilevazione, nuove
finalità, cambio di fornitore o di sub-responsabile, estensione della localizzazione
oltre l'orario di servizio), di violazione dei dati o di variazione del rischio
(art. 35, par. 11 GDPR). L'audit a sei mesi raccomandato dal DPO alimenta il riesame.

## 3. Protezione dei dati fin dalla progettazione e per impostazione predefinita

La valutazione è svolta prima dell'avvio (art. 25 GDPR). Scelte già compiute in
progettazione: localizzazione del veicolo e non del lavoratore; spegnimento
automatico fuori orario e in pausa pranzo; durate di conservazione configurate sulla
piattaforma con cancellazione automatica; report aggregati privi di tracciati
puntuali; esito della consegna come unico dato comunicato al cliente. Scelte
pianificate: profili di accesso differenziati fra report e tracciati, accesso «a
quattro occhi» ai tracciati puntuali, valutazione della pseudonimizzazione dei
tracciati con il fornitore.

## 4. Misure esistenti a protezione dei dati

Misure tecniche: TLS in transito; cifratura a riposo AES-256 dichiarata dal
fornitore; autenticazione a due fattori per i 2 addetti; postazioni non condivise;
log degli accessi alla piattaforma conservati 12 mesi; backup giornaliero del file
server; cancellazione automatica alle scadenze. Misure organizzative: DPO designato;
contratto ex art. 28 con Fornitore Beta con autorizzazione scritta al
sub-responsabile; procedura aziendale di gestione delle violazioni (artt. 33-34);
formazione degli autisti prevista prima dell'avvio. Garanzie di dimostrabilità:
registro dei trattamenti esistente, cui sarà aggiunta la voce del trattamento (piano
d'azione); audit a sei mesi; revisione semestrale dei log di accesso.

## 5. Necessità e proporzionalità del trattamento

Alternative meno invasive esaminate: rilevazione della posizione solo all'atto della
consegna (inidonea alla finalità di ottimizzazione dei percorsi e all'allarme di
sosta anomala); rilevazione a frequenza di 5 minuti (inidonea all'allarme di sosta
anomala, che richiede la rilevazione entro pochi minuti); localizzazione senza
associazione all'autista (inidonea alla prova della consegna e alla sicurezza del
conducente). La frequenza di 30 secondi limitata all'orario di servizio è la
configurazione meno invasiva compatibile con le tre finalità. Bilanciamento: i
benefici (riduzione delle percorrenze, prova oggettiva a tutela degli stessi autisti,
tempestività dei soccorsi) sono proporzionati all'ingerenza, a condizione delle
garanzie dell'art. 4 l. 300/1970 e dell'esclusione dell'uso disciplinare.

Esattezza: la posizione è rilevata automaticamente; l'associazione autista-turno
dipende dalla registrazione del turno sull'app, esposta a errore; gli autisti possono
segnalare inesattezze tramite il canale indicato nell'informativa e la coerenza fra
turni e tracciati è verificata periodicamente (piano d'azione).

## 6. Finalità determinate, esplicite e legittime

Le tre finalità della Parte I, cap. 3 sono determinate ed esplicite e rientrano nelle
esigenze organizzative e produttive, di sicurezza del lavoro e di tutela del
patrimonio aziendale ammesse dall'art. 4, comma 1, l. 300/1970. L'uso disciplinare è
escluso; la policy scritta ne formalizza l'esclusione prima dell'avvio.

## 7. Liceità del trattamento

Finalità 1 e 2: legittimo interesse del titolare, art. 6, par. 1, lett. f) GDPR; il
consenso dei dipendenti è escluso per lo squilibrio del rapporto di lavoro; il test di
bilanciamento è formalizzato e allegato alla DPIA entro un mese (piano d'azione).
Finalità 3: obbligo legale di tutela della sicurezza dei lavoratori, art. 6, par. 1,
lett. c) GDPR, in relazione al D.Lgs. 81/2008 [FONTE DA VERIFICARE]. Condizione di
liceità ulteriore per tutte le finalità: accordo sindacale o autorizzazione
dell'Ispettorato nazionale del lavoro ex art. 4, comma 1, l. 300/1970 (art. 114
Codice; art. 88 GDPR). Nessun dato ex art. 9 o art. 10 è trattato. Nessuna finalità
poggia sul consenso.

## 8. Minimizzazione dei dati

È localizzato il veicolo, non il lavoratore; la rilevazione è limitata all'orario di
servizio; la frequenza di 30 secondi è quella minima compatibile con le finalità; i
clienti ricevono solo l'esito della propria consegna; i report aggregati non
contengono tracciati puntuali; nessun dato di categoria particolare è raccolto.
Dati esclusi: posizione fuori orario e in pausa pranzo, dati del veicolo non
necessari (consumi, stile di guida). Misura pianificata: profili differenziati e
accesso «a quattro occhi» ai tracciati puntuali.

## 9. Limitazione della conservazione

Le durate della Parte I, cap. 4 sono giustificate dalla finestra delle contestazioni
dei clienti (90 giorni) e dal ciclo annuale delle statistiche (12 mesi); la
cancellazione è automatica sulla piattaforma; la cancellazione degli export mensili e
dei relativi backup sul file server a 12 mesi è oggetto di procedura documentata nel
piano d'azione. Nessuna conservazione ulteriore per archiviazione è prevista.

## 10. Diritti degli interessati, responsabili e trasferimenti

Informazione: informativa ex art. 13 GDPR e art. 4, comma 3, l. 300/1970 consegnata
a ciascun autista prima dell'avvio con prova di consegna e affissa in bacheca; per i
clienti, integrazione dell'informativa contrattuale con la finalità di prova della
consegna. Esercizio dei diritti: richieste di accesso, rettifica, cancellazione,
limitazione e opposizione tramite il DPO, riscontro entro un mese (art. 12, par. 3),
registrazione delle richieste; l'opposizione ex art. 21 è ammessa per le finalità
fondate sul legittimo interesse e valutata caso per caso; la portabilità non è
applicabile alle basi giuridiche adottate, ma l'export dei propri tracciati è
comunque fornito su richiesta. Decisioni automatizzate: l'allarme di sosta anomala
non produce decisioni con effetti giuridici né incide significativamente
sull'interessato; nessuna profilazione. Responsabili: contratto ex art. 28 con
Fornitore Beta; sub-responsabile Gamma Cloud autorizzato per iscritto; clausola di
reversibilità, restituzione e cancellazione alla cessazione, localizzazione dei dati
nell'Unione europea e termine di notifica delle violazioni da aggiungere (piano
d'azione); diritto di audit annuale. Trasferimenti extra-UE: nessuno (fornitore in
Italia, hosting in Irlanda); clausola che subordina ogni trasferimento
all'autorizzazione del titolare. Controllo a distanza: l'installazione è subordinata
all'accordo con le RSA o all'autorizzazione dell'Ispettorato nazionale del lavoro
(art. 4, comma 1, l. 300/1970); i tracciati non sono utilizzabili a fini disciplinari.

# Parte III — Rischi per i diritti e le libertà degli interessati

## 1. Metrica del rischio

La metodologia adottata è quella di ENISA (*Handbook on Security of Personal Data
Processing*, 2017): il rischio è funzione della probabilità P che una minaccia si
materializzi (basso, medio, alto) e dell'impatto I sugli interessati (basso, medio,
alto, molto alto), combinati secondo la tabella 6 del manuale. Si considera «elevato»
ai fini dell'art. 36 GDPR il rischio residuo di livello alto.

| Parametro | Valore |
|---|---|
| Metrica | ENISA |
| Rischio elevato (art. 36) | alto |

## 2. Fonti di rischio, eventi temuti e minacce

Fonti di rischio umane interne: addetti dell'ufficio logistica che abusano dei
privilegi; dirigenti che richiedono i tracciati per fini disciplinari; operatori che
registrano erroneamente il turno. Umane esterne: terzi che compromettono un account
della piattaforma; dipendente infedele del fornitore o del sub-responsabile;
cessazione dell'attività del fornitore. Non umane: bug di sincronizzazione dell'app;
guasto della piattaforma; perdita di connettività; furto del veicolo con il tablet.

Accesso illegittimo: impatti di ricostruzione delle abitudini e degli spostamenti
degli autisti, uso disciplinare improprio, pressioni in azienda, stalking da parte di
un collega, sensazione di sorveglianza; minacce di consultazione senza necessità ed
estrazione massiva, phishing sulle credenziali, accesso amministrativo indebito
presso il fornitore. Modifica indesiderata: contestazione ingiusta di una consegna,
alterazione di una prova, errata attribuzione di un turno o di un allarme; minacce di
errore operativo, difetto di sincronizzazione, assenza di controlli di integrità sui
report. Perdita o indisponibilità: impossibilità di provare le consegne a tutela
dell'autista, di rispondere alle richieste di accesso; minacce di guasto del data
center, fine del servizio del fornitore, cancellazione errata degli export.

## 3. Stima dei rischi

| Rischio | Impatto (I) | Probabilità (P) | Livello |
|---|---|---|---|
| Accesso illegittimo | Alto: i dati di ubicazione riguardano lavoratori in posizione di squilibrio e sono identificati direttamente; impatti professionali e molestie rilevanti anche se superabili | Medio: sistema chiuso con autenticazione a due fattori e 2 utenti, ma senza partizionamento né interrogazioni motivate; accessi amministrativi del fornitore non verificati | alto |
| Modifica indesiderata | Medio: una contestazione infondata è un disagio professionale superabile con la verifica dei tracciati | Medio: errori di registrazione del turno e difetti di sincronizzazione sono plausibili ma rilevabili | medio |
| Perdita o indisponibilità | Medio: la perdita delle prove di consegna espone l'autista a contestazioni non confutabili, superabile con altri mezzi di prova | Medio: guasto del SaaS coperto da backup del fornitore ed export mensili; cessazione del fornitore senza reversibilità non remota | medio |

## 4. Misure previste e rischio residuo

| Misura | Rischio trattato | Responsabile | Termine | Avanzamento |
|---|---|---|---|---|
| Accesso ai tracciati puntuali solo «a quattro occhi» con motivazione registrata e profili differenziati | Accesso illegittimo | Responsabile dei sistemi informativi, con il fornitore | 3 mesi (prima dell'avvio) | Non avviato |
| Alert sulle interrogazioni massive dei tracciati | Accesso illegittimo | Responsabile dei sistemi informativi, con il fornitore | 3 mesi (prima dell'avvio) | Non avviato |
| Policy scritta di esclusione dell'uso disciplinare | Accesso illegittimo | Direzione HR | 1 mese | Non avviato |
| Accordo sindacale ex art. 4, comma 1, l. 300/1970 (o autorizzazione dell'Ispettorato): condizione per l'avvio | Accesso illegittimo | Direzione HR, con il consulente del lavoro | 3 mesi (prima dell'avvio) | Non avviato |
| Hash e versioning dei report di consegna | Modifica indesiderata | Responsabile dei sistemi informativi | 3 mesi (prima dell'avvio) | Non avviato |
| Clausola di reversibilità ed export mensile locale; localizzazione UE; termine di notifica delle violazioni | Perdita o indisponibilità | Ufficio acquisti, con il DPO | 2 mesi | Non avviato |
| Informativa definitiva agli autisti e integrazione dell'informativa ai clienti | Tutti | Direzione HR, con il DPO | 3 mesi (prima dell'avvio) | Non avviato |
| Test di bilanciamento del legittimo interesse | Tutti | Titolare, con il DPO | 1 mese | Non avviato |
| Voce nel registro dei trattamenti; procedura di cancellazione degli export e dei backup; durate dei log residui | Tutti | Responsabile dei sistemi informativi | 2 mesi | Non avviato |
| Evidenze dal fornitore su cifratura, backup, politiche di accesso e test di sicurezza | Tutti | Responsabile dei sistemi informativi | 2 mesi | Non avviato |
| Formazione di autisti, ufficio logistica e responsabile sicurezza | Tutti | Responsabile dei sistemi informativi, con la direzione HR | 3 mesi (prima dell'avvio) | Non avviato |
| Audit sull'attuazione delle misure e sull'uso del sistema | Tutti | DPO | 9 mesi | Non avviato |

Rischio residuo (dopo le misure):

| Rischio | Impatto residuo | Probabilità residua | Livello residuo | Misure |
|---|---|---|---|---|
| Accesso illegittimo | Medio: con policy, accordo sindacale e controllo «a quattro occhi» l'abuso interno perde il canale principale; resta l'impatto di un accesso esterno su dati identificati | Basso: ogni interrogazione richiede due persone e una motivazione; le interrogazioni massive generano alert | medio | «quattro occhi»; alert; policy; accordo sindacale |
| Modifica indesiderata | Medio: l'impatto resta ma la prova originale è ricostruibile | Basso: hash e versioning rendono rilevabile e reversibile ogni alterazione | medio | hash e versioning |
| Perdita o indisponibilità | Basso: la perdita si limita al più a un mese di report, ricostruibili dai documenti di trasporto | Basso: cessazione coperta dalla reversibilità; guasto coperto da backup e copie locali | basso | reversibilità ed export locale |

Accettabilità: i rischi residui di livello medio sono accettati con monitoraggio
(audit a sei mesi e revisione semestrale dei log); il rischio di perdita è
accettabile. Nessun rischio residuo è di livello alto.

## 5. Verifica della consultazione preventiva

Nessun rischio residuo è di livello alto nella metrica adottata: la consultazione
preventiva del Garante ex art. 36, par. 1 GDPR non è dovuta. Resta fermo
l'adempimento distinto dell'art. 4, comma 1, l. 300/1970, che è condizione di liceità
dell'installazione e non una consultazione del Garante.

# Parte IV — Opinione delle parti e decisione

## 1. Parere del DPO

Il DPO, consultato durante la redazione ai sensi dell'art. 35, par. 2 GDPR, ha
espresso parere favorevole alla validazione con la raccomandazione di svolgere un
audit sull'attuazione delle misure e sull'uso del sistema a sei mesi dall'avvio; la
raccomandazione è recepita nel piano d'azione. Il testo integrale del parere e la sua
data sono da verificare e saranno inseriti prima della decisione del titolare; la
data del parere precede o coincide con quella della decisione.

## 2. Opinione degli interessati

L'opinione degli autisti è stata raccolta mediante consultazione delle rappresentanze
sindacali aziendali (RSA) in una riunione del mese precedente (settembre 2026; data
esatta da verificare nel verbale allegato all'accordo sindacale). Le RSA hanno
chiesto l'esclusione della pausa pranzo dalla localizzazione: la richiesta è recepita
nella configurazione del sistema. I clienti destinatari delle consegne non sono stati
consultati: ricevono solo l'esito della propria consegna, già comunicato nel rapporto
contrattuale, e il rischio per i loro diritti è trascurabile.

## 3. Valutazioni e decisione del titolare

Il titolare approva la presente valutazione a condizione del completamento delle
misure del piano d'azione entro il trimestre e, in particolare, della conclusione
dell'accordo sindacale con le RSA (o dell'autorizzazione dell'Ispettorato nazionale
del lavoro) prima dell'avvio del trattamento. Motivazione: i rischi residui sono
accettabili e le misure sono di costo contenuto e realizzabili prima dell'avvio; il
trattamento non può iniziare senza le garanzie dell'art. 4 l. 300/1970, senza la
policy di esclusione dell'uso disciplinare e senza l'informativa definitiva. In
mancanza del completamento delle condizioni entro il termine, l'avvio è rinviato. La
data della decisione è da verificare (successiva al parere formale del DPO).

## 4. Competenze dei redattori e metodo di lavoro

La relazione è redatta dal responsabile dei sistemi informativi, con esperienza nella
gestione dei sistemi aziendali e formazione in materia di protezione dei dati, con la
consulenza del DPO. Metodo: esame del contratto con il fornitore e della
documentazione tecnica della piattaforma; interviste all'ufficio logistica, al
responsabile sicurezza e alla direzione HR; riunione con le RSA; sopralluogo su un
veicolo attrezzato con il tablet di bordo.

## 5. Pubblicazione

La relazione non è pubblicata integralmente; una sintesi delle finalità, delle
garanzie e dei diritti è consegnata ai lavoratori con l'informativa e allegata
all'accordo sindacale.

# Allegati

## Allegato — Mappa di copertura

| ID | Contenuto | Capitoli | Stato | Note |
|---|---|---|---|---|
| C01 | Identificazione del trattamento e dei soggetti | "Intestazione", I.1 | coperto | |
| C02 | Motivazione dell'obbligo di DPIA | II.1 | coperto | |
| C03 | Natura, ambito, contesto e finalità | I.1, I.3 | coperto | |
| C04 | Descrizione funzionale e ciclo di vita | I.5 | coperto | |
| C05 | Categorie di dati e di interessati | I.4 | coperto | |
| C06 | Destinatari | I.4 | coperto | |
| C07 | Periodi di conservazione | I.4 | coperto | |
| C08 | Asset di supporto | I.5 | coperto | |
| C09 | Codici di condotta, certificazioni, standard | I.6 | coperto | dichiarazione di assenza di codici approvati |
| C10 | Quadro normativo di settore | I.2 | coperto | |
| C11 | Finalità determinate, esplicite e legittime | I.3, II.6 | coperto | |
| C12 | Liceità | II.7 | coperto | |
| C13 | Minimizzazione | II.8 | coperto | |
| C14 | Limitazione della conservazione | II.9 | coperto | |
| C15 | Esattezza | II.5 | coperto | |
| C16 | Necessità e proporzionalità | II.5 | coperto | |
| C17 | Informazione agli interessati | II.10 | coperto | |
| C18 | Accesso e portabilità | II.10 | coperto | |
| C19 | Rettifica e cancellazione | II.10 | coperto | |
| C20 | Opposizione e limitazione | II.10 | coperto | |
| C21 | Consenso | II.7 | non applicabile | nessuna finalità poggia sul consenso |
| C22 | Rapporti con i responsabili | II.10 | coperto | |
| C23 | Trasferimenti extra-UE | II.10 | coperto | dichiarazione di assenza con clausola di localizzazione |
| C24 | Verifica art. 36 | III.5 | coperto | |
| C25 | Decisioni automatizzate e profilazione | II.10 | non applicabile | l'allarme di sosta anomala non è una decisione con effetti giuridici; nessuna profilazione |
| C26 | Controllo a distanza dei lavoratori | II.10, II.7 | coperto | |
| C27 | Privacy by design e by default | II.3 | coperto | |
| C28 | Metrica del rischio | III.1 | coperto | |
| C29 | Fonti di rischio | III.2 | coperto | |
| C30 | Eventi temuti e impatti | III.2 | coperto | |
| C31 | Minacce | III.2 | coperto | |
| C32 | Stima di probabilità e gravità | III.3 | coperto | |
| C33 | Rischio residuo e accettabilità | III.4, III.5 | coperto | |
| C34 | Misure esistenti | II.4 | coperto | |
| C35 | Misure previste (piano d'azione) | III.4 | coperto | |
| C36 | Collegamento misure-rischi | III.4 | coperto | |
| C37 | Garanzie di conformità e dimostrabilità | II.4 | coperto | |
| C38 | Parere del DPO | IV.1 | coperto | |
| C39 | Opinione degli interessati | IV.2 | coperto | |
| C40 | Decisione del titolare | IV.3 | coperto | |
| C41 | Riesame | II.2 | coperto | |
| C42 | Intestazione documentale | "Intestazione" | coperto | |
| C43 | Sintesi direzionale | "Sintesi" | coperto | |
| C44 | Competenze dei redattori e metodo | IV.4 | coperto | |
| C45 | Pubblicazione | IV.5 | coperto | |

*Il presente documento non costituisce parere legale; la responsabilità della
valutazione resta del titolare del trattamento (art. 35, par. 1 GDPR).*
