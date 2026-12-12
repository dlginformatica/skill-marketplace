# corso-portale-autoformazione — § 6 — Materiali, Slides, audio e video, pagina d'esame

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0.

## 6. Materiali e Slides

Generatori in `tools/materiali/`, attivi secondo il § 1.6; uscita in `materiali/{html,md,pdf,pptx,slides}`. Ogni deliverable testuale ha la sua forma canonica Markdown.

Stampa e controlli:
- PDF con `pdf.py <nomi>` (Chrome headless, piè di pagina numerato);
- controlli con `qa_pdf.py`, `testo_pdf.py` e `ocr_campione.py`;
- MANIFEST con `manifest.py`, aggiornando versione e data nell'intestazione.

I PDF delle presentazioni sono immagini: `qa_pdf.py` li segnala come «quasi vuoti» ed è atteso. Il testo integrale sta nelle note PowerPoint e nel Markdown; va dichiarato in REVIEW.

Slides su claude.ai:
1. `list_types`, poi un deck del tipo Slides per lezione, dai sorgenti `materiali/slides/NN/project/`.
2. Registro `slides-artifacts.json` (slug, URL, versione); gli URL in `materiali/presentazioni-links.json`.
3. A ogni correzione: `list_files` per la versione di base, poi `publish_files` in modalità patch con i soli file di slide cambiati.
4. `slides.mjs` riscrive `deck.json` con un nuovo timestamp anche quando il contenuto non cambia: confrontare le slide escludendo `deck.json`.

### 6.1 Audio e video (modulabili per impegno)

La sezione `multimedia` di `parametri.json` fissa un livello separato per audio e video. Il livello si chiede all'utente in avvio, insieme al tetto di caratteri.

| Livello | Audio | Video |
|---|---|---|
| 0 | nessuno | solo rimandi a video esterni citati come fonti (`elenco_video`) |
| 1 | sintesi parlata di ogni lezione (aggancio e riepilogo) | un video per modulo, dalle slide narrate della prima lezione del modulo |
| 2 | lezione narrata per sezioni | un video per lezione, dalle slide narrate |
| 3 | come 2, più le monografie | come 2, più registrazioni dello schermo dei laboratori, solo con consenso |

Altri parametri: servizio, voce e modello di sintesi; lingua, bitrate, parole al minuto, durata massima; per il video risoluzione, fps, CRF, pausa tra slide, durata della slide muta, peso massimo, sottotitoli; `budget_caratteri` (0 = nessun tetto); `pilota`; `escluso_da_versione_leggera`.

Sequenza (strumento `tools/multimedia.py` del modello):
1. `copioni`: testi in `audio/copioni/` dalle sezioni della lezione; copioni video in `video/copioni/NN/` dalle note del relatore delle slide. Il copione si scrive per l'ascolto: niente tabelle lette cella per cella, sigle sciolte alla prima occorrenza, comandi detti a parole.
2. `stima`: caratteri e minuti, confronto con il tetto. Il costo in crediti non si calcola dallo script: si legge sul listino del servizio alla data e si comunica all'utente prima di generare, perché la sintesi consuma i suoi crediti.
3. Pilota: una sola lezione, approvata dall'utente per voce, ritmo e pronuncia, prima della produzione in serie.
4. Sintesi: l'agente usa il servizio scelto (default il connettore ElevenLabs), con voce fissa per tutto il corso presa dall'elenco delle voci, mai a memoria; ogni parte si salva con il nome del copione e `.mp3` in `audio/parti/` o `video/parti/NN/`. Una generazione non si ripete per riprovare: ne addebita un'altra.
5. `audio NN` e `video NN`: montaggio con ffmpeg (H.264 `-preset veryfast`, `faststart`), trascrizione `audio/NN.txt`, sottotitoli `video/NN.vtt`.
6. `indice`: `assets/media.js`; `visivi.js` mostra nella pagina il riquadro «Ascolta e guarda» e lo toglie se i file mancano (versione leggera).
7. `verifica`: durata, peso, trascrizioni e sottotitoli; esito in `media/AUDIO-VIDEO.md`.

### 6.2 Strumenti di produzione

