# Questionario di triage su caso d'uso — valutazione della necessità della DPIA

Strumento della **Modalità B** della skill: l'utente descrive un caso d'uso e la skill
determina, con domande puntuali, se la DPIA è obbligatoria, raccomandata o non
richiesta. Le domande vanno poste **solo se la risposta non è già desumibile dalla
descrizione del caso**: prima si analizza il testo dell'utente, si precompila ciò che
è evidente, e si chiede conferma delle inferenze insieme alle sole domande residue.

## Regole di conduzione

1. **Batch**: massimo 4 domande per turno, nell'ordine dei blocchi sotto. Usare lo
   strumento di domande a scelta multipla quando disponibile.
2. **Tre risposte ammesse** per ogni domanda: Sì / No / Non so. "Non so" si registra
   come lacuna e, ai fini del verdetto, si tratta prudenzialmente come "Sì" (principio
   WP 248: nel dubbio, fare la DPIA), segnalandolo nel verdetto.
3. **Stop anticipato**: appena un esito è certo (es. ricorre un caso art. 35, par. 3),
   si può chiudere il blocco successivo con domande di sola conferma; il questionario
   prosegue comunque per i blocchi utili a motivare il verdetto per iscritto.
4. **Tracciabilità**: ogni risposta confluisce nella tabella di verdetto (domanda,
   risposta, fonte della domanda, peso sull'esito).

## Blocco 0 — Comprensione del caso (analisi del testo, poi conferme)

D0.1 Qual è la finalità principale del trattamento? (testo libero, se non già chiara)
D0.2 Chi sono gli interessati? [dipendenti / clienti-utenti / minori / pazienti /
     cittadini / altro]
D0.3 Il trattamento è già attivo o in progettazione?
D0.4 Quali categorie di dati sono coinvolte? [comuni / art. 9 (salute, biometria per
     identificazione, genetica, opinioni, ecc.) / art. 10 (penali) / localizzazione /
     finanziari / comunicazioni elettroniche]

## Blocco 1 — Casi espliciti art. 35, par. 3 GDPR (3 domande)

D1.1 Il trattamento comporta una valutazione sistematica e globale di aspetti
     personali basata su trattamento automatizzato (inclusa profilazione) su cui si
     fondano decisioni con effetti giuridici o che incidono in modo analogo
     significativamente? [lett. a]
D1.2 Tratta su larga scala categorie particolari di dati (art. 9) o dati relativi a
     condanne penali e reati (art. 10)? [lett. b — per "larga scala" v. Blocco 4]
D1.3 Comporta sorveglianza sistematica su larga scala di una zona accessibile al
     pubblico (es. videosorveglianza di piazze, stazioni, centri commerciali)?
     [lett. c]
→ Un solo "Sì" = **DPIA OBBLIGATORIA** (fonte: art. 35, par. 3).

## Blocco 2 — Elenco Garante, provv. n. 467/2018 (12 domande mirate)

Porre solo le domande plausibili per il caso (le altre si marcano "non pertinente"
d'ufficio, motivando).

D2.1 Scoring o valutazione su larga scala, profilazione o attività predittive (anche
     online/app) su rendimento professionale, situazione economica, salute,
     preferenze, affidabilità, comportamento, ubicazione? [tip. 1]
D2.2 Decisioni automatizzate con effetti giuridici o analoghi significativi, incluse
     quelle che impediscono l'esercizio di un diritto, l'accesso a un bene/servizio o
     la prosecuzione di un contratto (es. screening da centrale rischi)? [tip. 2]
D2.3 Uso sistematico di dati per osservazione, monitoraggio o controllo degli
     interessati, inclusi raccolta via reti, identificativi univoci di utenti di
     servizi online, o trattamento di metadati per ragioni organizzative/budget/
     upgrade/antifrode/sicurezza? [tip. 3]
D2.4 Larga scala di dati ad alto contenuto personale: comunicazioni elettroniche,
     ubicazione, dati finanziari utilizzabili per frodi nei pagamenti, vita
     familiare/privata? [tip. 4]
D2.5 Ambito lavorativo con sistemi tecnologici da cui derivi possibilità di controllo
     a distanza dei dipendenti (videosorveglianza, geolocalizzazione, monitoraggio
     postazioni)? [tip. 5 — ricordare il coordinamento con l'art. 4 l. 300/1970]
D2.6 Trattamenti non occasionali di dati di soggetti vulnerabili (minori, disabili,
     anziani, infermi di mente, pazienti, richiedenti asilo)? [tip. 6]
D2.7 Tecnologie innovative (IoT, AI, assistenti vocali, wearable, tracciamenti di
     prossimità/wi-fi tracking)? [tip. 7 — richiede ANCHE almeno un altro criterio
     WP 248: verificare con il Blocco 3]
D2.8 Scambio di dati su larga scala tra diversi titolari con modalità telematiche?
     [tip. 8]
D2.9 Interconnessione, combinazione o raffronto di informazioni (es. incrocio consumi
     digitali con dati di pagamento / mobile payment)? [tip. 9]
D2.10 Dati art. 9 o art. 10 interconnessi con altri dati personali raccolti per
      finalità diverse? [tip. 10]
D2.11 Trattamenti sistematici di dati biometrici (considerare volume, durata,
      persistenza)? [tip. 11]
D2.12 Trattamenti sistematici di dati genetici (volume, durata, persistenza)? [tip. 12]
→ Un "Sì" (per la tip. 7: un "Sì" + almeno un criterio WP 248 ulteriore) =
**DPIA OBBLIGATORIA** (fonte: provv. Garante n. 467/2018, all. 1, tip. n. …).

## Blocco 3 — 9 criteri WP 248 rev. 01 (per i casi non già decisi e per motivare)

D3.1 Valutazione o scoring (anche senza larga scala)? [criterio 1]
D3.2 Decisione automatizzata con effetto giuridico o analogo? [criterio 2]
D3.3 Monitoraggio sistematico? [criterio 3]
D3.4 Dati sensibili o di natura altamente personale? [criterio 4]
D3.5 Larga scala? [criterio 5 — v. Blocco 4]
D3.6 Creazione di corrispondenze o combinazione di insiemi di dati? [criterio 6]
D3.7 Interessati vulnerabili (incluso squilibrio di potere: dipendenti)? [criterio 7]
D3.8 Uso innovativo o nuove soluzioni tecnologiche od organizzative? [criterio 8]
D3.9 Il trattamento impedisce di esercitare un diritto o di avvalersi di un servizio
     o contratto? [criterio 9]
→ **≥ 2 criteri = DPIA OBBLIGATORIA**; 1 criterio = DPIA RACCOMANDATA (valutazione
del titolare, WP 248 pag. 11); 0 = non richiesta (salvo Blocchi 1-2).

## Blocco 4 — Sotto-questionario "larga scala" (WP 248)

Da usare quando serve qualificare la larga scala (D1.2, D2.1, D2.4, D2.8, D3.5):
D4.1 Quanti interessati, in valore assoluto o in percentuale della popolazione di
     riferimento? [ordini di grandezza: decine / centinaia / migliaia / oltre]
D4.2 Volume e varietà dei dati per interessato?
D4.3 Durata o persistenza del trattamento?
D4.4 Estensione geografica?
Indicazioni: non esistono soglie numeriche normative; esempi WP 248 di larga scala:
dati pazienti di un ospedale, tracciamento di utenti di trasporto pubblico cittadino,
dati clienti di banca o assicurazione, profilazione per pubblicità comportamentale di
un motore di ricerca. Contro-esempio: singolo professionista (medico, avvocato) per i
propri pazienti/clienti.

## Blocco 5 — Esenzioni ed esclusioni (sempre, prima del verdetto)

D5.1 Il trattamento ha base giuridica in una norma UE o nazionale (art. 6, par. 1,
     lett. c o e) che disciplina lo specifico trattamento, ed è già stata svolta una
     DPIA generale nel contesto dell'adozione di tale base giuridica? [art. 35,
     par. 10 → esenzione]
D5.2 Esiste già una DPIA per un insieme di trattamenti simili con rischi elevati
     analoghi, alla quale questo caso è riconducibile? [art. 35, par. 1, ultima
     frase → riuso, con verifica di analogia documentata]
D5.3 Il trattamento era già stato sottoposto a verifica preliminare o autorizzazione
     ante-GDPR ed è rimasto invariato? [attenuante organizzativa, non esenzione:
     segnalare comunque l'opportunità di DPIA se ricorrono i criteri]

## Verdetto — formato obbligatorio di output

1. **Tabella di triage**: per ogni domanda posta o inferita → risposta, fonte
   normativa, incidenza sull'esito; le inferenze dal testo dell'utente sono marcate
   "[inferito, confermato]" o "[inferito, da confermare]".
2. **Esito**: DPIA OBBLIGATORIA (con indicazione puntuale della fonte: art. 35,
   par. 3, lett. …; ovvero tip. n. … dell'all. 1 al provv. 467/2018; ovvero criteri
   WP 248 nn. … ≥ 2) / DPIA RACCOMANDATA (criterio unico n. …) / DPIA NON RICHIESTA.
3. **Lacune**: elenco dei "Non so" e loro effetto prudenziale sull'esito.
4. **Prossimi passi**:
   - se obbligatoria/raccomandata → proporre l'avvio immediato della DPIA completa
     (Fasi 2-7 della skill), riusando le risposte già raccolte per precompilare la
     Fase 2;
   - se non richiesta → proporre l'**atto di valutazione di non necessità**
     (`templates/valutazione-necessita.md`) per il fascicolo di accountability;
   - in ogni caso → ricordare il riesame al mutare del trattamento (art. 35,
     par. 11) e gli eventuali adempimenti paralleli emersi (art. 4 St. lav.,
     art. 2-septies Codice, consultazione preventiva art. 36).
