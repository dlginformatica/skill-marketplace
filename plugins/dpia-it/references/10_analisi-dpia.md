# Analisi di una DPIA esistente — criteri di giudizio e verifiche normative (Modalità D)

**Scopo.** Valutare un documento di DPIA fornito dall'utente (in qualunque forma: template
CNIL, relazione a indice libero, documento convertito da DOCX o PDF) e produrre un
rapporto di analisi con: lista di controllo dei contenuti, analisi del testo, conformità
normativa, brief, elenco di ciò che è in ordine e di ciò che non lo è, suggerimenti e
prescrizioni. È l'uso speculare della Modalità C: il criterio di giudizio è lo stesso
(matrice di copertura di `08_matrice-copertura.md`, metriche di `09_metriche-rischio.md`),
integrato dalle verifiche normative di questo riferimento.

## 1. Tre livelli di rilievo

| Livello | Definizione | Quando si usa |
|---|---|---|
| **Prescrizione** | Ciò che manca o contrasta con una norma o con un criterio di accettabilità (allegato 2 WP 248) e va corretto **prima della firma o della prosecuzione del trattamento**. Ogni prescrizione cita la fonte puntuale (articolo, paragrafo; punto dell'allegato 2; numero del provvedimento) e indica l'azione correttiva. | contenuto di classe M assente o parziale; contenuto di classe C che ricorre ma non è trattato; verifica normativa non conforme; difetto del quality gate (codici DIFETTO) |
| **Suggerimento** | Ciò che migliora qualità, chiarezza, difendibilità o manutenibilità del documento senza che la sua assenza costituisca violazione. | contenuto di classe R assente; avviso del quality gate; debolezza argomentativa; lacune dichiarate da chiudere |
| **Conforme** | Ciò che è in ordine, con l'evidenza testuale (capitolo e citazione). | contenuto coperto; verifica normativa superata |

Scala di esito per contenuti e verifiche: `conforme` / `parziale` / `non conforme` /
`non applicabile` (solo classe C, con motivo) / `non valutabile` (il documento non
consente il giudizio: per esempio mappa non confermata o testo non leggibile).

## 2. Verifiche normative N01-N24

Ciascuna verifica è collegata ai contenuti della matrice che la soddisfano (colonna
«Contenuti»), ha una fonte puntuale e un criterio. L'esito automatico è calcolato dallo
strumento (`dpia_tool.py analizza`) dagli stati della mappa di copertura e dai codici del
quality gate; il giudizio finale spetta al consulente o all'IA, sempre riferito a passi
del documento.

| ID | Verifica | Fonte | Contenuti | Criterio di conformità | Livello se non soddisfatta |
|---|---|---|---|---|---|
| N01 | La DPIA precede l'inizio del trattamento, oppure dichiara di essere svolta su un trattamento già in corso (di sanatoria) | art. 35, par. 1 GDPR; WP 248, cap. III.C | C03 | Il documento indica lo stato del trattamento (in progettazione / in corso) e, se in corso, lo dichiara | prescrizione |
| N02 | L'obbligo di DPIA è motivato con riferimenti puntuali | art. 35, par. 1, 3 e 4; provv. 467/2018; WP 248, cap. III.B | C02 | Lettere dell'art. 35, par. 3, tipologie dell'elenco o criteri WP 248 citati con motivazione specifica; esito esplicito | prescrizione |
| N03 | Descrizione sistematica del trattamento | art. 35, par. 7, lett. a); WP 248, all. 2, punto 1 | C01, C03, C04, C05, C06, C07, C08 | Tutti i contenuti coperti; conservazione per categoria con durata verificabile | prescrizione |
| N04 | Necessità e proporzionalità valutate | art. 35, par. 7, lett. b); WP 248, all. 2, punto 2 | C11, C12, C13, C14, C16 | Finalità, basi giuridiche per finalità, minimizzazione, durate giustificate, alternative esaminate | prescrizione |
| N05 | Diritti degli interessati trattati uno per uno | WP 248, all. 2, punto 2; artt. 12-21 | C17, C18, C19, C20 | Informazione, accesso e portabilità, rettifica e cancellazione, opposizione e limitazione con modalità di esercizio | prescrizione |
| N06 | Responsabili e trasferimenti | art. 28; capo V; WP 248, all. 2, punto 2 | C22, C23 | Coperti, oppure «non applicabile» con dichiarazione esplicita di assenza | prescrizione (se la condizione ricorre e il contenuto manca) |
| N07 | Rischi valutati per evento temuto con metrica dichiarata | art. 35, par. 7, lett. c); cons. 76 e 90; WP 248, all. 2, punto 3 | C28, C29, C30, C31, C32 | Metrica con scale e soglia; fonti, impatti e minacce; una stima per ciascun evento (mai una stima unica) | prescrizione |
| N08 | Misure per affrontare i rischi, collegate ai rischi, con piano | art. 35, par. 7, lett. d); WP 248, all. 2, punto 3 | C34, C35, C36 | Misure esistenti e previste; per ogni rischio le misure che lo trattano; piano con responsabile e termine | prescrizione (responsabile e termine: suggerimento) |
| N09 | Rischio residuo e verifica della consultazione preventiva | art. 36, par. 1; WP 248, cap. III.E | C33, C24 | Livello residuo per rischio, accettabilità, dichiarazione esplicita sull'art. 36 coerente con la metrica | prescrizione |
| N10 | Parere del DPO | art. 35, par. 2; art. 37, par. 1, lett. a) | C38 | Parere presente con data; per i soggetti pubblici obbligatorio | prescrizione |
| N11 | Opinione degli interessati o motivazione della mancata raccolta | art. 35, par. 9 | C39 | Consultazione svolta, oppure motivazione documentata | prescrizione |
| N12 | Decisione del titolare e approvazione | art. 35, par. 1; art. 24 | C40 | Esito, data, ruolo approvante o atto di approvazione | prescrizione |
| N13 | Riesame disciplinato | art. 35, par. 11 | C41 | Periodicità ed eventi che impongono il riesame; responsabile | prescrizione |
| N14 | Dati particolari e giudiziari identificati con la condizione di liceità | art. 9, par. 2; art. 10; artt. 2-sexies e 2-octies Codice | C05, C12 | Presenza o assenza dichiarata; se presenti, condizione specifica citata | prescrizione |
| N15 | Lavoratori: garanzie dell'art. 4 l. 300/1970 | art. 4 l. 300/1970; art. 114 Codice; art. 88 GDPR | C26 | Se gli interessati sono lavoratori e il trattamento consente il controllo a distanza: accordo o autorizzazione, informazione ex comma 3 | prescrizione (se ricorre) |
| N16 | Decisioni automatizzate e profilazione | art. 22; artt. 13, par. 2, lett. f) e 14, par. 2, lett. g) | C25 | Se ricorrono: logica, effetti, intervento umano | prescrizione (se ricorre) |
| N17 | Codici di condotta e certificazioni considerati | art. 35, par. 8; artt. 40 e 42 | C09 | Riferimenti citati o assenza dichiarata | suggerimento |
| N18 | Garanzie di dimostrabilità | art. 5, par. 2; art. 24; art. 30; artt. 33-34 | C37 | Registro, procedura delle violazioni, audit richiamati | suggerimento |
| N19 | Intestazione documentale completa | art. 5, par. 2; art. 24 (accountability) | C42 | Titolo, versione, data, redattori per ruolo, classificazione, base metodologica, metrica | suggerimento (prescrizione se mancano versione o data) |
| N20 | Riservatezza del documento | art. 5, par. 1, lett. c) applicato al documento; prassi | — | Nessun nominativo di persona fisica non necessario, nessun dato identificativo (codice fiscale, IBAN, e-mail personali) | suggerimento (prescrizione per dati identificativi) |
| N21 | Citazioni normative verificabili | principio della skill (mai fonti inventate) | — | Nessun articolo inesistente; citazioni non in base marcate come da verificare | prescrizione per F-GDPR (articolo inesistente); suggerimento per F-NONBASE |
| N22 | Sintesi direzionale | CNIL PIA 2; prassi | C43 | Presente e coerente con il corpo | suggerimento |
| N23 | Competenze e metodo di lavoro | art. 24; WP 248, cap. III.D | C44 | Ruoli, interviste, documenti esaminati | suggerimento |
| N24 | Coerenza interna | criteri del quality gate (`coerenza`) | — | Nessuna contraddizione fra triage e sintesi, fra rischi residui e art. 36, fra misure aggiuntive e piano, fra date (parere → decisione) | prescrizione per i difetti C-*; suggerimento per gli avvisi |