| Strumento | Uso | Note |
|---|---|---|
| Guida del docente (`node tools/materiali/docente.mjs [n]`) | scaletta con tempi, punti chiave, figure da proiettare, domande alla classe con risposte attese, errori tipici, laboratorio, soluzioni | durata d'aula e quote in `docente`; PDF con `pdf.py docente-lezione-NN` |
| Mappa del corso (`node tools/materiali/mappa.mjs`) | poster A3 e una mappa per modulo, con i prerequisiti | le frecce collegano moduli vicini; i prerequisiti lontani sono scritti nel riquadro |
| Corso derivato (`tools/deriva.py`) | versione breve o per un altro pubblico, da lezioni scelte di un corso esistente | rinumera lezioni e rimandi, segnala quelli verso lezioni escluse in `DERIVAZIONE.md`; ogni lezione ripassa poi il ciclo completo del § 5 |
| SCORM 1.2 (`tools/scorm.py`, collaudo `tools/collaudo_scorm.py`) | pacchetto per piattaforme di formazione in `pacchetti/`, uno SCO per lezione pronta e, con la pagina d'esame attiva e `scorm.esame` (predefinito sì), uno SCO per l'esame finale (§ 6.3); `--senza-esame` lo esclude | comunica punteggio del quiz e stato (soglia `scorm.soglia_superamento`); il collaudo usa un'API SCORM 1.2 simulata in Chrome headless (manifest e file, inizializzazione, esiti dell'esame, LMSFinish; esito in `qualita/collaudo-scorm.json`); xAPI e cmi5 non generati; l'importazione va provata sulla piattaforma `[DA VERIFICARE]` |
| Dati del portale (`tools/analisi_portale.py risposte.csv [completamenti.csv]`) | facilità e discriminazione di ogni domanda, distrattori mai scelti, risposte sbagliate preferite alla corretta, abbandono per lezione | gli utenti non compaiono nel rapporto; le correzioni seguono il ciclo del § 5 |
| Catalogo dei corsi (`tools/catalogo.py <cartella dei corsi>`) | sigle e chiavi ripetute, termini definiti in modo diverso tra corsi e nello stesso corso, lezioni simili tra corsi | ignora le release archiviate (`v.x.y`); le differenze di glossario si rileggono: possono essere omonimi voluti |
| Stima (`tools/stima.py [--profilo]`) | volume, minuti di audio e video, agenti e token | i token si ricavano da consumi misurati (`progetto/agenti-consumi.json`), mai da valori inventati; finché mancano sono `[DA CALIBRARE]` |
| Registro delle fonti (`tools/registro_fonti.py --costruisci`, poi `--controlla`) | registro `progetto/fonti/REGISTRO-FONTI.json` con vista Markdown e dossier `progetto/fonti/DOSSIER-RICERCA.md`, ricavati da fonti, versioni e video di lezioni e monografie (§ 2.1, punti 5–7) | la classificazione per dominio è un punto di partenza: le voci `da_rivedere` si rileggono a mano; `--controlla` esce con 1 se una lezione cita un URL fuori registro |
| Estrazione dei testi (`node tools/estrai.mjs <uscita.json>`) | ogni stringa di ogni lezione con il suo percorso (corpo, quiz, flashcard, riepilogo, fonti) | ingresso comune dei quattro controlli seguenti |
| Gemelli delle correzioni (`tools/gemelli.py <lez.json> [soglia] [rilievo]`) | frasi di lezioni e narrazioni simili al testo vecchio di una correzione registrata in `progetto/correzioni-c1.json` e prive del nuovo (§ 7.1, regola 5) | soglia 0,6 per i casi sicuri, 0,45 per una ricerca larga; non trova le riformulazioni |
| Lezione e narrazione (`tools/narr_check.py <lez.json>`, con `tools/narr_num.py`) | date, articoli e importi che la narrazione audio dice e la lezione no; giorni della settimana errati | i numeri scritti in lettere si leggono con `narr_num.py` |
| Date e termini (`tools/date_check.py <lez.json>`) | giorno della settimana accanto a una data, date impossibili, «N giorni» fra due date che non tornano | utile nei corsi con scadenze e termini |
| Fatti dei fascicoli (`tools/fatti_check.py <lez.json>`) | nei corsi con casi di studio: date, importi e documenti citati che il fascicolo non riporta | i fascicoli si dichiarano in `progetto/registri/fascicoli.json`; accanto si scrive a mano `FATTI-FASCICOLI.md` per i revisori |
| Coerenza delle fonti (`tools/fonti_check.py <lez.json>`) | stessa fonte qualificata in modo diverso fra lezioni (letta, secondaria, da verificare) o con estremi diversi | scrive `progetto/registri/fonti.json` |

