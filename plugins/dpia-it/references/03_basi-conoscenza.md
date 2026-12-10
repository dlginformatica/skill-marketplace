# Basi di conoscenza CNIL per la DPIA — cataloghi operativi

**Fonte:** CNIL, *PIA 3: Knowledge bases*, edizione febbraio 2018 (traduzione e
adattamento italiano a cura di questa skill; aggiornamenti tecnici segnalati in coda).

## 1. Tipologie di dati personali

| Tipo | Categorie |
|---|---|
| Dati comuni | Stato civile, identità, dati di identificazione; vita personale (abitudini, situazione familiare, ecc.); vita professionale (CV, formazione, riconoscimenti); informazioni economiche e finanziarie (reddito, situazione fiscale); dati di connessione (indirizzi IP, log eventi); dati di localizzazione (spostamenti, GPS, GSM) |
| Dati percepiti come sensibili | Numero di previdenza sociale (in Italia: codice fiscale); dati biometrici; dati bancari |
| Dati "sensibili" in senso giuridico | Categorie particolari ex art. 9 GDPR (origine razziale o etnica, opinioni politiche, convinzioni religiose o filosofiche, appartenenza sindacale, dati genetici, biometrici per identificazione univoca, salute, vita sessuale o orientamento sessuale); condanne penali e reati ex art. 10 GDPR |

Nota di adattamento: nel quadro GDPR i dati biometrici "ai fini di identificare in modo
univoco" rientrano nell'art. 9; la classificazione CNIL del 2018 (ante-GDPR su questo
punto) li poneva tra i "percepiti come sensibili".

## 2. Tipologie di asset di supporto

Sistemi informativi: hardware e supporti elettronici (computer, relay di comunicazione,
chiavi USB, dischi); software (sistemi operativi, posta, database, applicazioni di
business); canali informatici (cavi, Wi-Fi, fibra ottica).
Organizzazione: persone (utenti, amministratori IT, decisori); documenti cartacei
(stampe, fotocopie, manoscritti); canali di trasmissione cartacei (posta, workflow).

## 3. Tipologie di fonti di rischio

