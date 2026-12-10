# corso-portale-autoformazione — § 2.1–2.3 — Ricerca preliminare, modalità non presidiata, numero di agenti

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0.

### 2.2 Modalità non presidiata

La sezione `presidio` di `parametri.json` stabilisce quanto ci si ferma a chiedere. La modalità si propone all'avvio (§ 1.1 punto 3); si attiva anche con una frase dell'utente come «lavora non presidiato», «chiedimi il meno possibile», «chiedimi tutto alla fine», «non chiedermi niente», che vale per il lavoro in corso e si registra in `DECISIONI.md`.

| Modalità | Comportamento |
|---|---|
| `presidiata` (default) | si chiede ai cancelli del § 2 e quando un'assunzione sostanziale non si può risolvere con le fonti |
| `minima` | si chiede solo ciò che non si può assumere senza rischio di rifare il lavoro: oggetto del corso ambiguo e scelte che decidono l'indice. Il resto si decide con i default e si registra |
| `differita` | non ci si ferma mai. Ogni domanda va in `DOMANDE-APERTE.md` con la scelta provvisoria applicata; si lavora su tutto il resto; alla fine si pongono le domande in un solo giro e si applicano le risposte |
| `assente` | non si chiede mai: si decide, si registra e si consegna. Le domande restano in `DOMANDE-APERTE.md` come elenco delle scelte fatte, da rivedere quando l'utente vuole |

Regole comuni alle modalità non presidiate:
1. **Consensi preventivi.** Le azioni che altrimenti richiedono il consenso (installazioni, cancellazioni, sincronizzazione su D:, copie su Google Drive e GitHub del § 8.1, pubblicazione delle Slides, crediti di sintesi, registrazioni dello schermo) si eseguono solo se figurano in `consensi_preventivi`. Le altre si preparano e si mettono tra le domande finali. La regola dell'utente sulle installazioni resta soddisfatta perché il consenso è dato prima, per iscritto, nei parametri.
2. **Sempre esclusi.** Le voci di `sempre_esclusi` non si eseguono in nessuna modalità: si preparano fino all'ultimo passo e si lasciano all'utente.
3. **Scelte provvisorie.** Ogni scelta presa al posto dell'utente è la lettura più ragionevole, motivata in una riga, registrata in `DECISIONI.md` con l'etichetta `PROVVISORIA` e collegata alla domanda. Nessuna scelta provvisoria può inventare fatti: ciò che non si verifica resta `[DA VERIFICARE]`.
4. **Ordine di lavoro.** Si procede prima sulle unità che non dipendono da domande aperte; quelle che ne dipendono si fanno con la scelta provvisoria e si segnano, così la risposta finale tocca solo loro. Le parti la cui riscrittura costerebbe di più (indice, numero di lezioni, comitato) si fissano subito con i default, perché cambiarle alla fine costa più di ogni altra correzione.
5. **Cancelli.** I cancelli del § 2 che aspettano l'utente (indice, pilota, voce degli audio) si superano con la scelta provvisoria; i cancelli tecnici (validatore, soglie, collaudo, MANIFEST) restano obbligatori e non si saltano.
6. **Permesso di cancellazione.** Se non è tra i consensi o la richiesta non trova risposta, i file da togliere vanno in `_to_delete/` dentro la cartella del corso.
7. **Errori.** Uno strumento che fallisce si riprova una volta, poi si passa a una via alternativa o si segna il punto nelle domande finali e si continua sul resto.
8. **Cambio in corsa.** L'utente può cambiare modalità in ogni momento; il cambio si registra e vale dal passo successivo. Passando a `presidiata`, si pongono subito le domande già aperte.

File `DOMANDE-APERTE.md` (in `progetto/`, poi in `00_handoff`), una voce per domanda:
- numero, fase e lezioni interessate;
- domanda in una frase;
- due o tre opzioni, con quella applicata in grassetto e il motivo;
- costo di cambiarla (file da rifare, tempo stimato);
- stato: aperta, confermata, cambiata.

Al massimo `max_domande_finali` voci: le minori si raggruppano. In chiusura, se l'utente c'è, le domande si pongono con AskUserQuestion, quattro per giro, nell'ordine del costo di cambiarle; le risposte si applicano solo alle unità segnate, poi si ripetono i controlli delle parti toccate e la riverifica del § 7 limitata a quelle parti. Se l'utente non c'è, la consegna è marcata «condizionata alle domande aperte» e la si comunica con SendUserMessage (e notifica, se `notifica_fine`), indicando il file delle domande e la prima da guardare.

### 2.3 Numero di agenti (fretta e consumo di token)