Ordine di grandezza misurato su al30 (30 lezioni, livello 2 per entrambi): circa 382 000 caratteri e 425 minuti di audio, circa 409 000 caratteri e 455 minuti di video. Dopo ogni correzione di una lezione si rigenerano copioni, parti cambiate, montaggio, sottotitoli e indice.

### 6.3 Pagina d'esame (facoltativa)

Si attiva con `deliverable.pagina_esame`. Produce `esame.html`, da collegare a mano nell'indice del corso e in `materiali.html`, in cui il discente svolge una prova finale estratta dalle domande del corso. Le regole sono nella sezione `esame` di `parametri.json`. Gli strumenti sono nel modello dalla versione 1.5 e sono stati collaudati per la prima volta su al30 1.5.0.

| Parametro | Default | Note |
|---|---|---|
| `fonte_domande` | `quiz_lezioni` | `quiz_lezioni`; `banca_dedicata` (`esame/banca.js`, `window.BANCA_ESAME`, domande che non compaiono nelle lezioni, stesso schema dei quiz più `bloom` e `lezione`); `misto` |
| `quota_banca` | 0,5 | con `misto`, quota di domande per modulo prese dalla banca dedicata; il resto dai quiz, e se una fonte non basta si completa con l'altra |
| `includi_monografie` | no | sì aggiunge i quiz delle monografie, assegnati al modulo della prima lezione collegata |
| `domande` | 30 | numero di domande per tentativo |
| `min_per_modulo` | 2 | la ripartizione è proporzionale alle lezioni pronte di ogni modulo, mai sotto questo minimo |
| `quota_livelli_alti` | 0,3 | quota di domande con obiettivo da «applicare» in su |
| `fattore_banca` | 3 | domande idonee disponibili per ogni domanda estratta, perché i tentativi non si ripetano |
| `tempo_minuti` | 45 | 0 = nessun limite |
| `tempo_estendibile` | sì | prima di iniziare la persona può raddoppiare o togliere il limite (WCAG 2.1, criterio 2.2.1) |
| `soglia_superamento` | 0,7 | frazione; con SCORM attivo si allinea a `scorm.soglia_superamento`, che è in percentuale (al30: 0,8, come i quiz di lezione) |
| `tentativi` | 0 | 0 = illimitati |
| `attesa_tra_tentativi_ore` | 0 | — |
| `riscontro` | `fine` | `fine` (esito e spiegazioni dopo la consegna), `solo_esito` (spiegazioni solo a esame superato), `immediato` |
| `allenamento` | sì | modalità con riscontro immediato che non conta come tentativo |
| `mescola_opzioni` | sì | la posizione della risposta corretta si ricalcola dopo il mescolamento |
| `attestato` | sì | attestato stampabile di autoverifica |
| `versione_stampabile` | no | riservato a una prova di esempio in PDF con soluzioni separate; non ancora generata |

**Costruzione.** `node tools/materiali/esame.mjs` legge parametri, programma, lezioni pronte, monografie se richieste ed eventuale banca dedicata. Scrive `esame.html` e `esame/banca-compilata.js`, con le sole domande idonee e per ciascuna testo, opzioni, risposta, spiegazione, obiettivo, livello di Bloom, lezione e modulo, più l'elenco delle escluse con il motivo. Con `pagina_esame` falso non genera nulla (`--forza` per una prova). Si rilancia a ogni correzione di una domanda, come gli altri derivati.

**Funzionamento della pagina** (`assets/esame.js`, `assets/esame.css`).
1. Schermata iniziale con numero di domande, tempo, soglia, tentativi rimasti e tipo di riscontro, più la dichiarazione che si tratta di una prova di autoverifica.
2. Estrazione al momento dell'avvio, stratificata per modulo e per livello di Bloom, senza ripetizioni nello stesso tentativo; nei tentativi successivi si preferiscono le domande non ancora viste.
3. Una domanda per schermata, con avanzamento, ritorno, «rivedi dopo» e selezione da tastiera (frecce e Invio); prima della consegna un riepilogo segnala le domande senza risposta. Allo scadere del tempo la prova si consegna da sola, dopo un avviso a cinque minuti dalla fine.
4. Esito con punteggio totale e per modulo, lezioni da ripassare con il collegamento a `lezione-NN.html` e revisione delle risposte secondo `riscontro`.
5. Un tentativo interrotto da una ricarica riprende dal punto lasciato, con il tempo che nel frattempo ha continuato a scorrere.

