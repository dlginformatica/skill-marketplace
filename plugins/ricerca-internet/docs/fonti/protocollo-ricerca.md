---
titolo: Protocollo operativo di ricerca informazioni
skill: ricerca-internet (modalità fonti)
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Protocollo operativo della ricerca informazioni su internet

## Premessa metodologica

Il protocollo descritto in questo documento è il manuale operativo della skill. Ne definisce i passaggi, i criteri di valutazione, le regole di ingresso e uscita dal flusso, la scala di affidabilità. È un documento prescrittivo: chi opera questa skill segue il protocollo, e ogni deviazione richiede motivazione scritta in `STATUS.md` del progetto chiamante.

## Le sei domande del piano di ricerca

Ogni sessione di ricerca apre con un piano scritto. Il piano risponde a sei domande in ordine obbligatorio.

La prima domanda chiede il dominio applicativo. La risposta è in forma libera ma deve nominare il sistema, il prodotto, la materia di interesse e l'oggetto della pubblicazione finale che ospiterà le fonti. Una formulazione corretta è del tipo «installazione aftermarket di amplificatori DSP su veicoli MG3 Hybrid+ 2025, capitolo del manuale tecnico Alfa MG3-Extreme-Install»; una formulazione errata è «automotive».

La seconda domanda chiede il periodo temporale di interesse. Il periodo è espresso come intervallo di date di pubblicazione delle fonti. Esempi corretti: «pubblicazioni dal 1 gennaio 2024 al 21 maggio 2026»; «forum thread aperti negli ultimi 18 mesi»; «delibere ANAC del biennio 2024-2025». Una pubblicazione fuori dall'intervallo entra nel registro solo con motivazione esplicita.

La terza domanda chiede le lingue ammesse. La risposta è un elenco chiuso di codici ISO 639-1 (it, en, de, fr, es). Una lingua non dichiarata fa scartare automaticamente i risultati relativi.

La quarta domanda chiede le piattaforme prioritarie. La risposta è un elenco ordinato delle classi di piattaforma scelte fra le dodici previste in `tassonomia-piattaforme.md`. L'ordine determina la priorità delle query.

La quinta domanda chiede l'affidabilità minima accettabile per registrare una fonte. La risposta è un numero intero da 1 a 5. Fonti con affidabilità sotto la soglia non vengono registrate. La soglia tipica per manualistica tecnica del committente è 3; per ricerca giuridica è 4; per fact-checking giornalistico è 3 con obbligo di tripla conferma indipendente per affermazioni controverse.

La sesta domanda chiede il cap di fonti da raccogliere in questa sessione. Il cap protegge contro la divagazione e contro la saturazione del registro con fonti ridondanti. Cap tipici: 15-25 per sessione di copertura iniziale, 5-10 per sessione di approfondimento, 3-5 per sessione di verifica mirata.

## Sintassi delle query

Le query di ricerca usano la sintassi Google standard. Il flag `site:` restringe il dominio. Le virgolette delimitano stringhe letterali. Il segno meno esclude termini. L'operatore `OR` ammette alternative.

Esempi operativi che il documentalista usa frequentemente. Per cercare discussioni su Reddit di un argomento tecnico: `site:reddit.com "MG3 Hybrid+" (amplificatore OR amp OR DSP) 2025`. Per cercare thread di forum di nicchia italiani: `site:elettromedia-club.it OR site:audiocar.forumcommunity.net "installazione" "MG"`. Per cercare video YouTube con tutorial: `site:youtube.com "MG3" "installazione" lingua:italiano`. Per cercare normativa: `site:eur-lex.europa.eu OR site:gazzettaufficiale.it "regolamento" "veicoli ibridi" 2024`. Per cercare schede prodotto del produttore: `site:hertz.audio "DSK 165.3"`.

Le query sono lanciate una alla volta. Tra una query e la successiva, l'agente sintetizza i risultati ricevuti, valuta la pertinenza, archivia i candidati nel registro temporaneo, decide se proseguire con una variante della query o passare alla prossima.

## Estrazione delle informazioni dalla pagina

L'estrazione di informazione dalla pagina avviene in tre passi. Primo passo: lettura completa del testo tramite `web_fetch`. Secondo passo: identificazione dei tre paragrafi chiave del contenuto, quelli che effettivamente apportano informazione al dominio dichiarato. Terzo passo: sintesi in tre righe in prosa piana che parafrasa il contenuto chiave senza copiarlo letteralmente (rispetto del copyright; le virgolette caporali si usano solo per estratti brevi e citati esplicitamente).

Per i video, l'estrazione passa per la trascrizione. Lo script `fetch_youtube_transcript.py` produce un file Markdown segmentato per blocchi di trenta secondi, ognuno con timestamp ancorato. La sintesi del video viene tratta dalla lettura della trascrizione, non dalla visione del video (che la skill non esegue).

Per i thread di forum e di Reddit, l'estrazione considera il post originario e i commenti più upvoted o quelli marcati dalla community come accettati. La sintesi mette in evidenza il consenso emergente e segnala eventuali punti di dissenso interno alla community.

## Scala di affidabilità 1-5: criteri esplicitati

L'affidabilità 5 si assegna a fonti normative cogenti citate per articolo e comma, a manuali ufficiali del produttore con numero edizione verificato, a sentenze pubblicate su raccolte ufficiali, a articoli peer-reviewed di riviste scientifiche con DOI verificato, a delibere ANAC pubblicate sul sito istituzionale.

L'affidabilità 4 si assegna a manuali di terze parti professionali (Haynes, Bentley, manuali specializzati con autore e ISBN), a riviste tecniche specializzate con autore identificabile e firma costante (Quattroruote, Elaborare, Elektor, Nuova Elettronica), a whitepaper aziendali ufficiali firmati e datati, a schede prodotto del costruttore quando complete di codice articolo e specifiche tecniche misurate.