## 3. Analisi del testo (criteri qualitativi)

Il consulente (o l'IA, con revisione del consulente) giudica, per ciascun capitolo del
documento, cinque qualità e ne riporta l'evidenza:

1. **Specificità**: il testo parla di questo trattamento (volumi, sistemi, soggetti,
   durate) o di un trattamento qualsiasi (formule di stile, copia di norme);
2. **Motivazione**: le scelte (obbligo, basi giuridiche, durate, livelli di rischio,
   accettabilità) sono motivate con fatti verificabili o solo affermate;
3. **Coerenza**: ciò che un capitolo afferma non contraddice altri capitoli (finalità e
   basi giuridiche; dati e durate; misure e rischi residui; sintesi e corpo);
4. **Riferimenti**: norme e provvedimenti citati con precisione (articolo, paragrafo,
   numero e data), senza riferimenti generici o inventati;
5. **Leggibilità**: lunghezza proporzionata, terminologia costante, tabelle dove servono,
   nessun riferimento a strumenti di lavoro.

Ogni giudizio negativo diventa suggerimento (qualità) o prescrizione (quando la debolezza
coincide con una verifica N non soddisfatta).

## 4. Struttura del rapporto di analisi (`templates/analisi-dpia.md`)

1. Intestazione (documento analizzato, versione e data del documento, data dell'analisi,
   analista per ruolo, classificazione).
2. **Brief** (mezza pagina): che cosa è il documento, formato e metrica riconosciuti,
   giudizio complessivo (consegnabile / da integrare / da rifare), numero di
   prescrizioni e suggerimenti, i tre punti più rilevanti.
3. **Lista di controllo dei contenuti** (45 righe): contenuto, classe, capitolo, stato,
   evidenza (citazione breve con riga), rilievo.
4. **Analisi del testo**: per capitolo (o per parte), le cinque qualità con esempi.
5. **Conformità normativa** (24 righe): verifica, fonte, esito, motivazione.
6. **In ordine / non in ordine**: due elenchi sintetici.
7. **Suggerimenti** (numerati, con il capitolo interessato).
8. **Prescrizioni** (numerate, con fonte e azione correttiva; ordinate per gravità).
9. Allegato: rapporto automatico dello strumento (codici del quality gate, mappa
   proposta o confermata, lacune) e metodo (strumento, versione, data).

## 5. Procedura (Modalità D della skill)

1. Convertire il documento in Markdown se è DOCX o PDF (`pandoc` per DOCX; `pdftotext
   -layout` o lettura delle pagine per PDF; conservare le intestazioni come `#`).
   Pseudonimizzare i nominativi prima di salvare qualunque file di lavoro.
2. `python3 scripts/dpia_tool.py analizza <file.md> --out <cartella>`: produce
   `ANALISI_<nome>.md` (rapporto con le parti automatiche compilate e le parti di
   giudizio segnate `[ANALISI: …]`) e `ANALISI_<nome>.json`.
3. Leggere il documento per intero e completare le parti di giudizio del rapporto:
   brief, analisi del testo, motivazioni delle verifiche, in ordine / non in ordine,
   suggerimenti, prescrizioni. Ogni affermazione cita il capitolo e, dove serve, il
   passo. Le prescrizioni non inventano obblighi: ogni fonte è verificata
   (`references/02`, web se necessario) o marcata [FONTE DA VERIFICARE].
4. Rileggere: nessun segnaposto `[ANALISI: …]` residuo; nessun nominativo; registro
   sobrio; DOCX dal Markdown con `scripts/genera_dpia.py` o con la skill `docx`.