**Dati nel browser.** Si usa la sola chiave del corso (`<sigla>corso`), sottocampo `esame`: per ogni tentativo data, punteggio, esito e punteggio per modulo, gli identificativi delle domande già viste e lo stato del tentativo in corso. Le risposte date non si conservano dopo la consegna. Il nome per l'attestato si digita al momento della stampa e non si salva.

**Attestato.** Titolo e versione del corso, data, punteggio e piè di pagina del § 0, con la dicitura «Attestato di autoverifica: non è una certificazione e non sostituisce la verifica del portale».

**Banca dedicata** (`fonte_domande: banca_dedicata` o `misto`). Serve quando l'esame deve misurare il trasferimento a casi nuovi e non la ritenzione delle domande già viste nei quiz.
1. Quantità: almeno `fattore_banca` × la quota di ogni modulo (controllo E1); con 30 domande, fattore 3 e quote proporzionali alle lezioni, tre domande per lezione bastano in al30 (90 in tutto).
2. Materia: ogni domanda nasce da un errore tipico, da un'avvertenza o da un obiettivo della lezione indicata in `lezione`, ed è un caso concreto («un collega…», «il servizio…») da risolvere, non una definizione; livelli di Bloom da «applicare» in su; nessun testo uguale a un quiz di lezione (E5).
3. Opzioni: la risposta corretta usa le parole della lezione (E5 ne controlla la presenza nel testo); i distrattori sono errori plausibili, cioè convinzioni sbagliate che un discente può avere, con una giustificazione credibile, non battute o assurdità. La posizione della risposta corretta si distribuisce sulle quattro posizioni.
4. Lunghezza: la risposta corretta non deve essere riconoscibile perché è la più lunga (controllo E6, al massimo il 35% delle domande; il caso vale il 25%). Quando la prima stesura supera la soglia, si allungano i distrattori più deboli con errori plausibili e si accorcia la risposta corretta spostando la motivazione nella spiegazione. In al30 la prima stesura aveva la corretta più lunga in 82 domande su 90.
5. Revisione: la passata P5 della revisione post-rilascio (§ 7.1) rilegge ogni domanda sul testo della lezione; se chi scrive e chi rilegge coincidono, REVIEW lo dichiara.

**Esito per chi ospita la pagina.** Alla consegna di un tentativo, non dell'allenamento, `assets/esame.js` scrive l'esito in `window.ESITO_ESAME` (corrette, totale, punteggio in percentuale, superato, soglia) e lancia l'evento `esame-consegnato`. Il ponte SCORM di `tools/scorm.py` lo usa per l'SCO d'esame: comunica `cmi.core.score.raw` e `passed` o `failed`; un `passed` non torna `failed` con un tentativo successivo e il punteggio comunicato è il migliore; il `masteryscore` dell'SCO è la soglia dell'esame.

**Limite da dichiarare** nella pagina e in REVIEW: le risposte sono nel codice della pagina e chi lo apre può leggerle, anche dentro una piattaforma SCORM. Con `fonte_domande: quiz_lezioni` chi ha svolto i quiz ha già visto le domande, quindi l'esame misura la ritenzione più del trasferimento; con la banca dedicata, chi ripete l'esame molte volte rivede le stesse domande. La prova serve all'autovalutazione; per una valutazione formale si usa la verifica del portale.

**Controlli E** (`python3 tools/valida.py --esame`, che richiama `tools/valida_esame.py`), assegnati al professore e allo studente del comitato; esito in `qualita/esame.json`:
- E1 banca: domande idonee ≥ `fattore_banca` × `domande`, nel totale e per ogni modulo in proporzione;
- E2 copertura: ogni modulo e ogni lezione pronta hanno almeno una domanda idonea, e `quota_livelli_alti` è raggiungibile in ogni modulo;
- E3 integrità: testo, da 2 a 4 opzioni distinte, risposta valida, spiegazione di almeno `spiegazione_caratteri` caratteri, livello di Bloom; nessun testo ripetuto; nessun rimando al contesto della lezione;
- E4 parametri: soglia tra 0,5 e 1; con un limite di tempo, almeno un minuto per domanda; valori ammessi per riscontro e fonte; tentativi e attesa coerenti;
- E5 banca dedicata: nessuna domanda identica a quelle delle lezioni; lezione di riferimento pronta; parole della risposta corretta presenti nel testo della lezione (indizio lessicale, da confermare nella passata P5);
- E6 lunghezza: la risposta corretta è l'opzione più lunga in non più del 35% delle domande.

