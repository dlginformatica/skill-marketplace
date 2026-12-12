# corso-portale-autoformazione — § 7 — Verifiche continue e incrociate

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0.

## 7. Verifiche continue e incrociate

A ogni lezione si eseguono i passi 3–5 del § 5. Prima di ogni release si fa la **riverifica dell'intero corso**:

1. **Rimandi interni.**
   - Estrarre ogni «lezione N», «come visto nella lezione N», «monografia X».
   - Controllare che la lezione citata tratti l'argomento (titolo, più conteggio delle parole chiave nel suo file).
   - Il validatore non lo fa: è il controllo che trova più errori.
2. **Coerenza dei valori.**
   - Valori predefiniti, porte, versioni e soglie coincidono in lezioni, monografie, quiz, flashcard, `versioni` e strumenti.
   - Le divergenze tra fonti ufficiali si espongono, non si appiattiscono.
   - I valori che cambiano spesso si rileggono sulla fonte primaria.
3. **Quiz e flashcard.** Nessuna domanda duplicata senza dichiararlo; nessuna flashcard con lo stesso titolo e significato diverso; risposta corretta non sistematicamente la più lunga.
4. **Conteggi.** LEGGIMI, README, CHANGELOG e scheda del portale: ogni numero ricalcolato dai sorgenti (quiz, flashcard, esercizi, figure e figure animate, pagine, voci di glossario).
5. **Stile.** Intensificatori vuoti, frasi oltre la soglia, punti esclamativi, frasi vietate. Si tolgono solo dove il termine non distingue il reale dal dichiarato.
6. **Glossario.** Ogni `[[termine]]` si risolve e ogni voce è richiamata.
7. **Riservatezza.** Grep di host interni, `password=` seguito da un valore, chiavi, la denominazione societaria del committente.
8. **Parametri.** Ogni lezione rispetta le soglie del § 1.4 in vigore; ogni deliverable attivo esiste per tutte le lezioni; nessun deliverable disattivato è rimasto nel pacchetto.
9. **Materiali.** Dopo ogni correzione si rigenerano tutti i derivati della lezione (manuale, presentazione, volumi, ripasso, glossario, Slides), poi `qa_pdf.py` e la verifica del MANIFEST.
10. **Audio e video.** Se il livello è maggiore di 0: ogni copione corrisponde alla versione corrente della lezione; `multimedia.py verifica` senza anomalie; trascrizioni e sottotitoli presenti; nessun dato riservato nei copioni; voce identica in tutto il corso.
11. **Comandi** (`tools/comandi.py --esegui`): sintassi della shell, programma in `comandi_ammessi`, opzioni presenti nell'aiuto del programma installato, esecuzione dei soli comandi di lettura in una cartella temporanea. Installazioni (`--installa`) solo nel container o nella macchina virtuale e solo con il consenso preventivo; mai sul PC dell'utente senza consenso. I comandi con programma assente restano verificati sulla documentazione.
12. **Collegamenti** (`tools/link.py`): ogni URL di lezioni, monografie e registro, compresi i video. Gli esiti dovuti all'ambiente (GitHub bloccato, rete) e anche «rotto» e «video_rimosso» si confermano con l'agente (`--elenco`, WebFetch o browser, `--esiti`) prima di correggere la lezione.
13. **Accessibilità** (`tools/accessibilita.py`, axe-core, WCAG 2.1 AA): nessuna violazione di gravità `serious` o superiore senza motivazione in REVIEW. La prova da tastiera e con lettore di schermo resta manuale e si dichiara. Piè di pagina (`tools/controllo_piede.py`, esito in `qualita/piede.json`): tutte le pagine HTML conformi, con copyright e riga sull'intelligenza artificiale presi da `committente` nei parametri; esclusi solo i sorgenti delle Slides su claude.ai. Si rilancia dopo ogni rigenerazione di pagine o materiali.
14. **Aggiornamenti** (`tools/sorveglianza.py`): nuove versioni dei programmi trattati, pagine di riferimento cambiate, lezioni con verifica più vecchia di `ciclo_revisione_mesi`. Le fonti non raggiungibili dall'ambiente si leggono con l'agente e si integrano con `--esiti`. Su richiesta dell'utente la sorveglianza diventa un'attività pianificata (cadenza in `sorveglianza.cadenza`) che lancia lo script, controlla con l'agente le fonti rimaste, scrive il rapporto e avvisa solo se ci sono novità; non modifica le lezioni.
15. **Lectio criticae.** REVIEW.md con almeno tre punti deboli sostanziali e un'obiezione minima al risultato.
16. **Pagina d'esame**, se attiva: `esame.mjs` rilanciato dopo l'ultima correzione di una domanda, controlli E e collaudo del § 6.3 senza rilievi, campo `esame` della scheda del portale coerente con i parametri, collegamenti da indice e materiali, limite dell'autoverifica dichiarato in REVIEW.
17. **Importazione nel portale.** Dalla radice del repository del portale (`D:\Claude\Claude.portale.pfi\Claude.portale.corsi.it`): `python tools/prove_10/allineamento_modello.py --skill <questo SKILL.md> --corsi <cartella che contiene il corso> --browser`. La prova importa il corso con l'importatore del portale, controlla che immagini, audio, video, pagina d'esame, monografie e strumenti arrivino nel pacchetto, che il JavaScript sia valido e che le pagine si aprano in Chromium senza errori. Fallisce anche quando questa skill nomina una caratteristica (campo, tipo di blocco o di domanda, campo della scheda, parametro dell'esame, deliverable) che il contratto dell'importatore (`contratto_modello.json`) non conosce: in quel caso si aggiorna prima l'importatore. Ogni modifica di questa skill che aggiunge una caratteristica va segnalata al progetto del portale. La versione della scheda del portale deve coincidere con `versione` di `scheda-portale.json`.
18. **Licenza del corso** (§ 6.5): campo `distribuzione` presente e uguale nelle due copie della scheda; se `licenza_richiesta` è `true`, diritti verificati nel registro delle fonti e nessun «libero uso» in scheda, crediti e piè di pagina; nessuna chiave privata o licenza emessa nella cartella del corso.

Modifiche sempre chirurgiche: read-modify-write in Python con assert sul numero di occorrenze, dopo una copia di sicurezza dei sorgenti.

### 7.1 Revisione post-rilascio a cicli

Nei corsi già rilasciati sono emersi errori anche al quarto o quinto giro: rimandi sbagliati, valori incoerenti tra lezioni, refusi, verifiche dichiarate ma non fatte, derivati non rigenerati. Le cause ricorrenti:
- lo stesso sguardo che ha scritto rilegge, e vede ciò che si aspetta;
- dopo una correzione si rilegge solo il punto corretto, non le sue conseguenze altrove;
- molti controlli (rimandi, coerenza tra lezioni, correttezza delle risposte) non sono automatici;
- un errore trovato in un punto non si cerca negli altri punti dove può ripetersi;
- la stanchezza e l'ordine sempre uguale di lettura.

Per questo, dopo ogni release (e quando l'utente lo chiede, e alla cadenza `revisione_post.cadenza`), si fa una revisione a cicli, regolata dalla sezione `revisione_post` di `parametri.json`.

**Passate di ogni ciclo.**

| Passata | Chi | Che cosa controlla |
|---|---|---|
| P0 automatica | `python3 tools/revisione_post.py --ciclo N` | rimandi a lezioni inesistenti e «prossima» incoerente; valori diversi per la stessa variabile, opzione o porta; tipografia; accenti mancanti; domande duplicate, risposta nella domanda, flashcard ripetute; glossario; marcatori e date di verifica; conteggi dei documenti contro i sorgenti; derivati più vecchi della lezione; riservatezza. Scrive anche `RIMANDI-<data>-cN.md` con tutti i rimandi interni ordinati per somiglianza |
| P1 rimandi e sequenza | agente | ogni riga di `RIMANDI`: apre la lezione citata e conferma che tratti ciò che la frase le attribuisce; ripasso, prerequisiti e «prossima» coerenti con l'ordine reale |
| P2 coerenza dei valori | agente | ogni numero, valore predefinito, porta, versione, nome di comando o di variabile: uguale in lezioni, monografie, quiz, flashcard, strumenti, appendici e materiali; le differenze volute sono dichiarate nel testo |
| P3 fonti e verifiche | agente | ogni versione, comando, valore e requisito riletto sulla fonte primaria alla data (`fatti`: `tutti` o `campione`); ogni `[DA VERIFICARE]` e ogni `daVerificare` tentato di nuovo; collegamenti (`link.py`) e comandi (`comandi.py`); una verifica dichiarata ma non documentata conta come non fatta |
| P4 lingua e tipografia | agente | lettura integrale, frase per frase, della forma Markdown di ogni lezione e monografia: refusi, concordanze, punteggiatura, accenti, maiuscole, unità, virgolette, frasi troppo lunghe, divieti di stile della skill |
| P5 didattica e verifica | agente | per ogni domanda, comprese quelle della banca d'esame dedicata: la risposta corretta è sostenuta dal testo della lezione e i distrattori sono davvero sbagliati; spiegazioni corrette; flashcard coerenti con la lezione; soluzioni degli esercizi e dei casi corrette; laboratorio eseguibile nell'ordine scritto |
| P6 derivati e pacchetto | agente | manuali, PDF (`qa_pdf.py`, OCR a campione), presentazioni locali e Slides su claude.ai, `materiali.html` e collegamenti, scheda del portale, LEGGIMI, README, CHANGELOG, MANIFEST verificato su D:, accessibilità (`accessibilita.py`) |
| P7 lettore | agente nel ruolo dello studente da zero | segue nel browser lezione e laboratorio come un discente: passi mancanti, termini non spiegati, figure che non corrispondono al testo, istruzioni ambigue |
| P8 avversario | agente nel ruolo di revisore ostile | cerca errori di ogni tipo con l'obiettivo di trovarne; se non ne trova, motiva perché, lezione per lezione |

**Regole.**
1. **Indipendenza.** Le passate P1–P8 sono agenti separati, senza il contesto della scrittura e senza i rilievi dei cicli precedenti, per non leggere con le stesse attese. Con il profilo `economico` (§ 2.3) le esegue il principale, una passata alla volta e mai due nella stessa lettura.
2. **Ordine variato.** Ogni ciclo cambia l'ordine delle lezioni (diretto, inverso, a rotazione) e l'assegnazione delle lezioni agli agenti.
3. **Copertura.** Il primo ciclo è completo per tutte le passate. Nei successivi P0, P2 e P6 restano complete; le altre leggono le lezioni toccate dalle correzioni più un campione a rotazione (`campione_rotazione`, default un terzo), finché ogni lezione è stata letta almeno `letture_minime_per_lezione` volte da ogni passata.
4. **Conferma.** Ogni rilievo, automatico o di un agente, si conferma leggendo il punto prima di correggere. I falsi positivi si annotano in REVIEW; le parole corrette sconosciute al dizionario vanno in `parole_ammesse`.
5. **Errore gemello.** Ogni errore confermato si cerca in tutto il corso (stessa frase, stesso valore, stesso rimando, stessa forma) prima di chiudere il rilievo.
6. **Correzione e propagazione.** Correzione chirurgica, poi rigenerazione di tutti i derivati della lezione (pagina, Markdown, manuale, presentazione, PDF, volumi, Slides) e rilancio di validatore e collaudo sulla lezione.
7. **Registro.** `progetto/REGISTRO-ERRORI.json` contiene, per ogni rilievo confermato: ciclo, passata, gravità, classe (rimando, valore, fatto, fonte, refuso, punteggiatura, quiz, didattica, derivato, conteggio, accessibilità, riservatezza), luogo, prova, correzione e causa, cioè perché i controlli precedenti non l'avevano trovato. Il registro mostra la curva dei rilievi per ciclo: se non scende, si cambia metodo prima del ciclo successivo.
8. **Gravità.** Critica: fatto, comando o norma errati, rischio di sicurezza o riservatezza. Alta: rimando sbagliato, valore incoerente, risposta di quiz errata, derivato non aggiornato. Media: verifica mancante, refuso che cambia il senso, conteggio errato. Bassa: tipografia.
9. **Criterio di uscita.** Si ripete il ciclo finché `giri_puliti_richiesti` cicli consecutivi (default 2) non trovano rilievi di gravità `gravita_bloccante` (default media) o superiore, con almeno `cicli_minimi` e al massimo `cicli_massimi` cicli (default 2 e 6). Oltre il massimo si apre un blocker con i rilievi residui e la curva del registro.
10. **Apprendimento.** Una classe di errore trovata due volte diventa un controllo automatico: controllo personalizzato in `parametri.json` (§ 1.5) o nuova regola in `revisione_post.py`, annotata nel LEGGIMI del modello. Così il corso successivo la intercetta prima del rilascio.
11. **Rilascio di correzione.** Le correzioni escono come release di correzione (x.y.z, o minore oltre `soglia_variazione_major` dei file), con CHANGELOG ordinato per classe di errore e REVIEW che riporta cicli, passate, rilievi per ciclo, falsi positivi e ciò che non è stato controllato.
12. **Modalità non presidiata.** La revisione gira per intero anche senza l'utente; le correzioni di fatti si basano solo su fonti primarie verificate, mai su scelte provvisorie.
13. **Postura.** Prima del primo ciclo si chiede all'utente se mantenere la postura del corso sull'impostazione corrente o modificarla, secondo il § 6.4 («Postura a ogni revisione»). La risposta si registra in `DECISIONI.md` e nel CHANGELOG della release di correzione; la revisione non cambia la postura senza quella risposta.

Limiti dello strumento automatico, da dichiarare: il dizionario italiano usato conosce poche forme flesse, quindi il controllo ortografico esteso è spento per default e resta quello degli accenti mancanti; il punteggio dei rimandi confronta parole, non significati, e serve solo a ordinare l'elenco che P1 legge per intero.