L'affidabilità 3 si assegna a recensioni di prodotto su siti specializzati con prove strumentali documentate, a thread di forum con autori che hanno certificazione di settore o storico di interventi qualificati, a video YouTube di canali specializzati con autore identificabile e community ampia che corregge eventuali errori nei commenti, a articoli di siti generalisti ben referenziati che riportano dati primari.

L'affidabilità 2 si assegna a thread di forum senza qualifica autori, a post di Reddit con sintesi utile ma senza fonti citate, a video YouTube hobbistici senza riferimenti, a articoli generalisti che riportano informazioni di seconda mano.

L'affidabilità 1 si assegna a commenti isolati senza contesto, a post sui social senza qualifica autori, a contenuti palesemente promozionali mascherati da informativi, a fonti il cui contenuto è in conflitto con almeno due fonti di affidabilità 4 o superiore.

Quando un'affidabilità è discutibile, l'operatore può registrare la fonte con il valore intermedio inferiore e annotare in `contenuto_chiave` il dubbio. È sempre preferibile la sotto-stima all'inflazione.

## Archiviazione locale obbligatoria

Ogni fonte registrata richiede archiviazione locale del contenuto. La regola di archiviazione obbligatoria protegge contro tre rischi: il link rot (URL che diventa irraggiungibile), la modifica retroattiva del contenuto sorgente (l'autore modifica la pagina dopo la nostra ricerca), la rimozione (DMCA, scelta editoriale, censura).

Si archivia ciò che gli strumenti della skill sanno davvero produrre. Per le pagine web, l'archiviazione è il **testo estratto via WebFetch** salvato in `02_MEDIA/snapshots/AAAA-MM-GG_dominio_titolo.md` (o `.html` quando WebFetch restituisce HTML): è testo, non una copia fedele della pagina renderizzata. In aggiunta, quando la pagina è già presente in un archivio pubblico (Wayback Machine, archive.today), si annota l'URL dell'istantanea nel campo facoltativo `archivio_pubblico_url` della voce; se non esiste, si può richiederne la creazione all'archivio, ma la creazione non è garantita e non va dichiarata come eseguita finché non se ne ha l'URL. Per i PDF accessibili, l'archiviazione è il file scaricato in `01_FONTI/articoli/AAAA-MM-GG_autore_titolo.pdf`. Per i video, la trascrizione Markdown in `02_MEDIA/transcripts/AAAA-MM-GG_canale_titolo.transcript.md`, prodotta da `fetch_youtube_transcript.py`.

Ciò che la skill **non** fa e non deve promettere: screenshot della pagina renderizzata, mirror completo del sito con le sue risorse (`wget --page-requisites` e simili), download del file video. Se il progetto chiamante ha bisogno di una di queste forme, sono attività manuali dell'operatore, da dichiarare come tali nel campo `note` della voce.

Il path locale dell'archiviazione viene scritto nel campo `archiviato_in` del registro YAML. Il quality gate verifica l'esistenza del file in quel path.

## Versionamento delle sessioni

Il versionamento delle sessioni è la spina dorsale della tracciabilità. Ogni release di bibliografia corrisponde a una sessione di ricerca con codice `r.x.y`. Le sessioni formano un grafo orientato con un solo predecessore per nodo.

La numerazione è semantica: `r.x.0` segnala una sessione che amplia significativamente la copertura (nuova famiglia di piattaforme, nuovo dominio, nuova lingua); `r.x.y` con y>0 segnala una sessione di approfondimento o correzione su sessione predecessore.

Lo `sha256_snapshot_yaml` calcolato in chiusura sessione blocca lo stato del registro YAML in quel momento. Una sessione successiva che modifica il registro produce nuovo SHA, e la sessione precedente rimane navigabile come stato passato. Lo storico delle sessioni nel database editoriale costituisce il log immutabile della ricerca.

## Chiusura della sessione

Il regime di conferma delle voci (`puntuale` o `batch`) è quello dichiarato nel piano e va riportato nel quality gate con `--regime-conferma`; in regime `batch` la revisione finale delle voci marcate `da_rivedere` precede il build.

La sessione si chiude quando si verifica una delle tre condizioni: il cap di fonti dichiarato in piano viene raggiunto, le query iniziano a saturare (prevalenza di duplicazioni), l'operatore dichiara esplicitamente la chiusura per esaurimento del tempo o cambio di priorità.

La chiusura formale richiede cinque azioni nell'ordine. Prima azione: lancio di `build_registro.py --modalita fonti --versione r.x.y`. Seconda azione: lancio di `quality_gate.py --modalita fonti --versione r.x.y` con esito da archiviare in `fonti/quality_gate_r.x.y.md`. Terza azione: aggiornamento di `STATUS.md` del progetto chiamante. Quarta azione: commit Git delle modifiche (se il progetto chiamante è versionato Git). Quinta azione: cancellazione della cartella di lavoro temporanea della sessione.

## Riapertura di una sessione passata

Una sessione passata può essere riaperta per correggere errori, aggiungere fonti dimenticate, espandere `contenuto_chiave`. La riapertura crea una nuova sessione discendente, mai modifica retroattivamente la sessione esistente. Il versionamento garantisce che lo stato storico rimanga interrogabile.

## Note finali

Il documentalista che opera questa skill è custode della tracciabilità del progetto editoriale. Ogni voce del registro è un mattone della casa che il committente userà per fact-checking, audit, peer-review. La qualità della ricerca si misura sulla solidità del grafo di sessioni, sulla puntualità delle citazioni, sull'integrità degli archivi locali. Non sulla quantità di voci raccolte.

Fine protocollo operativo, versione 1.0.0.