**Collaudo** in Chrome headless (`python3 tools/collaudo_esame.py`; esito in `qualita/collaudo-esame.json`): estrazione con le quote; tutte le risposte corrette danno «superato» e tutte errate «non superato» con le lezioni da ripassare; un tempo di prova di pochi secondi (`?prova=1&tempo=0.05`) consegna da solo; una ricarica a metà riprende il tentativo; l'allenamento non registra tentativi; la tastiera seleziona un'opzione; l'attestato stampato in PDF contiene nome, dicitura e piè di pagina; nome e risposte non restano nel browser; nessun errore JavaScript. Se trova axe-core (variabile `AXE`, `accessibilita.axe` o `tools/node_modules`) controlla anche sei schermate per WCAG 2.1 AA; altrimenti lo dichiara. Il parametro `?prova=1` espone la risposta corretta solo per il collaudo.

Con il pacchetto SCORM attivo si esegue anche `python3 tools/collaudo_scorm.py`: nell'SCO d'esame l'allenamento non comunica nulla, un tentativo tutto errato dà `failed` con punteggio 0, uno tutto corretto `passed` con 100, un tentativo errato successivo lascia `passed`.

La pagina d'esame va nel pacchetto del portale e nella versione leggera, perché non contiene audio né video.

### 6.4 Funzioni della release 11.0 del portale

Il portale 11.0 legge dalla scheda del corso (`scheda-portale.json`, in `03_sorgenti\corso` e nella copia di `06_portale_html`) quattro campi facoltativi. L'importatore 1.4.0 li porta in `corso.json` del pacchetto; un importatore precedente li ignora senza errori. Se `configura.py` del modello non li scrive ancora, si scrivono a mano in entrambe le copie della scheda e si dichiara nel CHANGELOG.

| Campo | Forma | Che cosa fa nel portale |
|---|---|---|
| `autori` | elenco di `{"nome", "email"}` (o «Nome <email>») | gli autori con un'email collegata a un account del portale possono correggere il corso nell'area redazionale, insieme a chi lo ha caricato e a chi questi abilita (D-208); senza email l'autore resta nel crediti ma non corregge |
| `postura` | `{"predefinita", "minima", "massima"}`, posizioni da 1 a 10 | cursore del gioco del corso (D-213); il docente sceglie la posizione della classe entro l'intervallo |
| `contorno` | `{"vignette": [...], "brani": [...]}` con i file in `contorno/` | vignette e brani mostrati nelle lezioni solo dalla posizione indicata |
| `repository` | `{"proprietario", "repository", "url"}` | origine del corso registrata nel pacchetto (§ 1.1, § 8.1) |

**Postura.** Le dieci posizioni, ciascuna con gli elementi delle precedenti: 1 Istituzionale (avanzamento, attestato), 2 Formale (badge del corso), 3 Sobrio (badge di modulo e lezione), 4 Guidato (ripasso), 5 Equilibrato (sfide e punti; predefinita), 6 Partecipativo (classifica di classe, vignette), 7 Coinvolgente (gare, trofei, vignette in ogni lezione), 8 Competitivo (gare fra classi, premi), 9 Ludico (sigle, celebrazioni, album), 10 Divertente (toni leggeri). La postura agisce **solo sul contorno**: lezioni, quiz, flashcard, laboratorio e verifica finale sono identici a tutte le posizioni. Per i corsi di ambito normativo, sicurezza o PA la proposta è un intervallo basso (per esempio 2–5); il valore si chiede all'utente insieme ai deliverable e si registra in BRIEF. Classifiche, gare e album trattano dati dei dipendenti: nel portale si accendono solo con la DPIA approvata, e il corso non può renderli obbligatori.