La sezione `agenti` di `parametri.json` stabilisce quanti agenti lavorano insieme e su quali fasi. La scelta del profilo vale come richiesta esplicita dell'utente di usare agenti. Il profilo si propone all'avvio (§ 1.1 punto 3) e si cambia in ogni momento con frasi come «ho fretta», «risparmia token», «usa più agenti», «fai tutto da solo».

| Profilo | Agenti contemporanei | Che cosa si divide | Ritmo e consumo |
|---|---|---|---|
| `economico` | 1 (solo il principale) | nulla | il più lento, il minor consumo |
| `bilanciato` (default) | fino a 4 | ricerca preliminare, un agente per modulo; revisore indipendente a campione (una lezione per modulo); una verifica finale separata | scrittura in sequenza, coerenza massima |
| `rapido` | fino a 6 | come `bilanciato`, più scrittura in parallelo, un agente per modulo; revisore indipendente su ogni lezione | più veloce, consumo alto |
| `massimo` | fino a 8 | come `rapido`, più un agente per ogni revisore del comitato e due verifiche finali indipendenti | il più veloce e il più accurato, consumo massimo |

Ogni profilo fissa `paralleli_max`, `ricerca`, `scrittura`, `comitato`, `revisore_indipendente`, `verifica_finale_agenti` e il modello per ruolo (`ricerca`, `scrittura`, `revisione`, `controlli_meccanici`; `principale` significa che il compito resta all'agente che coordina). I campi si cambiano uno per uno in `sovrascrivi`. Il consumo relativo dei profili non è un numero fisso: ogni agente parte senza il contesto della conversazione e deve rileggere parametri, indice e documenti, quindi più agenti significa più token anche a parità di lavoro.

Regole:
1. **Il principale coordina.** Solo l'agente principale parla con l'utente, aggiorna `assets/pronte.js`, STATUS, CHANGELOG e MANIFEST, sincronizza su D:, pubblica le Slides, usa crediti di sintesi ed esegue ogni azione soggetta a consenso. Gli altri agenti producono file e rapporti.
2. **Contratto di scrittura.** Prima di dividere la scrittura il principale scrive `progetto/CONTRATTO-SCRITTURA.md`: indice con titolo e oggetto di ogni lezione, termini di glossario canonici, valori canonici (versioni, porte, valori predefiniti con fonte), rimandi ammessi tra moduli, regole di stile, soglie del § 1.4. Ogni agente di scrittura riceve il contratto, i parametri, il dossier del suo modulo e lo schema del § 3, e scrive solo i file del suo modulo.
3. **Briefing completo.** Il compito di ogni agente è autosufficiente: obiettivo, file da leggere, file da scrivere, controlli da eseguire (`bin/ciclo.sh` sulle sue lezioni), formato del rapporto finale, divieti (riservatezza, nessuna installazione, nessuna azione esterna).
4. **Domande.** Gli agenti non chiedono all'utente: restituiscono i dubbi al principale, che li gestisce secondo la modalità del § 2.2.
5. **Esiti come dati.** Ciò che un agente restituisce si verifica come ogni altro output: validatore, montaggio guardato, fonti nel registro. Un agente che dichiara «fatto» senza esito del validatore non ha finito.
6. **Integrazione.** Dopo ogni gruppo di lezioni scritte in parallelo il principale esegue subito i punti 1, 2 e 6 della riverifica del § 7 sui moduli coinvolti: è lì che la scrittura parallela produce incoerenze.
7. **Revisori indipendenti.** Un revisore indipendente non ha visto la scrittura: riceve solo la lezione renderizzata, i parametri e i criteri del suo ruolo, e restituisce voti e rilievi.
8. **Tetto di token.** `budget_token` (0 = nessun tetto) è una stima: dopo la prima unità di ogni tipo (una ricerca di modulo, una lezione, una revisione) si misura il consumo, se lo strumento lo riporta, e si proietta sul resto. Oltre `soglia_avviso_budget` si passa al profilo inferiore e lo si registra; se il tetto non basta neppure con `economico`, si avvisa l'utente (o si mette tra le domande finali) prima di proseguire. I cancelli tecnici non si saltano mai per risparmiare.
9. **Registro.** `progetto/AGENTI.md` riporta, per ogni agente: ruolo, modello, compito, file prodotti, esito, consumo se noto. Il riepilogo va nell'handoff.

### 2.1 Ricerca preliminare

Prima dell'indice si raccoglie tutto il materiale esistente sull'oggetto del corso. Prima si guarda la cartella `inbox/`, poi il resto. Serve a due cose: fondare i contenuti su fonti verificate e scoprire che cosa insegnano già gli altri, i dubbi ricorrenti degli utenti e gli errori più frequenti.

**1. Inbox dell'utente.** `inbox/` nella cartella del corso raccoglie documenti, manuali, appunti, presentazioni, esportazioni e registrazioni dell'utente.
- Ogni file si legge per intero con lo strumento adatto al formato e si registra nel registro delle fonti (tipo `interna`, affidabilità secondo la natura del documento).
- Prevale sulle fonti esterne per i fatti dell'organizzazione (R34.5).
- Non va nel pacchetto del portale. I contenuti riservati o con dati personali non si citano né si copiano nelle lezioni: si pseudonimizza o si chiede.

**2. Canali di ricerca**, in quest'ordine di autorità:

| Canale | Uso | Affidabilità tipica |
|---|---|---|
| Documentazione ufficiale, release notes, repository e issue tracker del progetto | fatti, versioni, comandi, valori predefiniti | 5 |
| Manuali ufficiali, norme e standard | struttura del sapere, requisiti | 5 |
| Articoli accademici e riviste specializzate | concetti, misure, confronti | 4 |
| Manuali e guide non ufficiali, blog tecnici d'autore | percorsi didattici, esempi, trucchi d'uso | 3 |
| YouTube (con trascrizione, se disponibile) | dimostrazioni, video da consigliare in italiano | 2–3 |
| Forum dei progetti, Stack Exchange, Reddit, gruppi e pagine pubbliche di Facebook | dubbi ricorrenti, errori tipici, problemi reali | 2 |

Regole:
- Si cerca in italiano e in inglese.
- Se è installata la skill `ricerca-internet`, la si usa per query mirate, registro e trascrizioni; per argomenti ampi si può usare `deep-research`.
- Forum, Reddit, Facebook e video servono a capire che cosa confonde gli utenti e quali errori capitano. Non sono base unica di un fatto: ogni fatto che entra in una lezione deve avere una fonte con affidabilità almeno `affidabilita_minima_per_fatti`, oppure la marcatura `[DA VERIFICARE]`.
- Su Facebook e simili si consultano solo contenuti pubblici. Non si riportano nomi, profili o messaggi di persone private; il dubbio si riformula in modo anonimo.

**3. Siti ad accesso riservato** (portali con iscrizione, documentazione per clienti, riviste in abbonamento):
- Si accede solo dal browser, con la sessione aperta dall'utente. Se serve l'accesso, si apre la pagina e si chiede all'utente di entrare lui.
- Le credenziali non si chiedono in chat, non si scrivono in file, log, registro, memoria o parametri, e non si usano in script.
- Il contenuto riservato si usa per studiare e verificare, si cita con titolo, data e indirizzo e non si riproduce: niente paragrafi copiati, niente immagini, niente pagine allegate al corso. Restano salvi i termini d'uso del sito.

**4. Diritto d'autore.** Manuali, riviste e video altrui si leggono e si citano; nel corso si scrive con parole proprie. Citazioni testuali solo brevi e tra virgolette, con la fonte. Le immagini seguono il § 4.1.

**5. Registro delle fonti** (`progetto/fonti/REGISTRO-FONTI.json`, con vista Markdown). Ogni voce contiene:
- id, titolo, autore o editore, URL o file di `inbox/`;
- canale, lingua e data di consultazione;
- affidabilità da 1 a 5, con motivo;
- tipo (`primaria`, `secondaria`, `interna`, `comunitaria`);
- accesso (`pubblico` o `riservato`);
- licenza o termini d'uso;
- lezioni in cui è usata;
- note su conflitti con altre fonti (R40).

**6. Dossier di ricerca** (`progetto/fonti/DOSSIER-RICERCA.md`), un capitolo per modulo previsto:
- che cosa dicono le fonti primarie;
- come lo insegnano i corsi e le guide esistenti;
- dubbi ed errori ricorrenti emersi da forum e video;
- video in italiano candidati, con data di verifica;
- conflitti tra fonti;
- lacune e punti `[DA VERIFICARE]`.

Il dossier si mostra all'utente insieme alla proposta di indice. L'indice deve coprire i dubbi ricorrenti e dichiarare ciò che resta fuori.

**7. Durante la scrittura.** Le fonti di ogni lezione (`fonti`, `versioni`, `video`) provengono dal registro, e ogni lezione ne usa almeno `fonti_minime_per_lezione`. Se emerge una fonte nuova si aggiunge prima al registro. La riverifica globale (§ 7) controlla che ogni URL citato nelle lezioni sia nel registro.