| Tipo | Esempi |
|---|---|
| Umane interne | Dipendenti, responsabili IT, stagisti, dirigenti |
| Umane esterne | Destinatari dei dati, terzi autorizzati, fornitori, hacker, visitatori, ex dipendenti, attivisti, concorrenti, clienti, manutentori, criminalità organizzata, organizzazioni sotto controllo di Stati esteri, organizzazioni terroristiche, attività industriali vicine |
| Non umane | Codice malevolo di origine ignota (virus, worm), acqua (condotte, corsi d'acqua), materiali infiammabili/corrosivi/esplosivi, disastri naturali, epidemie, animali |

## 4. Esiti dei tre eventi temuti

**Accesso illegittimo ai dati**: nessun uso (dati solo visti); memorizzazione (copiati
altrove); ridistribuzione (diffusi oltre il necessario, fuori controllo
dell'interessato); uso (per finalità diverse o slealmente; correlazione con altre
informazioni; furto d'identità).
**Modifica indesiderata**: malfunzionamento (dati alterati che producono errori o
bloccano il servizio); uso (dati modificati in dati validi per sviare il trattamento,
es. sostituzione di dati biometrici).
**Scomparsa dei dati**: malfunzionamento (errori o servizio diverso dall'atteso, es.
allergie non più segnalate in una cartella clinica); blocco (servizio impossibile, es.
impossibilità di cura per perdita della cartella, impossibilità di esercitare i
diritti).

## 5. Scala di gravità (4 livelli) — con esempi di impatti

**1. Trascurabile** — Gli interessati non sono colpiti o incontrano piccoli
inconvenienti superabili senza problemi. Esempi: perdita di tempo per ripetere
pratiche; ricezione di spam; pubblicità mirata su prodotti di largo consumo; mera
irritazione; timore di perdere il controllo dei propri dati.
**2. Limitata** — Inconvenienti significativi, superabili malgrado qualche difficoltà.
Esempi: costi imprevisti (more erronee, spese bancarie/legali); diniego di accesso a
servizi amministrativi o commerciali; opportunità di comfort perdute; promozione
mancata; account bloccato; profilazione inesatta o impropria; pubblicità mirata su un
aspetto privato che si voleva riservato (es. gravidanza, terapia); disagi psicologici
minori ma oggettivi (diffamazione, reputazione); intimidazione sui social.
**3. Significativa** — Conseguenze rilevanti, superabili ma con serie difficoltà.
Esempi: appropriazione indebita non risarcita; difficoltà finanziarie non temporanee
(necessità di un prestito); opportunità uniche perdute (mutuo, studi, tirocinio,
impiego); interdizione da conti bancari; danni materiali; perdita dell'alloggio o del
lavoro; separazione o divorzio; frodi (phishing); aggravamento della salute per cure
improprie; disturbi psicologici seri (depressione, fobie); sensazione di violazione
irreversibile della privacy; vittima di ricatto; cyberbullismo e molestie.
**4. Massima** — Conseguenze rilevanti o irreversibili, non superabili. Esempi:
rischio finanziario esistenziale; debiti ingenti; inabilità al lavoro; impossibilità
di trasferirsi; perdita di prove in contenzioso; perdita di accesso a infrastrutture
vitali (acqua, luce); patologie fisiche o psicologiche permanenti; morte; sanzione
penale ingiusta; rapimento; perdita di legami familiari; perdita dell'autonomia
giuridica (tutela).

**Fattori di modulazione della gravità**: livello di identificabilità dei dati; natura
delle fonti di rischio; numero di interconnessioni (specie con l'estero); numero di
destinatari (facilita la correlazione di dati separati).

## 6. Scala di probabilità (4 livelli)

**1. Trascurabile** — Non sembra possibile che le fonti di rischio selezionate
concretizzino la minaccia sfruttando le proprietà degli asset (es. furto di documenti
cartacei in locale protetto da badge e codice).
**2. Limitata** — Sembra difficile (es. locale protetto da solo badge).
**3. Significativa** — Sembra possibile (es. uffici accessibili previo solo check-in
in reception).
**4. Massima** — Sembra estremamente facile (es. documenti nell'atrio pubblico).

**Fattori di modulazione**: apertura su Internet o sistema chiuso; scambi con
l'estero; interconnessioni; eterogeneità/variabilità del sistema; immagine
dell'organizzazione.

## 7. Catalogo delle minacce per evento temuto (sintesi operativa)

Le minacce agiscono sugli asset attraverso 7 azioni-tipo: uso improprio, osservazione,
alterazione, perdita, sovraccarico, danneggiamento, manipolazione (delle persone).

**Verso l'accesso illegittimo (riservatezza)** — esempi:
hardware usato impropriamente (USB inadatte, dischi riusati), osservato (screen
spiato in treno, foto dello schermo, emanazioni elettromagnetiche), alterato
(keylogger hardware, dispositivi collegati per avviare OS o estrarre dati), perso
(furto di laptop in hotel, smartphone borseggiato, supporto dismesso recuperato);
software usato impropriamente (scansione di contenuti, incroci illegittimi, escalation
di privilegi, cancellazione tracce), osservato (scan di porte, analisi di codice per
trovare falle, test di risposta dei DB a query malevole), alterato (keylogger
software, malware, RAT, sostituzione di componenti in update/manutenzione);
canali osservati (intercettazione Ethernet, sniffing Wi-Fi);
persone osservate (conversazioni origliate, microspie), manipolate (phishing, social
engineering, corruzione, ricatto, pressioni), perse (assunzione da concorrente);
documenti cartacei osservati (lettura, fotocopia, foto) o persi (furto da uffici o
cassette postali, recupero di documenti scartati);
canali cartacei osservati (lettura dei libri firma in circolazione).

**Verso la modifica indesiderata (integrità)** — esempi:
hardware alterato (componenti aggiunti/rimossi); software usato impropriamente
(modifiche indebite ai DB, cancellazione di file necessari, errori operatore) o
alterato (errori in update/configurazione, malware, sostituzione componenti); canali
usati impropriamente (man-in-the-middle, replay attack); persone sovraccaricate
(stress, mansioni oltre le capacità) o manipolate (voci, disinformazione); documenti
cartacei alterati (cifre cambiate, originale sostituito da falso); canali cartacei
alterati (memo modificati, invii contraddittori).

**Verso la scomparsa (disponibilità)** — esempi:
hardware sovraccaricato (storage pieno, blackout, DoS, surriscaldamento), danneggiato
(allagamento, incendio, vandalismo, usura, guasto), perso (furto, smarrimento,
dismissione); software usato impropriamente (cancellazione dati, errori operatore),
sovraccaricato (DB oltre capienza, injection di dati fuori range, DoS), danneggiato
(cancellazione di eseguibili o sorgenti, logic bomb), perso (licenza non rinnovata,
fine manutenzione, fallimento del fornitore); canali sovraccaricati (banda satura,
perdita di connettività) o danneggiati (cavi tranciati, corrosione); persone
sovraccaricate, danneggiate (infortunio, malattia) o perse (decesso, pensionamento,
dimissioni); documenti cartacei deteriorati (invecchiamento, incendio) o persi (furto,
smarrimento in trasloco, smaltimento); canali cartacei sovraccaricati (processi di
validazione intasati), danneggiati (workflow interrotto da riorganizzazione, sciopero
postale), alterati o persi (processo eliminato, fornitore di recapito perso).

## 8. Catalogo delle misure (43 famiglie CNIL)

**Misure specifiche sui dati**: anonimizzazione; archiviazione; cifratura (generale,
simmetrica, asimmetrica, di apparati, di database, di partizioni/contenitori, di file,
di e-mail, di canali — raccomandazioni: algoritmi pubblici robusti, AES ≥ 128 bit,
RSAES-OAEP, TLS aggiornato, gestione formale delle chiavi); partizionamento dei dati;
controllo degli accessi logici (profili per need-to-know e least privilege,
identificatori univoci, account amministrativi separati e nominali, revisione annuale
dei privilegi, revoca a fine rapporto); gestione delle credenziali (password ≥ 8
caratteri con 3 tipologie di caratteri su 4, cambio dei default, vault centralizzati,
nessuna password in chiaro in file/log); autenticazione (forte = almeno 2 fattori tra
conoscenza/possesso/caratteristica personale); controllo di integrità (hash SHA-256,
MAC, firma elettronica; prevenzione SQL injection); tracciabilità/logging; sicurezza
dei documenti cartacei (marcatura, custodia, distruzione).

**Misure generali di sistema**: sicurezza dell'esercizio (aggiornamenti, patch,
hardening); anti-malware; gestione delle postazioni di lavoro (blocco automatico,
firewall locale, no storage locale non sincronizzato, cifratura dei dispositivi
mobili, gestione smartphone, dismissione sicura); sicurezza dei siti web
(raccomandazioni ANSSI; in Italia: AgID/ACN); backup (testati, off-site, protetti);
manutenzione (fisica e remota controllata, gestione apparati difettosi); sicurezza dei
canali di rete (segmentazione, VPN/TLS, regole per Wi-Fi/Bluetooth/fax/e-mail/
messaggistica); monitoraggio/supervisione (log analizzati, allarmi); controllo accessi
fisico (zonizzazione, badge, registro visitatori, scorta, allarmi anti-intrusione);
sicurezza hardware (custodie, filtri privacy, cancellazione sicura prima della
dismissione); allontanamento delle fonti di rischio (materiali pericolosi, zone
alluvionali o sismiche, vincoli sui trasferimenti extra-UE); protezione da fonti non
umane (antincendio, anti-allagamento, continuità elettrica).

**Misure organizzative (governance)**: organizzazione (ruoli e responsabilità privacy
definiti, comitato di indirizzo); policy (regolamento IT/charter, procedure); gestione
dei rischi (censimento trattamenti, valutazione periodica, audit annuale con piano
d'azione); gestione dei progetti (privacy by design, ambienti di sviluppo separati,
niente dati reali nei test senza anonimizzazione, formati che minimizzano la
raccolta); gestione di incidenti e violazioni (ruoli, piano di risposta testato,
categorizzazione evento/incidente/sinistro/crisi, registro delle violazioni ex art. 33,
par. 5 GDPR, notifica al Garante entro 72 ore ex art. 33 e comunicazione agli
interessati ex art. 34); gestione del personale (formazione, sensibilizzazione,
clausole di riservatezza, gestione di assunzioni e cessazioni); rapporti con terzi
(accessi limitati e regolati, NDA); contratti con responsabili ex art. 28 (incluse
specificità cloud: localizzazione, sub-responsabili, audit, reversibilità);
supervisione (verifica di efficacia e adeguatezza delle misure).

**Misure sui principi (per la sezione 2 della DPIA)**: finalità; base giuridica;
minimizzazione (della raccolta e dei dati stessi: filtraggio, pseudonimizzazione,
aggregazione); qualità dei dati; durate di conservazione (cancellazione automatica a
scadenza, archiviazione intermedia ad accesso ristretto); informativa (contenuti
completi, linguaggio chiaro, momento della raccolta, prova dell'avvenuta informativa;
specificità per dipendenti, siti web, oggetti connessi/app, telefono, moduli);
consenso (espresso, granulare, dimostrabile, revocabile; minori; cookie; geolocalizzazione;
pubblicità mirata); esercizio dei diritti di accesso e portabilità (canali dedicati,
identità verificata, archivio scaricabile, tempi: 1 mese ex art. 12, par. 3 GDPR);
rettifica e cancellazione; limitazione e opposizione (impostazioni privacy, opt-out,
no profilazione di minori); formalità preliminari (oggi: registro art. 30, DPIA,
consultazione preventiva art. 36); trasferimenti extra-UE (adeguatezza, SCC, BCR,
deroghe art. 49).

## 9. Scale per il piano d'azione

| Criterio | Livello 1 | Livello 2 | Livello 3 |
|---|---|---|---|
| Difficoltà | Bassa | Moderata | Alta |
| Costo finanziario | Nullo | Moderato | Alto |
| Termine | Trimestre | Anno | 3 anni |
| Avanzamento | Non avviato | In corso | Completato |

## 10. Aggiornamenti tecnici rispetto all'edizione CNIL 2018 (adattamento curato)

Da segnalare all'utente quando pertinenti, senza alterare il metodo:
- riferimenti francesi → equivalenti italiani/UE: RGS/ANSSI → quadro ACN/AgID e
  misure minime di sicurezza ICT per le PA; CNIL prior authorization per biometria →
  oggi art. 9 GDPR + art. 2-septies D.Lgs. 196/2003;
- Privacy Shield (citato nella KB 2018) è stato invalidato (CGUE, C-311/18,
  "Schrems II", 16 luglio 2020); per gli USA vige il EU-U.S. Data Privacy Framework
  (decisione di adeguatezza della Commissione del 10 luglio 2023);
- elenco Paesi adeguati: verificare sempre l'elenco aggiornato della Commissione
  europea (la lista CNIL 2018 è superata);
- parametri crittografici: considerare le raccomandazioni correnti (es. AES-256,
  TLS 1.2+ con suite moderne, SHA-256/384); la soglia "128 bit fino al 2020" della KB
  è da leggere come minimo storico;
- notifica violazioni: il riferimento "Telecoms Package" è superato dagli artt. 33-34
  GDPR e, per i fornitori di servizi di comunicazione elettronica, dal Reg. (UE)
  611/2013.