**Postura a ogni revisione.** Regola del titolare del 10 dicembre 2026, in vigore dalla 2.2.0 della skill: la postura di un corso già rilasciato non si cambia d'ufficio. Ogni revisione del corso si apre con la domanda se mantenere l'impostazione corrente o modificarla. Per revisione si intende ogni lavoro che porta a una nuova release del corso: revisione post-rilascio (§ 7.1), release di correzione, aggiornamento dei contenuti, riallineamento a un cambio del modello o della skill.
1. Si leggono i valori correnti di `postura` dalla scheda in `03_sorgenti\corso`, dalla copia in `06_portale_html`, da `parametri.json` (sezione `portale`) e da BRIEF. Se le copie non coincidono, la domanda lo dice e riporta i valori di ciascuna, senza sceglierne una.
2. La domanda si pone con AskUserQuestion nel primo giro della revisione e riporta i valori con il nome delle posizioni, per esempio: «Postura attuale: predefinita 3 Sobrio, intervallo da 2 Formale a 5 Equilibrato. La mantengo o la modifico?». Le opzioni sono «Mantieni l'impostazione corrente», per prima e raccomandata, e «Modifica»; con «Modifica» una seconda domanda chiede i nuovi valori di predefinita, minima e massima.
3. Se la scheda non ha il campo `postura`, la domanda lo dice e chiede se lasciare il corso senza postura dichiarata o aggiungerla. Nessun valore si aggiunge d'ufficio.
4. La risposta si registra in `DECISIONI.md` e nel CHANGELOG della release del corso, con la data e i valori prima e dopo, anche quando restano invariati.
5. Se l'utente modifica la postura, i nuovi valori vanno in `parametri.json`, in BRIEF e nelle due copie della scheda. Si controlla che siano interi da 1 a 10 con minima ≤ predefinita ≤ massima. Si segnalano le vignette e i brani con `minima` superiore alla nuova massima, che non compariranno più. Se la massima arriva a 6 o oltre, si ricorda che classifiche, gare e album richiedono la DPIA approvata. Sul pacchetto nuovo si esegue `cpc_postura.py verifica <pacchetto>`.
6. Nelle modalità del § 2.2 la domanda resta obbligatoria. Con `presidiata` e `minima` si pone subito. Con `differita` va in `DOMANDE-APERTE.md` con la scelta provvisoria «mantieni». Con `assente` si mantiene l'impostazione corrente e la scelta si registra come `PROVVISORIA` in `DECISIONI.md`, da rivedere con l'utente. In nessuna modalità la postura cambia senza una risposta dell'utente.

**Contorno.** Vignette: `lezione` (id `lNN`), `file` (`contorno/*.webp|png|jpg|svg`), `alt`, `credito`, `licenza`, `revisione` (data della revisione umana), `prompt` (solo per le vignette generate con IA, § 4.2) e `minima` (posizione da cui compare, di solito 6 o 7). Brani: `file` (`contorno/*.mp3`), `titolo`, `trascrizione` (`contorno/*.txt`, obbligatoria), `servizio` (registrazione propria o servizio di generazione), `licenza` e `minima` (di solito 9). I brani non partono da soli, e il portale non li scarica finché lo studente non li avvia. Un servizio di musica generativa si usa solo con termini d'uso verificati per una pubblica amministrazione [DA VERIFICARE caso per caso], e la verifica si scrive nel registro delle fonti. Nessun personaggio, logo o marchio riconoscibile nelle vignette (§ 0). Dopo il pacchetto si eseguono `cpc_postura.py verifica <pacchetto>` e, se il corso si produce a due posture, `cpc_postura.py confronta <A> <B>`, che dimostra la didattica identica.

**Gioco nel portale.** Il portale ricava dal corso, senza altri campi:
- il gioco «Esagono» dalle flashcard;
- le prove d'allenamento dai quiz delle lezioni: 2 punti per risposta corretta, 20 per una sfida vinta (almeno 5 domande, tutte corrette), quindi i quiz di una lezione non scendono sotto 5 anche dove `minimi_portale` lo consentirebbe;
- punti per lezione (10), modulo (30) e corso completato (100), con trofei a 100, 300 e 600 punti;
- badge di corso, modulo e lezione dal completamento.
Nomi e testi del gioco sono del portale: il corso non scrive classifiche, punteggi o premi nelle proprie pagine.

**Versione e piè di pagina.** Il portale mostra la versione del corso in cima alle sue pagine, dal codice `<id>@<versione>`, e nel piè di pagina il marchio del corso (crediti, licenza, copyright) gestito dall'editor del marchio. Un cambiamento a lezioni, verifica finale o motore richiede una versione nuova nella scheda: la sincronizzazione del portale (`tools/sincronizza_corsi.py`) riconosce la release dalla scheda pubblicata in `06_portale_html` e blocca un cambiamento sostanziale a versione invariata.

**Preverifica.** Prima della consegna il pacchetto esportato passa per la preverifica del portale (`cpc_preverifica.py --pacchetto <pacchetto esportato> --testo`, con `--precedente` per una release successiva). Il rosso blocca la consegna; il giallo si consegna solo con il motivo scritto nel CHANGELOG, perché nel portale andrà accettato da chi può correggere il corso.

### 6.5 Licenza del corso (linea 12 del portale)

Regola del titolare del 12 dicembre 2026, in vigore dalla 2.4.0 della skill. Il portale esiste in due linee: la 11 è gratuita e comprende i corsi gratuiti; la 12 è a pagamento, nasce senza corsi e li installa come pacchetti firmati, uno per corso. Ogni corso dichiara quindi nella scheda come si distribuisce.

| Campo | Valori | Che cosa fa |
|---|---|---|
| `distribuzione.licenza_richiesta` | `true` o `false` | con `true` il portale 12 installa il corso solo con una licenza che comprende `corso/<sigla>` o `corso/*` |
| `distribuzione.diritti` | `vendibile`, `solo_cliente`, `da_verificare` | esito della verifica dei diritti sui contenuti; con `da_verificare` il pacchetto in vendita non si costruisce |

Esempio: `"distribuzione": {"licenza_richiesta": true, "diritti": "vendibile"}`. In `parametri.json` si scrive in `portale.campi_extra`, così `configura.py` lo riporta nella scheda; la copia in `06_portale_html` deve coincidere.

**Domanda all'avvio.** Nei primi giri del § 1.1, e alla ripresa di un corso che non ha il campo, si chiede: «Questo corso sarà gratuito o richiederà una licenza?». Non c'è un valore predefinito: senza risposta il campo non si scrive e la domanda va in `DOMANDE-APERTE.md`. La risposta si registra in BRIEF e in `DECISIONI.md`.

**Se il corso richiede una licenza:**
1. *Testi.* I valori del § 0 («per il libero uso didattico», «Libero uso didattico») contraddicono la vendita: crediti e licenza si cambiano nella sezione `committente` e si rilancia `configura.py`, poi `tools/controllo_piede.py`. Il testo della licenza d'uso lo fornisce o lo approva l'utente: la skill non lo inventa.
2. *Diritti.* Si verificano prima di scrivere `vendibile`: titolarità degli autori, apporto di un ente o di un ufficio pubblico (compreso quello citato nei crediti), licenze di immagini, video, caratteri e brani (esclusi quelli «non commerciale»), termini dei servizi di IA, marchi, documenti dell'utente in `inbox`. L'esito, voce per voce, va nel registro delle fonti. Un dubbio si scrive `da_verificare`. È una ricognizione, non un parere legale.
3. *Versioni già distribuite.* Se una versione precedente è uscita come libera, lo si dice all'utente: chi l'ha ricevuta conserva quella licenza.

**Pacchetto.** Dopo la preverifica del § 6.4, dalla radice del repository del portale 12:

`python tools/costruisci_patch.py corso --versione <versione> --corsi <sigla> --scheda <scheda-portale.json> --cartella-corsi <cartella dei pacchetti> --chiave <chiave di rilascio> --uscita <cartella>`

Esce `corso-<sigla>-<versione>.patch`, con prodotto, licenza e diritti presi dalla scheda. Lo strumento si ferma se la scelta manca, se i diritti sono da verificare, se la scheda parla di libero uso o se la versione non coincide. La firma del pacchetto richiede il consenso dell'utente.

**Licenza del cliente.** Si emette con `tools/emetti_licenza.py emetti` (istruzioni in `licenze/LEGGIMI.md` del repository del portale 12), solo su richiesta esplicita dell'utente, che fornisce intestatario, identificativo dell'installazione, prodotti e scadenze. Si controlla con `verifica --prodotto corso/<sigla>`.

**Riservatezza.** Le chiavi private e le licenze emesse, che contengono il nome del cliente, non entrano mai nella cartella del corso, nel pacchetto, nelle copie del § 8.1 o nei log. Il controllo dei segreti del § 8.1 le cerca.
