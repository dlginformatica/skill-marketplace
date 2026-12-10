# DPIA-IT — Manuale di installazione e uso
**Progetto:** DPIA-IT | **Versione:** v.7.1 | **Data:** 2026-12-07
**Autori:** Committente, Claude Fable 5.1, Claude Opus 5.5 (v.7.0, v.7.1) | **Hash:** v. MANIFEST.md | **Classificazione:** USO INTERNO

IDENTITÀ: dpia-it v7.1 — codice 694FA9 — gate 2026-12-07

*Ideata e realizzata da Gaetano Giarrusso e Claude Cowork. Uso libero e gratuito.*

# Parte I — Introduzione

## 1. A chi serve questo manuale

Questo manuale è destinato a chi deve produrre o sorvegliare una Valutazione
d'Impatto sulla Protezione dei Dati (DPIA) usando la skill `dpia-it`: titolari del
trattamento e loro delegati, consulenti privacy, funzionari di PMI e PA, uffici di
gestione dei sistemi informativi che predispongono la bozza per il titolare, DPO che
devono sorvegliare il processo. Non presuppone esperienza con il software PIA della
CNIL né familiarità con le metodologie di analisi del rischio: i concetti necessari
sono spiegati nel capitolo 3.

Il manuale è organizzato in otto parti: introduzione e concetti (I), installazione
(II), uso della Modalità B — valutazione di necessità (III), uso della Modalità A —
DPIA completa (IV), gestione degli output e riesame (V), lo strumento del compilatore
con le sue undici funzioni (VI), il profilo "Ufficio IT" per la conservazione dei log
(VII), domande frequenti (VIII), più sette appendici di riferimento rapido.

## 2. Che cosa è la DPIA e che cosa fa la skill

La DPIA (art. 35 del Regolamento (UE) 2016/679, "GDPR") è il processo con cui il
titolare, **prima di iniziare** un trattamento che può presentare un rischio elevato
per i diritti e le libertà delle persone, descrive il trattamento, ne valuta
necessità e proporzionalità, analizza i rischi per gli interessati e definisce le
misure per affrontarli. Non è un modulo da compilare: è un'analisi documentata, che
il Garante può chiedere di esibire. L'omissione è sanzionabile fino a 10.000.000 EUR
o, per le imprese, fino al 2% del fatturato mondiale annuo (art. 83, par. 4,
lett. a).

La skill `dpia-it` conduce l'intero processo in forma di conversazione guidata
dentro Claude, in due modalità e un profilo:

| Modalità | Quando usarla | Risultato |
|---|---|---|
| **B — Valutazione di necessità** | Non sai se la DPIA è obbligatoria per un caso d'uso | Verdetto motivato (obbligatoria / raccomandata / non richiesta) + atto formale firmabile |
| **A — DPIA completa** | Devi produrre la DPIA | Documento completo in DOCX + PDF + Markdown, con mappa dei rischi, piano d'azione, sezione per il parere del DPO e rapporto del quality gate |
| **Profilo "Ufficio IT"** (si somma alla Modalità A) | Il trattamento riguarda sistemi, rete, posta elettronica, accessi amministrativi, videosorveglianza, o devi verificare la conservazione dei log | Allegato D con l'inventario dei log e l'esito di conformità per servizio; bozza di accordo sindacale quando serve la garanzia dell'art. 4 della l. 300/1970 |

La base metodologica è il metodo PIA della CNIL (l'autorità francese), nella
versione raccomandata dal Garante per le PMI con la comunicazione del 27 aprile 2018
(doc. web n. 8581268), integrato con: il provvedimento del Garante n. 467 dell'11
ottobre 2018 (le 12 tipologie di trattamenti per cui la DPIA è obbligatoria in
Italia), le Linee guida WP 248 rev. 01 (i 9 criteri europei del "rischio elevato") e
il D.Lgs. 196/2003 (Codice privacy). Dalla versione 3.0 la skill è accompagnata da uno
strumento a riga di comando, `dpia_tool.py`, che controlla il documento prima della
consegna e produce i documenti accessori (capitolo VI).

## 3. I concetti del metodo che incontrerai

Durante l'intervista la skill usa il vocabolario del metodo CNIL. Sono sei concetti;
conviene leggerli ora, una volta sola.

**Evento temuto.** Ciò che non vorremmo accadesse ai dati. Il metodo ne considera
sempre e solo tre: **accesso illegittimo** (qualcuno che non deve, vede o usa i dati
— violazione di riservatezza); **modifica indesiderata** (i dati vengono alterati —
violazione di integrità); **scomparsa** (i dati non sono più disponibili —
violazione di disponibilità). Tutta l'analisi dei rischi è costruita su questi tre.

**Impatto potenziale.** La conseguenza concreta sulla vita delle persone se l'evento
temuto si verifica: dalla semplice seccatura (spam) fino a danni irreversibili
(perdita del lavoro, frode, pericolo per l'incolumità). Quando la skill chiede
"che cosa potrebbe accadere agli interessati?", cerca questo.

**Asset di supporto.** Tutto ciò su cui i dati "viaggiano o riposano": hardware,
software, reti, persone, documenti cartacei, canali di trasmissione cartacei. Le
minacce non colpiscono i dati direttamente: colpiscono gli asset.

**Fonte di rischio.** Chi o che cosa può causare l'evento temuto: persone interne
(dipendente distratto o infedele), esterne (hacker, concorrente, fornitore), fonti
non umane (incendio, allagamento, malware di massa).

**Gravità.** Quanto sarebbe serio l'impatto per le persone, su scala 1-4:
1 Trascurabile, 2 Limitata, 3 Significativa, 4 Massima. Si stima guardando gli
impatti potenziali, non la tecnologia. La scala completa con esempi è in
Appendice C.

**Probabilità.** Quanto è verosimile che accada, su scala 1-4 (stessi nomi dei
livelli). Si stima guardando le vulnerabilità degli asset e le capacità delle fonti
di rischio, tenuto conto delle misure già in atto.

Il prodotto visivo dell'analisi è la **mappa dei rischi**: un piano 4×4 con la
probabilità in ascissa e la gravità in ordinata, dove ciascuno dei tre rischi
compare due volte — posizione iniziale (cerchio vuoto) e posizione residua dopo le
misure aggiuntive (simbolo pieno), collegate da una freccia. Obiettivo: portare
tutti i rischi verso il quadrante in basso a sinistra. La funzione `rischi` dello
strumento traduce la stessa mappa in parole: zona (verde, giallo, arancio, rosso),
indice G×P e riduzione percentuale.

## 4. Architettura della skill

Il pacchetto contiene ventisei file. Non occorre conoscerli per usare la skill, ma
sapere che cosa c'è dentro aiuta a fidarsi del risultato:

| Componente | Contenuto |
|---|---|
| SKILL.md | Le istruzioni che guidano Claude: modalità A, B, C e D, profilo, fasi, regole di conduzione, quality gate di consegna (i dettagli delle funzioni sono in questo manuale, la procedura del profilo IT in references/07) |
| references/01-04 | Metodo CNIL integrale, quadro normativo verificato (artt. 35-36 GDPR, 12 tipologie, 9 criteri, Codice privacy), cataloghi di minacce e misure, glossario IT/EN/FR |
| references/05 | Il questionario puntuale della Modalità B |
| references/06 | I riferimenti verificati sulla conservazione dei log e sul controllo a distanza (profilo "Ufficio IT") e le regole della funzione `log-compliance` |
| references/07 | La procedura in cinque passi del profilo "Ufficio IT", caricata solo quando il profilo è attivo |
| references/08 | La matrice di copertura dei contenuti (C01-C45) con fonti, classi di obbligatorietà e formato della mappa di copertura (Modalità C) |
| references/09 | Le metriche del rischio ammesse: CNIL, ENISA (tab. 6 del manuale 2017), personalizzata; formato della dichiarazione e della tabella dei rischi |
| references/10 | I criteri dell'analisi di una DPIA esistente (Modalità D): tre livelli di rilievo, 24 verifiche normative, criteri dell'analisi del testo, struttura del rapporto |
| templates/indici/ | I quattro indici della Modalità C: relazione in quattro parti, CNIL in forma discorsiva, ISO/ENISA, indice libero o ereditato |
| templates/analisi-dpia.md | La struttura del rapporto di analisi della Modalità D |
| verifica/ | Due relazioni di esempio: una completa che supera il quality gate (geolocalizzazione della flotta, quattro parti, metrica ENISA) e una reale pseudonimizzata con contenuti parziali, per vedere i rilievi di `copertura` || templates/ | La struttura del documento DPIA, l'atto di valutazione della necessità, un esempio compilato, l'inventario dei log, il testo-base dell'accordo sindacale |
| scripts/dpia_tool.py | Lo strumento del compilatore: tredici funzioni e il quality gate `controlla` (sola libreria standard Python); dalla v.5.0 riconosce anche le relazioni a indice libero; dalla v.5.1 analizza una DPIA esistente (`analizza`); 5.2: solo numero di versione |
| scripts/genera_dpia.py | Il generatore DOCX/PDF/mappa dei rischi |
| MANUALE.md | Questo manuale |

Regola di fondo della skill: **nessuna citazione inventata**. I riferimenti
normativi sono pre-verificati alla data dell'11 giugno 2026 (references/02) e del
5 ottobre 2026 (references/06); per tutto ciò che non è in base dati la skill
consulta il web o marca il riferimento come fonte da verificare, e la funzione
`fonti` lo controlla prima della consegna.

# Parte II — Installazione

## 5. Requisiti

| Requisito | Dettaglio |
|---|---|
| Ambiente | Claude (desktop) con supporto skill, oppure Claude Code |
| Spazio | Circa 235 KB |
| Python (per lo strumento del compilatore) | Python 3.8 o superiore, nessuna libreria aggiuntiva |
| Python (solo per il generatore DOCX/PDF) | `python-docx`, `matplotlib`, `reportlab` |
| Alternativa al generatore | Nell'ambiente Claude la skill preferisce automaticamente le skill di piattaforma `docx`/`pdf` per la resa tipografica |

## 6. Installazione da pacchetto (consigliata)

1. Individuare il file `dpia-it.skill` (cartella `v.7.1/` del progetto, o card
presentata in chat).
2. Fare clic sulla card in chat, poi sul pulsante **"Salva skill"**.
3. Confermare. La skill compare nell'elenco delle skill disponibili (Impostazioni →
Capabilities, oppure chiedendo a Claude "che skill ho installato?").

## 7. Installazione manuale

1. Copiare l'intera cartella `dpia-it/` (con `SKILL.md` nella radice) nella
directory delle skill dell'ambiente; per Claude Code: `~/.claude/skills/`.
2. Riavviare la sessione perché la skill venga indicizzata.

## 8. Verifica, aggiornamento, disinstallazione

**Verifica della skill.** In una nuova conversazione scrivere: *"serve la DPIA per
una videosorveglianza comunale?"*. La skill deve attivarsi in Modalità B. Se non si
attiva, invocarla esplicitamente: *"usa la skill dpia-it"*.

**Verifica dello strumento.** Da un terminale, nella cartella della skill:
`python3 scripts/dpia_tool.py --version` deve stampare `dpia_tool 7.1`;
`python3 scripts/dpia_tool.py --help` elenca le tredici funzioni.

**Verifica della versione installata.** In una nuova conversazione chiedere *«che versione sei?»*: la skill apre `MANUALE.md` e riporta alla lettera la riga `IDENTITÀ: dpia-it v<numero> — codice <sei caratteri> — gate <data>`. Il codice è calcolato dal numero (`sha256("dpia-it|<numero>|DLG")`, primi sei caratteri) e non è deducibile senza aprire il file: una risposta con il numero ma senza codice indica una copia vecchia o un file non letto. Il numero coincide con quello mostrato dal wizard e con `dpia_tool.py --version`.

**Aggiornamento.** Installare il nuovo pacchetto: sostituisce la versione
precedente con lo stesso nome. Le DPIA già prodotte non sono toccate; una DPIA
prodotta con le versioni 2.0, 3.0 o 3.1 può essere sottoposta subito al quality gate
della 7.1 (`controlla`), che la legge senza modifiche e con lo stesso esito (verifica di
non regressione su 26 documenti: nessuna differenza).

**Allineamento con il wizard (dalla v.7.0).** La skill e il wizard escono insieme, nella stessa cartella di release e con lo stesso numero: `dpia_tool.py --version` e il numero mostrato nella pagina del wizard coincidono sempre. La fonte unica del numero è il file `VERSIONE` nella radice della release; `python3 strumenti/allinea_versioni.py verifica` controlla tutti i punti in cui il numero compare (strumento, manuali, sorgenti e pagina costruita del wizard, pacchetto `.skill`) ed esce con errore alla prima divergenza. Le release fino alla v.6.2 seguivano due linee separate (skill v.5.x, wizard v.6.x): la v.7.0 è la prima release comune.

**Disinstallazione.** Rimuovere la skill dall'elenco in Impostazioni → Capabilities
(o eliminare la cartella nel caso di installazione manuale).

## 9. Risoluzione dei problemi

| Sintomo | Causa probabile | Rimedio |
|---|---|---|
| Installazione rifiutata per lunghezza | Pacchetto v.1.0 (description oltre il limite del formato) | Usare il pacchetto v.1.1 o successivo |
| La skill non si attiva | Frase di invocazione non riconosciuta | Dire esplicitamente "usa dpia-it" |
| Il generatore fallisce su DOCX/PDF | Librerie Python mancanti | `pip install python-docx matplotlib reportlab` (in sandbox aggiungere `--break-system-packages`) |
| Mappa dei rischi assente | Tabelle 5.1/5.2 della DPIA senza valori 1-4 in prima posizione nella cella | Scrivere il valore come prima cifra della cella ("3 — Significativa: ..."); verificare con `rischi` |
| `controlla` segnala «Esito del triage non riconoscibile» | La riga della sezione 1 non comincia con «**Esito del triage:**» | Usare la formula del template: `**Esito del triage:** DPIA obbligatoria/raccomandata/non richiesta, perché ...` |
| `coerenza` segnala misure orfane | Una misura scritta in 5.2 non ha una riga nel piano 6.1 | Aggiungere la riga al piano (responsabile, termine, difficoltà, costo, avanzamento) oppure togliere la misura da 5.2 |
| `fonti` segnala «non presente nella base pre-verificata» | Citazione di una norma non compresa in references/02 o 06 | Verificare la fonte sul web e tenerla, oppure marcare con `fonti --marca`; non è necessariamente un errore |
| `log-compliance` risponde «Categoria non ammessa» | Valore della colonna Categoria fuori elenco | Usare uno dei dodici valori dell'Appendice G |
| `valida` segnala V-INTERNO | Nel documento è rimasto un riferimento a script, file di lavoro, fasi o alla skill | Riscrivere la frase come atto del titolare (es. «la verifica di conformità dei log» invece del nome della funzione); i controlli stanno nel rapporto separato |
| La sessione si è interrotta a metà DPIA | Interruzione della conversazione | Riaprire e dire "riprendi la DPIA": la skill esegue `avanzamento`, rilegge `dpia-stato.md` e riparte dal punto di ripresa |

# Parte III — Modalità B: serve la DPIA?

## 10. Quando usarla e che cosa preparare

Usa la Modalità B ogni volta che un nuovo trattamento è in discussione e qualcuno
chiede "ma serve la DPIA?": prima di un acquisto software, all'avvio di un progetto,
davanti a una richiesta del commerciale o di un fornitore. Bastano 10-15 minuti.

Preparazione minima: avere chiaro (anche solo a voce) **che cosa** si vuole fare,
**su chi** (dipendenti, clienti, minori, pazienti…), **con quali dati** e **con
quale tecnologia**. Non servono documenti; se esistono (offerta del fornitore,
capitolato), tenerli a portata migliora le risposte.

## 11. Come si avvia

Descrivere il caso con parole proprie, anche in modo sommario. Esempi reali di
frasi che attivano la Modalità B:

- "Vogliamo installare telecamere con riconoscimento targhe nel parcheggio
  aziendale: serve la DPIA?"
- "Il marketing vuole profilare i clienti della carta fedeltà per fare offerte
  personalizzate. Dobbiamo fare la valutazione d'impatto?"
- "Comune, app di segnalazione guasti con foto e posizione GPS: è soggetta a DPIA?"

## 12. Come rispondere alle domande

La skill prima analizza la descrizione e dà per acquisito ciò che è già chiaro; poi
pone **solo le domande mancanti**, a blocchi di massimo quattro, nell'ordine:
casi espliciti dell'art. 35, par. 3 GDPR → le 12 tipologie dell'elenco Garante →
i 9 criteri WP 248 → l'approfondimento "larga scala" → le esenzioni.

Tre regole pratiche:

1. Le risposte ammesse sono **Sì / No / Non so**. "Non so" è una risposta legittima:
la skill la tratta prudenzialmente come un Sì (nel dubbio, verso la DPIA) e la
registra come lacuna nel verdetto, così sai che cosa verificare.
2. Se la skill ha dedotto qualcosa dal tuo testo, te lo presenta come inferenza da
confermare: correggila se è sbagliata, è il momento giusto.
3. Non serve conoscere gli articoli: ogni domanda è formulata in linguaggio
operativo, il riferimento normativo lo aggiunge la skill nel verdetto.

**Esempio di scambio (caso: geolocalizzazione dei furgoni aziendali).**

> **Skill:** Dal tuo testo deduco: interessati = autisti dipendenti; dati =
> posizione GPS dei veicoli in orario di lavoro; finalità = ottimizzazione percorsi
> e prova delle consegne. Confermi? Inoltre: (1) il sistema consente di vedere la
> posizione in tempo reale, persona per persona? (2) la localizzazione resta attiva
> fuori dall'orario di servizio? (3) i dati saranno usati anche per valutazioni
> disciplinari? (4) quanti autisti sono coinvolti?
>
> **Utente:** Confermo. 1: sì. 2: no, si spegne fuori turno. 3: non so. 4: 25.
>
> **Skill:** Registrato. Il punto 3 ("non so") viene trattato prudenzialmente e
> finirà tra le lacune da chiarire con la direzione HR…

## 13. Come leggere il verdetto

Il verdetto arriva sempre nello stesso formato: una **tabella di triage** (ogni
domanda, la risposta, la fonte normativa, il peso sull'esito), l'**esito** in una
delle tre classi, le **lacune** e i **prossimi passi**. Esempio abbreviato:

| Verifica | Esito | Fonte |
|---|---|---|
| Controllo a distanza di dipendenti con sistemi tecnologici | SÌ | Elenco Garante, all. 1, tipologia 5 |
| Monitoraggio sistematico | SÌ | WP 248, criterio 3 |
| Interessati vulnerabili (squilibrio datore/dipendente) | SÌ | WP 248, criterio 7 |
| **ESITO: DPIA OBBLIGATORIA** | | provv. 467/2018 + ≥2 criteri WP 248 |

Le tre classi possibili:

- **OBBLIGATORIA** — ricorre un caso dell'art. 35, par. 3, una tipologia
  dell'elenco Garante o almeno due criteri WP 248. La skill propone di proseguire
  subito con la Modalità A riusando le risposte già date.
- **RACCOMANDATA** — ricorre un solo criterio WP 248: l'obbligo non è automatico, ma
  il WP 248 (pag. 11) ricorda che il titolare può ritenerla necessaria. Se decidi di
  non farla, la skill ti chiede una motivazione rafforzata da mettere agli atti.
- **NON RICHIESTA** — nessun criterio ricorre. La skill produce comunque l'**atto di
  valutazione di non necessità**: una pagina firmabile che documenta il triage, da
  conservare nel fascicolo privacy (accountability, artt. 5, par. 2 e 24 GDPR), con
  l'impegno a ripetere la valutazione se il trattamento cambia.

Attenzione alla **tipologia 7** (tecnologie innovative: AI, IoT, wearable,
assistenti vocali, wi-fi tracking): da sola non basta, scatta solo se ricorre anche
almeno un altro criterio WP 248. La skill gestisce da sola questa condizione e la
funzione `coerenza` la verifica nel documento finale (rilievo C-TIP7).

## 14. Adempimenti paralleli segnalati

Il verdetto segnala anche ciò che la DPIA **non** copre ma che il caso richiede:
l'accordo sindacale o l'autorizzazione dell'Ispettorato per i controlli a distanza
(art. 4 l. 300/1970, richiamato dall'art. 114 del Codice), le misure di garanzia per
i dati sanitari (art. 2-septies), la consultazione preventiva del Garante se a valle
i rischi residui restassero elevati (art. 36). Sono elencati nei "prossimi passi":
non ignorarli, sono spesso il vero collo di bottiglia dei progetti.

# Parte IV — Modalità A: la DPIA completa

## 15. Prima di iniziare: che cosa tenere a portata

L'intervista completa dura indicativamente 1,5-2 ore (anche in più sessioni: il
lavoro si salva fase per fase). Rende il doppio se prepari:

- il **registro dei trattamenti** (art. 30), se esiste, alla voce pertinente;
- i **contratti con i fornitori** che toccano i dati (art. 28), inclusi cloud;
- l'**informativa** esistente o in bozza;
- una descrizione anche informale dell'**architettura tecnica** (dove stanno i
  dati, chi vi accede, come circolano);
- l'elenco delle **misure di sicurezza** già in atto (chiedi all'IT: autenticazione,
  cifratura, backup, log);
- i contatti del **DPO**, se designato: il suo parere andrà raccolto in Fase 6.

All'avvio la skill chiede chi sei (titolare, delegato, consulente, DPO, ufficio IT).
Nota di ruolo: se sei il DPO, la skill ti avvisa che la DPIA resta del titolare — tu
la sorvegli e rendi il parere (artt. 35, par. 2 e 39 GDPR) — e imposta il documento
di conseguenza.

## 16. Le fasi, una per una

**F0 — Inquadramento (2 min).** Chi sei, quale trattamento, in che stato
(progettato o già attivo), se esistono registro, DPO, DPIA precedenti. Se il
trattamento è già attivo la skill lo annota: l'obbligo era preventivo e la
valutazione "di sanatoria" deve dirlo, non nasconderlo. Alla fine della fase la skill
crea il fascicolo con la funzione `init`: il file `DPIA_<nome>.md` con l'intestazione
già compilata (trattamento, titolare, data, ruolo del compilatore, DPO) e il file di
stato `dpia-stato.md`.

**F1 — Triage (5-10 min).** È la Modalità B integrata: stesso questionario, stesso
verdetto. Se arrivi dalla Modalità B, le risposte sono già precompilate. Al termine
scegli il taglio: **essenziale** (campi minimi dell'art. 35, par. 7, adatto a
trattamenti semplici) o **completo** (tutti i cataloghi CNIL).

**F2 — Contesto (15 min).** Qui si descrive il trattamento: finalità e benefici
attesi ("poste in gioco"), titolare e responsabili, norme di settore e codici di
condotta, la **tabella dei dati** (per ogni categoria: interessati, destinatari,
durata di conservazione con giustificazione) e il **ciclo di vita** del dato dalla
raccolta alla cancellazione, con gli asset di supporto. Errore comune da evitare:
durate di conservazione "per sempre" o "non definite" — la skill chiederà sempre la
giustificazione di ogni durata, e la funzione `coerenza` segnala le durate assenti,
illimitate o senza giustificazione (rilievi C-DURATA, C-GIUST). Nel profilo "Ufficio
IT" la fase comprende l'inventario dei log (Parte VII).

> **Esempio di domanda della skill:** "Per la categoria 'posizioni GPS puntuali':
> chi le vede (destinatari), per quanto tempo le conservate e perché proprio quel
> tempo? Se non c'è ancora una scelta, proponi tu una durata e la motiviamo
> insieme."

**F3 — Principi fondamentali (15-20 min).** Dodici controlli "non negoziabili", in
due blocchi. Proporzionalità e necessità: finalità determinate; base giuridica per
ciascuna finalità (attenzione: per le PA tipicamente art. 6, par. 1, lett. c/e con
l'art. 2-ter del Codice; per i dipendenti il consenso di regola **non** è una base
valida per lo squilibrio di potere); minimizzazione; esattezza; durate. Diritti:
informativa, consenso ove serve (minori: 14 anni in Italia), accesso e portabilità,
rettifica e cancellazione, limitazione e opposizione, contratti ex art. 28,
trasferimenti extra-UE. Per ogni controllo la skill chiede come è attuato e dà un
giudizio: accettabile o da migliorare, con la misura correttiva.

**F4 — Misure esistenti (15 min).** Rassegna delle misure già in atto, nelle tre
famiglie del catalogo CNIL: specifiche sui dati (cifratura, pseudonimizzazione,
controllo accessi, log, partizionamento…), generali di sistema (backup, anti-malware,
sicurezza di rete, accessi fisici…), organizzative (policy, formazione, gestione
violazioni ex artt. 33-34, contratti con terzi…). Rispondi con quello che c'è
davvero: l'analisi dei rischi della fase successiva si regge su questa fotografia, e
una fotografia abbellita produce una DPIA indifendibile.

**F5 — Rischi (20 min).** Il cuore. Per ciascuno dei tre eventi temuti la skill ti
guida a: identificare gli impatti sulle persone, le fonti di rischio e le minacce
plausibili; stimare gravità e probabilità (1-4) **motivandole**; giudicare se il
rischio è accettabile; se no, scegliere misure aggiuntive dal catalogo e ristimare i
valori residui. Due regole d'oro: la gravità si giudica dal punto di vista
dell'interessato, non dell'azienda; ogni punteggio senza motivazione viene rifiutato
dalla skill. Alla chiusura delle tabelle la skill esegue la funzione `rischi` e ti
legge zona, indice e riduzione di ciascun rischio (capitolo 22).

> **Esempio di scambio.** *Skill:* "Accesso illegittimo: se i tracciati GPS
> finissero a un collega malintenzionato, che cosa potrebbe accadere agli autisti?"
> *Utente:* "Potrebbe ricostruire abitudini e soste, usarle per pettegolezzi o
> pressioni." *Skill:* "Impatti morali e professionali concreti, su lavoratori
> (soggetti in squilibrio di potere): propongo gravità 3 — Significativa. La scala
> dice 'conseguenze rilevanti, superabili con serie difficoltà'. Concordi o vedi
> elementi per alzare/abbassare?"

Al termine la skill verifica la **soglia dell'art. 36**: se un rischio residuo
resta alto (gravità e probabilità ≥ 3) senza misure ragionevoli per attenuarlo, va
attivata la consultazione preventiva del Garante prima di iniziare il trattamento
(risposta entro 8 settimane, prorogabili di 6); la skill predispone la bozza
dell'istanza con i contenuti dell'art. 36, par. 3. La funzione `coerenza` controlla
che la dichiarazione della sezione 5.4 corrisponda ai valori residui (rilievo
C-ART36).

**F6 — Validazione (10 min).** Quattro atti: il **piano d'azione** (per ogni misura
aggiuntiva: responsabile, termine, costo e difficoltà su scala a 3 livelli,
avanzamento); il **parere del DPO** (art. 35, par. 2) — la skill predispone la
sezione, il parere è suo; l'**opinione degli interessati** (art. 35, par. 9):
raccolta, oppure motivazione documentata della mancata raccolta (sproporzione,
riservatezza commerciale, sicurezza); la **decisione del titolare**: validata /
validata con condizioni / respinta, con motivazione e data del riesame. Regola
pratica: ogni misura aggiuntiva scritta nella tabella dei rischi residui deve avere
la sua riga nel piano d'azione; `coerenza` segnala le misure "orfane" (C-ORFANA).

**F7 — Quality gate e generazione (5-10 min).** La skill compila il template e
produce il documento in Markdown (fonte di verità); poi esegue `controlla`, il
quality gate di consegna (capitolo 21): finché ci sono difetti il documento non viene
consegnato; gli avvisi vengono discussi con te; le lacune dichiarate ("da
verificare") restano elencate. Superato il gate, la skill genera DOCX, PDF e mappa
dei rischi e ti propone gli accessori: estratto per il registro (`registro`),
scadenzario del piano d'azione in CSV e calendario (`scadenzario`), bozza art. 36 se
necessaria, e nel profilo "Ufficio IT" l'esito della conformità dei log con la bozza
di accordo sindacale.

## 17. Come leggere la mappa dei rischi

[IMMAGINE: mappa dei rischi di esempio]

La mappa sopra è prodotta dal generatore reale della skill sul caso d'esempio
(geolocalizzazione flotta). Si legge così: l'asse orizzontale è la probabilità,
quello verticale la gravità; i simboli vuoti sono la posizione **iniziale** dei tre
rischi, i simboli pieni la posizione **residua** dopo le misure aggiuntive; la
freccia mostra lo spostamento. Lo sfondo a colori dà la lettura immediata: verde =
zona accettabile, giallo/arancio = da tenere sotto controllo con misure pianificate,
rosso = inaccettabile, intervenire o non procedere. Una DPIA sana mostra tutte le
frecce che puntano in basso a sinistra; un rischio residuo che resta in zona rossa
è il segnale che attiva l'art. 36. La funzione `rischi` riporta le stesse zone in
forma di tabella, con l'indice G×P e la riduzione percentuale ottenuta dalle misure.

# Parte V — Gli output e il dopo

## 18. I deliverable e come custodirli

| Output | Che cosa è | Dove va |
|---|---|---|
| `DPIA_<nome>.md` | La fonte di verità, auditabile e confrontabile tra versioni | Fascicolo privacy (con il DOCX/PDF) |
| `DPIA_<nome>.docx` / `.pdf` | I rendering da firmare e distribuire | Fascicolo privacy; al DPO; alla direzione |
| Mappa dei rischi `.png` | La sintesi visiva | Inclusa nel documento; utile nei riesami |
| `controllo.md` / `controllo.json` | Il rapporto del quality gate di consegna (difetti, avvisi, lacune) | Fascicolo privacy, come prova del controllo svolto |
| Atto di valutazione della necessità | Il verdetto del triage firmabile | Fascicolo privacy, anche se l'esito è "non richiesta" |
| `REGISTRO_<nome>.md` | L'estratto per il registro dei trattamenti (art. 30) | Da riportare nel registro del titolare |
| `SCADENZARIO_<nome>.csv` / `.ics` | Il piano d'azione in tabella e in calendario | Al management; importato nel calendario dei responsabili |
| `dpia-stato.md` | Lo stato di lavorazione fase per fase | Cartella di lavoro; si può eliminare dopo la firma |
| Bozza istanza art. 36 | Solo se il rischio residuo resta elevato | Da inviare al Garante prima di iniziare il trattamento |
| `ESITO_log-compliance.md`, `BOZZA_accordo-sindacale-art4.md` | Profilo "Ufficio IT": esito della conformità dei log e testo-base dell'accordo | Allegato D della DPIA; alla direzione HR e alle rappresentanze |

## 19. Il riesame

La DPIA non si archivia: si mantiene. Va aggiornata quando cambia il rischio
(art. 35, par. 11) — nuove finalità, nuovi dati, nuovo fornitore, nuovi volumi — e
per buona prassi a cadenza periodica (la data è fissata in F6). Per il riesame,
riapri la skill e di': *"riesame della DPIA <nome>"*: la skill copia il documento in
una nuova versione, chiede solo che cosa è cambiato, aggiorna le sezioni toccate ed
esegue la funzione `confronta` fra le due versioni. Il rapporto distingue il riesame
**sostanziale** (sono cambiati rischi, triage o piano d'azione: servono un nuovo
parere del DPO e una nuova decisione del titolare) dal riesame **formale**
(variazioni solo testuali). Anche la nuova versione passa per `controlla`.

# Parte VI — Lo strumento del compilatore

## 20. Che cosa è e come si invoca

`scripts/dpia_tool.py` è un programma a riga di comando che legge la DPIA in Markdown
e la controlla, la misura o ne deriva documenti accessori. Non modifica mai il
documento di partenza (le funzioni che producono file scrivono file nuovi). Richiede
solo Python 3.8 o superiore, senza librerie aggiuntive. La skill lo esegue da sola
nelle fasi previste; il compilatore può eseguirlo anche a mano, in ogni momento.

Sintassi generale:

```
python3 scripts/dpia_tool.py <funzione> <argomenti> [--json esito.json] [--oggi AAAA-MM-GG] [--crlf]
python3 scripts/dpia_tool.py --help
python3 scripts/dpia_tool.py <funzione> --help
```

Opzioni comuni: `--json` salva l'esito in formato strutturato; `--oggi` fissa la data
di riferimento (utile per riprodurre un controllo in un altro giorno); `--crlf`
scrive i file prodotti con terminatori di riga Windows. Codici di uscita: 0 nessun
difetto; 1 almeno un difetto (o una scadenza superata, per `scadenzario`); 2 errore
d'uso.

Tre livelli di rilievo compaiono in tutti gli esiti:

| Livello | Significato | Che cosa fare |
|---|---|---|
| **DIFETTO** | Il documento non è consegnabile così | Correggere e rieseguire |
| **AVVISO** | Possibile problema che richiede una decisione | Leggere, decidere, motivare nel documento se si mantiene |
| **LACUNA** | Informazione mancante dichiarata ("da verificare", [FONTE DA VERIFICARE]) | Chiudere prima della firma; la skill le elenca |

## 21. Il quality gate: `controlla`

```
python3 scripts/dpia_tool.py controlla DPIA_nome.md --json controllo.json --md-out controllo.md
```

Se il documento è una relazione della Modalità C (allegato «Mappa di copertura» o
campo «Metrica del rischio»), lo riconosce da solo, applica le versioni dei controlli
per capitoli liberi e aggiunge `copertura` in coda; l'intestazione del rapporto
indica la modalità riconosciuta. Esegue in sequenza `valida`, `coerenza`, `rischi` (sintesi), `fonti` e
`riservatezza`, stampa tutti i rilievi raggruppati per funzione e chiude con il
verdetto: **PRONTA PER LA FIRMA (salvo lacune dichiarate)** se non ci sono difetti,
**NON CONSEGNABILE: correggere i difetti** altrimenti. Il rapporto in Markdown
(`--md-out`) va allegato al fascicolo come prova del controllo. Esempio di esito
reale su una DPIA completa:

```
#### QUALITY GATE DI CONSEGNA — DPIA_S1.md: 2 difetti, 2 avvisi, 1 lacune
== valida: 0 difetti, 0 avvisi, 1 lacune
  LACUNA  V-LACUNE    : 24 occorrenze di «da verificare»: lacune dichiarate da chiudere prima della firma
== coerenza: 2 difetti, 0 avvisi, 0 lacune
  DIFETTO C-ORFANA  [6.1]: Accesso illegittimo: misura aggiuntiva «profili differenziati» non ritrovata nel piano d'azione 6.1
  DIFETTO C-ORFANA  [6.1]: Modifica indesiderata: misura aggiuntiva «verifica umana degli allarmi» non ritrovata nel piano d'azione 6.1
== fonti: 0 difetti, 2 avvisi, 0 lacune
  AVVISO  F-NONBASE [2.1] (riga 83): articolo 2087 (c.c.) non presente nella base pre-verificata — da marcare o verificare
#### Verdetto: NON CONSEGNABILE: correggere i difetti
```

Lettura: due misure promesse nella tabella dei rischi residui non hanno una riga nel
piano d'azione (vanno aggiunte); una citazione del codice civile non è nella base
della skill (va verificata o marcata); ventiquattro punti sono dichiarati "da
verificare" (vanno chiusi prima della firma).

## 22. Le tredici funzioni

**`init`** — crea il fascicolo.

```
python3 scripts/dpia_tool.py init "Geolocalizzazione flotta" --titolare "Società Alfa S.r.l." \
  --redatto-da "Responsabile sistemi informativi" --dpo dpo@alfa.example [--taglio essenziale] [--profilo it] [--out cartella]
```

Produce `DPIA_<nome>.md` dal template con l'intestazione compilata (nome, titolare,
versione 0.1, data odierna, ruolo del compilatore, DPO, classificazione) e
`dpia-stato.md` con la tabella delle fasi. Con `--taglio essenziale` le sezioni 4.2 e
4.3 sono sostituite da un'unica tabella delle misure rilevanti; con `--profilo it` il
documento include l'Allegato D (inventario dei log). Rifiuta di sovrascrivere un
fascicolo esistente salvo `--forza`.

**`avanzamento`** — dove sono arrivato.

```
python3 scripts/dpia_tool.py avanzamento DPIA_nome.md
```

Per ogni sezione: percentuale di completamento (celle di tabella compilate sul
totale, oppure presenza di testo), segnaposto del template residui, lacune
dichiarate; in chiusura il completamento complessivo, il **punto di ripresa** (prima
sezione incompleta, con la fase corrispondente) e la fase in corso secondo
`dpia-stato.md`. Un fascicolo appena creato segna circa il 27%: è l'intestazione
compilata da `init` e la struttura delle tabelle.

**`valida`** — completezza.

```
python3 scripts/dpia_tool.py valida DPIA_nome.md
```

Controlla: la tabella di intestazione e i suoi sette campi obbligatori (V-CAMPO,
V-VUOTO); la presenza e la non vacuità delle sedici sezioni che coprono l'art. 35,
par. 7 e il parere del DPO, l'opinione degli interessati, la decisione e il riesame
(V-SEZIONE, V-VUOTA); i segnaposto dei template non compilati, anche quando si
estendono su due righe (V-SEGNAP); i valori di gravità e probabilità assenti o fuori
dalla scala 1-4 (V-GP, V-GPRES, V-SCALA); la riga dell'esito del triage (V-ESITO);
i riferimenti a script, funzioni, file di lavoro, fasi o alla skill nel testo, che
non appartengono a un atto del titolare (V-INTERNO); l'Allegato A non compilato
(V-ALLA); l'avvertenza finale (V-AVVERT). Le occorrenze di "da verificare" sono
conteggiate come lacuna (V-LACUNE), non come difetto.

**`coerenza`** — il documento è d'accordo con sé stesso?

```
python3 scripts/dpia_tool.py coerenza DPIA_nome.md
```

Dieci regole: (C-TRIAGE) l'esito dichiarato corrisponde alle tabelle 1.1-1.3 con la
regola "un caso dell'art. 35.3 o una tipologia o due criteri → obbligatoria; un
criterio → raccomandata; nessuno → non richiesta"; (C-TIP7) la tipologia 7 non può
reggere da sola; (C-GRES, C-PRES) gravità e probabilità residue non superano le
iniziali; (C-ART36) la dichiarazione della sezione 5.4 corrisponde alla soglia G≥3 e
P≥3 dei residui; (C-ORFANA) ogni misura aggiuntiva della tabella 5.2 ha una riga nel
piano 6.1 (confronto riga per riga sulle parole chiave); (C-RESP, C-TERMINE,
C-AVANZ) ogni misura del piano ha responsabile, termine e avanzamento standard;
(C-DURATA, C-GIUST) ogni categoria di dati ha durata e giustificazione, e le durate
"illimitate" senza giustificazione sono difetti; (C-ART35-9) la sezione 6.3 contiene
la raccolta dell'opinione o la motivazione della mancata consultazione; (C-DECIS) la
decisione del titolare è riconoscibile; (C-SINTESI) la sintesi direzionale non
contraddice l'esito del triage; (C-RIESAME) la data o l'evento del riesame è
indicato. Gli esiti "non so" nelle tabelle di triage sono conteggiati come lacune e
trattati prudenzialmente come ricorrenti (C-INCERTI).

**`rischi`** — livelli, zone, soglia.

```
python3 scripts/dpia_tool.py rischi DPIA_nome.md --json-mappa rischi.json
```

Per ciascuno dei tre rischi: valori iniziali e residui, zona della griglia CNIL
(verde, giallo, arancio, rosso: la stessa griglia colorata della mappa), indice G×P,
riduzione percentuale, giudizio suggerito (accettabile / accettabile con
monitoraggio / da ridurre con misure pianificate / non accettabile). Segnala la
soglia dell'art. 36 e salva il JSON che il generatore usa per disegnare la mappa.

**`fonti`** — le citazioni.

```
python3 scripts/dpia_tool.py fonti DPIA_nome.md [--marca DPIA_nome_marcata.md]
```

Estrae articoli (GDPR, Codice, Statuto dei lavoratori, AI Act), provvedimenti,
numeri di documento web e leggi citati nel documento e li classifica: VERIFICATA
(presente nella base pre-verificata della skill: references/02 e 06), ESISTENTE ma
con contenuto da verificare (articolo del GDPR nell'intervallo 1-99 non citato nella
base), DA VERIFICARE (non in base), INESISTENTE (articolo del GDPR oltre il 99:
difetto F-GDPR). Le citazioni non in base producono un avviso (F-NONBASE) o una
lacuna se già marcate; con `--marca` salva una copia del documento con il marcatore
[FONTE DA VERIFICARE] accanto a ciascuna. Un avviso non è un errore: molte DPIA
citano legittimamente norme di settore non comprese nella base; l'avviso chiede di
verificarle.

**`riservatezza`** — niente persone nel documento.

```
python3 scripts/dpia_tool.py riservatezza DPIA_nome.md [--nomi elenco_nomi.txt]
```

Scansione euristica di codici fiscali (P-CF), IBAN (P-IBAN), indirizzi e-mail
(P-EMAIL: difetto se riferibili a persona fisica, avviso se istituzionali come
dpo@, privacy@, segreteria@; i domini di esempio sono ignorati), numeri di telefono
(P-TEL), titolo seguito da nome e cognome (P-NOME: "Dott. Mario Rossi"), dati di
nascita (P-NASCITA), targhe (P-TARGA, avviso) e, se fornito, un elenco di nomi da
cercare (P-NOMENOTO). Non sostituisce la rilettura umana: i ruoli sono ammessi, i
nominativi no.

**`registro`** — l'estratto per il registro dei trattamenti.

```
python3 scripts/dpia_tool.py registro DPIA_nome.md [--out REGISTRO_nome.md]
```

Compone, dalle sezioni 2, 3.2 e 4, la scheda con le sette voci dell'art. 30, par. 1
(titolare e DPO; finalità; categorie di interessati e di dati; destinatari;
trasferimenti extra-UE; termini di cancellazione; misure di sicurezza) più i
responsabili ex art. 28 e il riferimento alla DPIA, e il dettaglio delle categorie di
dati. Le voci non ricavabili sono marcate "[da compilare]".

**`scadenzario`** — il piano d'azione nel calendario.

```
python3 scripts/dpia_tool.py scadenzario DPIA_nome.md [--out cartella] [--oggi AAAA-MM-GG]
```

Legge il piano 6.1, interpreta i termini (date esplicite gg/mm/aaaa; "N mesi" o "N
giorni" dalla data del documento; "gennaio 2027" come fine mese; "trimestre" come 90
giorni; "prima dell'avvio" resta senza data) e produce `SCADENZARIO_<nome>.csv`
(separatore ";") e `SCADENZARIO_<nome>.ics` (un evento per misura con promemoria a
7 giorni), evidenziando le misure **SCADUTE** rispetto alla data di riferimento e
quelle senza data determinabile. Codice di uscita 1 se ci sono scadenze superate.

**`confronta`** — due versioni a confronto.

```
python3 scripts/dpia_tool.py confronta DPIA_v1.md DPIA_v2.md [--out CONFRONTO.md]
```

Rapporto tematico (non un diff riga per riga): variazioni dell'intestazione; sezioni
invariate, modificate (con variazione di parole e somiglianza percentuale),
aggiunte, rimosse; rischi iniziali e residui prima e dopo; misure del piano nuove,
rimosse, modificate; esito del triage, decisione e verifica art. 36; giudizio finale
di riesame sostanziale o formale.

**`log-compliance`** — profilo "Ufficio IT" (Parte VII).

```
python3 scripts/dpia_tool.py log-compliance inventario.md [--datore "Denominazione"] [--out cartella]
```

Legge l'inventario dei log (la tabella con prima colonna "Servizio" dentro la DPIA o
in un file separato, oppure un CSV con ";"), applica le regole di
references/06, sezione D, e produce `ESITO_log-compliance.md` con l'esito per
servizio (CONFORME, CONFORME CON CONDIZIONI, DIFFORME, NON VALUTABILE), il
riferimento verificato e l'azione richiesta; se qualche servizio richiede le
garanzie dell'art. 4, comma 1, della l. 300/1970, genera
`BOZZA_accordo-sindacale-art4.md` con la tabella dei servizi già inserita.

**`copertura`** — Modalità C (Parte IX).

```
python3 scripts/dpia_tool.py copertura DPIA.md                       # verifica della mappa di copertura
python3 scripts/dpia_tool.py copertura DPIA.md --proponi --out mappa.md   # proposta per un indice ereditato
python3 scripts/dpia_tool.py copertura DPIA.md --da-template --out mappa.md  # mappa per una DPIA sul template CNIL
```

Senza opzioni legge l'allegato «Mappa di copertura» e lo confronta con la matrice di
references/08 (45 contenuti, classi M/C/R): verifica che ogni riga esista, che gli
stati siano ammessi, che i capitoli citati esistano e non siano vuoti, che i contenuti
obbligatori risultino coperti e quelli condizionati coperti o non applicabili con
motivo; segnala con avviso i contenuti raccomandati assenti e i capitoli in cui non
compare alcun indicatore lessicale del contenuto. Con `--proponi` genera la mappa a
partire dai titoli e dal testo dei capitoli, con stato «da confermare»; con
`--da-template` la genera per una DPIA della Modalità A dalle sezioni del template.

**`analizza`** — Modalità D (Parte X).

```
python3 scripts/dpia_tool.py analizza DPIA_esistente.md --out analisi/
```

Riconosce il formato del documento (template CNIL o relazione a indice libero), usa la
mappa di copertura dichiarata o ne propone una (con stati «presunti»), esegue il quality
gate e produce `ANALISI_<nome>.md` e `.json`: lista di controllo dei 45 contenuti con
stato ed evidenza (riga e citazione), 24 verifiche normative con esito e motivazione,
elenco di ciò che è in ordine e di ciò che non lo è, suggerimenti e prescrizioni
automatici, rapporto del quality gate in allegato. Le parti di giudizio (brief, analisi
del testo) sono segnate `[ANALISI: …]` e vanno completate dalla skill o dal consulente.
Codice di uscita 0: l'analisi non è un blocco, è un rapporto.

**`controlla`** — il quality gate (capitolo 21); in Modalità C include `copertura`.

# Parte VII — Il profilo "Ufficio IT": log e accordo sindacale

## 23. Perché un profilo dedicato

I log dei servizi informatici (accessi amministrativi, posta elettronica,
navigazione, rete, applicativi, videosorveglianza) contengono dati personali e sono
soggetti a tre ordini di regole che l'ufficio IT deve tenere insieme: minimi di
conservazione imposti da provvedimenti di settore (amministratori di sistema: almeno
sei mesi; dossier sanitario e perimetro cibernetico: almeno 24 mesi), massimi
derivanti dal principio di limitazione e dai provvedimenti del Garante in materia di
lavoro (metadati di posta: di norma non oltre 21 giorni), e la disciplina del
controllo a distanza dei lavoratori (art. 4 l. 300/1970), che richiede l'accordo
sindacale o l'autorizzazione dell'Ispettorato quando dal log "derivi anche la
possibilità di controllo a distanza" e lo strumento non sia di lavoro. Il Garante ha
sanzionato nel 2022-2025 enti pubblici e imprese proprio per log di posta e
navigazione conservati 90-180 giorni o un anno senza accordo (riferimenti B10 di
references/06).

## 24. Come si usa

1. All'avvio dire alla skill che si compila per l'ufficio IT, o che il trattamento
riguarda infrastrutture: la skill crea il fascicolo con `init --profilo it` e il
documento contiene l'Allegato D.
2. In Fase 2, oltre alla tabella dei dati, la skill chiede l'inventario dei log a
blocchi (sistemi e accessi amministrativi; rete e sicurezza; posta e
collaborazione; applicativi; sicurezza fisica e telefonia). Per ogni servizio:
categoria (Appendice G), contenuto del log, finalità, durata in giorni,
possibilità di controllo a distanza, natura di strumento di lavoro, garanzie
dell'art. 4 esistenti, norma di settore, ruoli che accedono.
3. La skill esegue `log-compliance` e riporta la tabella degli esiti nell'Allegato D.
Ogni esito DIFFORME diventa una misura del piano d'azione; se tocca la sicurezza
dei dati entra anche nella valutazione dei rischi.
4. Se lo strumento indica servizi che richiedono le garanzie dell'art. 4, comma 1,
la skill presenta la bozza di accordo sindacale: finalità ammesse, tabella dei
servizi e delle durate, accesso ai log, graduazione dei controlli, informativa,
misure di sicurezza, utilizzabilità delle informazioni, durata e riesame,
riferimenti. Il testo va negoziato con le rappresentanze e rivisto dal consulente
del lavoro o dal legale; l'alternativa è l'istanza alla sede territoriale
dell'Ispettorato nazionale del lavoro. Nel piano d'azione l'adempimento compare
come condizione per l'avvio.

## 25. Come leggere l'esito

| Esito | Significato | Esempio |
|---|---|---|
| CONFORME | La durata rispetta il riferimento | Metadati di posta a 15 giorni, strumento di lavoro, con informativa |
| CONFORME CON CONDIZIONI | Lecito, ma con un adempimento da documentare | Videosorveglianza a 7 giorni per sicurezza urbana comunale (norma da richiamare); log di navigazione a 20 giorni (graduazione dei controlli) |
| DIFFORME | Sotto un minimo, oltre un massimo senza garanzie, durata indefinita, o controllo a distanza senza accordo | Access log degli amministratori a 90 giorni (minimo 180); metadati di posta a 180 giorni senza accordo; audit trail "illimitato" |
| NON VALUTABILE | Dati insufficienti o categoria non applicabile | Durata assente; categoria "traffico-fornitore" usata da un datore di lavoro |

Convenzioni dello strumento: 1 mese = 30 giorni, 1 anno = 365 giorni, "24 ore" =
1 giorno; sono dichiarate nell'esito. L'esito automatico è un supporto alla
valutazione del titolare e del DPO, non la sostituisce.

# Parte VIII — Domande frequenti

**1. La skill sostituisce il DPO o il consulente legale?** No. Industrializza il
metodo e la documentazione; la responsabilità resta del titolare (art. 35, par. 1) e
il parere del DPO resta un passaggio formale del processo.

**2. Il documento prodotto è "valido per il Garante"?** Il documento copre tutti i
contenuti minimi dell'art. 35, par. 7 ed è costruito sul metodo che lo stesso
Garante ha raccomandato alle PMI; dalla versione 3.0 il quality gate attesta che le
sezioni sono presenti, coerenti e senza segnaposto. La difendibilità dipende però
dalla qualità delle risposte: la skill obbliga a motivare e lo strumento verifica la
coerenza, ma nessuno dei due può verificare fatti aziendali.

**3. Il trattamento è già attivo da anni: ha senso fare la DPIA ora?** Sì, ed è
dovuto se il trattamento rientra nei criteri: l'obbligo non si prescrive. La skill
documenta onestamente la tempistica reale.

**4. Posso usare una sola DPIA per più trattamenti?** Sì, se sono simili e
presentano rischi elevati analoghi (art. 35, par. 1, ultima frase). La skill lo
verifica nel triage (esenzione D5.2) e annota l'analogia.

**5. Devo sempre sentire gli interessati?** L'art. 35, par. 9 dice "se del caso".
Se non li consulti, la skill registra una motivazione documentata: è la mancata
motivazione a essere indifendibile, non la mancata consultazione in sé; `coerenza`
segnala la sezione 6.3 vuota di entrambe (C-ART35-9).

**6. Che differenza c'è con il software PIA della CNIL?** Stesso metodo, quattro
differenze: la skill copre anche il "se" (triage italiano), parla italiano
normativo (elenco Garante, Codice privacy), produce direttamente i documenti e li
controlla prima della consegna. Su richiesta può esportare un riepilogo ricopiabile
nel tool CNIL.

**7. I miei dati restano riservati?** L'intervista può toccare informazioni
riservate: la skill non inserisce nominativi di persone fisiche nel documento
(usa i ruoli), classifica l'output USO INTERNO e la funzione `riservatezza` cerca
codici fiscali, e-mail personali, telefoni e nomi prima della consegna. Valgono le
condizioni d'uso dell'ambiente Claude in cui la esegui.

**8. Quanto dura davvero?** Modalità B: 10-15 minuti. Modalità A essenziale: circa
un'ora. Completa: 1,5-2 ore, frazionabili (lo stato si salva). Il quality gate
richiede pochi secondi; le correzioni dipendono da quanti difetti trova.

**9. E se compare l'AI Act?** Per i sistemi AI ad alto rischio la FRIA (art. 27
Reg. (UE) 2024/1689) è un istituto distinto che può attingere alla DPIA: la skill
segnala il raccordo senza confondere i due documenti.

**10. La skill può sbagliare?** Sì, come ogni strumento. Le difese: fonti
pre-verificate e datate, obbligo di motivazione, lacune tracciate, limiti dichiarati
nel documento, quality gate automatico. Il controllo finale umano (titolare e DPO) è
parte del metodo, non un optional.

**11. Lo strumento dice DIFETTO ma secondo me il documento è giusto: che faccio?**
Leggere il codice del rilievo (Appendice F) e la sezione indicata. Se il rilievo
dipende da una formula non standard (per esempio l'esito del triage scritto in modo
diverso dal template), basta adottare la formula del template; se dipende da una
scelta sostanziale (per esempio una misura in 5.2 che non si vuole nel piano), la
scelta va scritta nel documento e la misura tolta da 5.2. Lo strumento non si può
"zittire": è il punto.

**12. Posso usare `log-compliance` senza fare la DPIA?** Sì: basta un file con la
tabella dell'inventario (template `templates/profilo-it-inventario-log.md`) o un CSV.
L'esito vale come verifica interna; se emergono difformità, è un buon motivo per
avviare la DPIA del trattamento interessato.

# Parte IX — Modalità C: la DPIA come relazione specialistica

## 26. Perché una terza modalità

Molte DPIA redatte da esperti sono relazioni discorsive: parti e capitoli con prosa
argomentata, poche tabelle, un indice che segue il modello dell'organizzazione o
quello di una DPIA precedente. Il template CNIL della Modalità A resta valido, ma la
sua struttura non è un obbligo di legge: ciò che la legge impone è il **contenuto**
(art. 35, par. 7 GDPR; allegato 2 delle Linee guida WP 248). La Modalità C separa
quindi le due cose: lo schema CNIL diventa una lista di controllo dei contenuti, la
**matrice di copertura** (references/08), e l'indice è libero.

La matrice elenca 45 contenuti con identificativo stabile (C01…C45), ciascuno con la
fonte puntuale, il contenuto minimo e la classe di obbligatorietà: **M** obbligatorio
(31), **C** condizionato (8: per esempio i trasferimenti extra-UE o il controllo a
distanza dei lavoratori, da coprire o dichiarare non applicabili con motivo), **R**
raccomandato (6: sintesi, competenze dei redattori, pubblicazione e simili). La
tabella del par. 4 di references/08 dimostra che ogni punto dell'allegato 2 WP 248 e
ogni lettera dell'art. 35, par. 7 corrispondono ad almeno un contenuto.

## 27. Gli indici disponibili

| Indice | File | Quando sceglierlo |
|---|---|---|
| Relazione in quattro parti | templates/indici/relazione-quattro-parti.md | Descrizione → necessità e proporzionalità → rischi → opinione delle parti: la struttura più diffusa nelle amministrazioni e nelle autorità italiane (26 capitoli) |
| CNIL in forma discorsiva | templates/indici/relazione-cnil.md | Si vogliono le quattro sezioni CNIL ma scritte in prosa, con le sole tabelle della metrica, dei rischi e della mappa |
| ISO/ENISA | templates/indici/relazione-iso-enisa.md | L'organizzazione applica ISO/IEC 27001 o 27005 e vuole integrare la DPIA nel sistema di gestione; segue la sequenza ENISA (contesto → impatto → minacce e probabilità → rischio → misure) |
| Indice libero o ereditato | templates/indici/relazione-indice-libero.md | Il committente impone un proprio indice o si aggiorna una DPIA esistente conservandone la struttura |

Ogni indice predefinito contiene, per capitolo, l'elenco dei contenuti C01-C45 che
deve esibire e una mappa di copertura già compilata con i capitoli (da confermare con
lo stato effettivo). L'indice libero ha solo cinque vincoli di forma: titolo e tabella
di intestazione, intestazioni Markdown per i capitoli, capitolo della metrica con la
tabella Parametro/Valore, almeno una tabella dei rischi con intestazioni riconoscibili,
allegato «Mappa di copertura» con tutte le 45 righe.

## 28. Le metriche del rischio

La Modalità C ammette tre metriche (references/09), purché dichiarate nel documento:

- **CNIL**: quattro livelli di gravità e quattro di probabilità, griglia della skill
  (verde, giallo, arancio, rosso); soglia dell'art. 36: gravità e probabilità residue
  entrambe almeno 3.
- **ENISA**: tre livelli di probabilità e quattro di impatto, combinati con la tabella 6
  del *Handbook on Security of Personal Data Processing* (2017); soglia dell'art. 36:
  rischio residuo «alto». Attenzione: alcune DPIA in circolazione dichiarano «ENISA» ma
  usano una griglia più indulgente; lo strumento la accetta solo se dichiarata come
  personalizzata.
- **Personalizzata**: da 2 a 5 livelli per asse, combinazione a matrice o per prodotto
  o somma con soglie, livelli di rischio con giudizio e indicazione di quali valgono
  come «elevato». Lo strumento rifiuta le metriche senza livello elevato o in cui la
  combinazione massima non è elevata.

La dichiarazione è una tabella a due colonne nel capitolo della metrica (`| Metrica |
ENISA |` basta per le metriche nominate; la personalizzata richiede scale, combinazione
e righe della matrice). La tabella dei rischi può avere colonne in qualunque ordine,
purché le intestazioni siano riconoscibili (Rischio o Evento temuto; Gravità, Impatto
o Danno; Probabilità; eventualmente le colonne residue e il livello): i valori possono
essere numeri o descrittori della metrica («Alto»). Stime inerenti e residue possono
stare in due tabelle; la residua è riconosciuta dalle colonne «residuo/a» o dalla
didascalia «dopo le misure».

## 29. Come si lavora

**Passo 1 — Scelta dell'indice e della metrica** con la skill (o a mano, copiando il
template).

**Passo 2 — Redazione per capitolo**: la skill conduce l'intervista nell'ordine logico delle
Fasi 1-6 ma scrive prosa nei capitoli scelti, indicando per ciascuno i contenuti che
deve esibire. Le uniche tabelle obbligatorie sono la metrica, i rischi (una riga per
evento temuto, mai una stima «in blocco») e il piano delle misure con responsabile e
termine.

**Passo 3 — Mappa di copertura**: `python3 scripts/dpia_tool.py copertura DPIA.md
--proponi --out mappa.md` produce una proposta basata sui titoli dei capitoli e su indicatori
lessicali, con stato «da confermare»; la proposta va confermata riga per riga
(coperto / parziale / assente / non applicabile con motivo) e inserita come ultimo
allegato. Sul caso di prova reale la proposta indica il capitolo giusto in circa
quattro casi su cinque: è un punto di partenza, non un giudizio.

**Passo 4 — Quality gate**: `controlla` riconosce da solo la relazione (allegato «Mappa di
copertura» o campo «Metrica del rischio» nell'intestazione) ed esegue valida,
coerenza, rischi, fonti, riservatezza e copertura con la metrica dichiarata; zero
difetti prima della consegna, come in Modalità A.

**Passo 5 — Deliverable**: DOCX/PDF dal Markdown canonico, con la mappa di copertura
in allegato.

Per allegare la mappa di copertura a una DPIA redatta sul template CNIL (Modalità A),
`copertura DPIA.md --da-template --out mappa.md` la genera dalle sezioni del template.

## 30. Che cosa controlla lo strumento in Modalità C

| Funzione | Controlli |
|---|---|
| valida | Intestazione con il campo «Metrica del rischio»; metrica dichiarata e interpretabile; capitoli non vuoti; segnaposto e indicazioni di redazione dei template rimossi; riferimenti a strumenti di lavoro assenti; avvertenza finale |
| coerenza | Motivazione dell'obbligo con riferimenti puntuali; verifica ex art. 36 coerente con i rischi residui nella metrica; opinione degli interessati raccolta o motivata; decisione del titolare riconoscibile; riesame con periodicità; misure del piano con responsabile e termine |
| rischi | Lettura delle tabelle libere; valori nella scala della metrica; residui non superiori agli inerenti; livello dichiarato uguale a quello calcolato; avviso se una sola riga di rischio; soglia art. 36 |
| copertura | Tutte le 45 righe presenti; stati ammessi; capitoli esistenti e non vuoti; contenuti M coperti; C coperti o non applicabili con motivo; R assenti segnalati; parere del DPO obbligatorio se il titolare è un soggetto pubblico; avviso quando nel capitolo mancano gli indicatori lessicali del contenuto |

I due esempi in `verifica/` mostrano i due esiti possibili: la relazione in quattro
parti sulla geolocalizzazione della flotta supera il quality gate; la trascrizione
pseudonimizzata di una DPIA reale, con indice ereditato, produce dieci difetti di
copertura (stima del rischio unica, misure senza responsabile e termine, verifica
dell'art. 36 assente, nessun collegamento tra misure e rischi, alcuni diritti trattati
solo in parte): è l'uso tipico della Modalità C su un documento esistente.

# Parte X — Modalità D: analizzare una DPIA esistente

## 31. Che cosa fa e che cosa produce

La Modalità D valuta una DPIA già scritta, da chiunque e in qualunque forma: il template
CNIL della skill, una relazione a indice libero, un documento Word o PDF convertito in
Markdown. Risponde alle domande «è completa?», «è conforme?», «che cosa manca?», «che
cosa va corretto prima della firma?». Il criterio è lo stesso della Modalità C: la
matrice di copertura dei 45 contenuti (references/08) e le metriche (references/09), più
24 verifiche normative puntuali (references/10): dallo svolgimento della DPIA prima
dell'avvio del trattamento (art. 35, par. 1) al riesame (art. 35, par. 11), passando per
la motivazione dell'obbligo, la descrizione sistematica, necessità e proporzionalità, i
diritti, i responsabili e i trasferimenti, i rischi per evento con metrica dichiarata, le
misure collegate ai rischi, il rischio residuo e l'art. 36, il parere del DPO, l'opinione
degli interessati, la decisione del titolare, i dati particolari e giudiziari, i
lavoratori, le decisioni automatizzate, la riservatezza del documento, le citazioni, la
coerenza interna.

Ogni rilievo ha uno di tre livelli. **Prescrizione**: ciò che manca o contrasta con la
norma e va corretto prima della firma, con fonte puntuale e azione correttiva.
**Suggerimento**: ciò che migliora qualità, chiarezza o difendibilità. **Conforme**: ciò
che è in ordine, con l'evidenza nel testo (capitolo, riga, citazione). I contenuti
condizionati (responsabili, trasferimenti, lavoratori, decisioni automatizzate) danno
«prescrizione se la condizione ricorre»: la skill verifica la condizione leggendo il
documento.

Il prodotto è il rapporto `ANALISI_<nome>.md` (e il DOCX): intestazione; brief; lista di
controllo dei contenuti; analisi del testo per capitolo (specificità, motivazione,
coerenza, riferimenti, leggibilità); conformità normativa; in ordine / non in ordine;
suggerimenti; prescrizioni; allegato con il rapporto automatico dello strumento.

## 32. Come si usa

1. Fornire il documento. Un DOCX o un PDF viene convertito in Markdown (per i PDF senza
   testo estraibile la skill legge le pagine); i nominativi sono sostituiti da ruoli prima
   di salvare qualunque file di lavoro.
2. La skill esegue `analizza`: la parte meccanica del rapporto è compilata subito
   (formato, metrica, mappa dichiarata o proposta, quality gate, evidenze, verifiche,
   prescrizioni e suggerimenti automatici).
3. La skill legge il documento per intero e completa le parti di giudizio: brief con il
   giudizio complessivo motivato (consegnabile / da integrare / da rifare) e i tre punti
   più rilevanti; analisi del testo con esempi; motivazione delle verifiche; conferma
   degli stati presunti; suggerimenti e prescrizioni riordinati per gravità, ciascuno con
   capitolo, fonte e azione.
4. Consegna del rapporto in MD e DOCX; proposta di correggere la DPIA in Modalità A o C
   riusando i capitoli esistenti.

Sul caso di prova reale pseudonimizzato (`verifica/relazione_FVOE_pseudonimizzata.md`)
lo strumento produce il giudizio «da integrare prima della firma» con prescrizioni su
rischi stimati in blocco, piano senza responsabili e termini, verifica dell'art. 36
assente, misure non collegate ai rischi, diritti trattati in parte, stato del trattamento
non dichiarato; sulla relazione d'esempio conforme produce «consegnabile» con soli
suggerimenti (citazioni non in base da verificare).

## 33. Limiti dell'analisi automatica

Lo strumento verifica presenza, struttura e coerenza, non la verità dei fatti dichiarati
né la qualità delle motivazioni: un capitolo che cita le parole giuste risulta
«presunto conforme» finché la lettura non lo conferma. Le verifiche condizionate
richiedono di sapere se la condizione ricorre (lavoratori, trasferimenti, decisioni
automatizzate): lo strumento lo segnala, la lettura decide. Le prescrizioni automatiche
derivano da norme già verificate nella skill; ogni prescrizione aggiunta dal giudizio
cita la propria fonte o è marcata da verificare.

# Appendici

## Appendice A — Le 12 tipologie dell'elenco Garante (sintesi operativa)

Provvedimento n. 467/2018, allegato 1 (testo integrale nel file
`references/02_normativa-italia.md` della skill): 1 scoring/profilazione su larga
scala; 2 decisioni automatizzate con effetti giuridici o analoghi; 3 monitoraggio
sistematico (incl. metadati); 4 larga scala di dati ad alto contenuto personale
(comunicazioni, ubicazione, dati finanziari); 5 controllo a distanza dei lavoratori
con sistemi tecnologici; 6 trattamenti non occasionali su soggetti vulnerabili;
7 tecnologie innovative (con almeno un altro criterio WP 248); 8 scambio di dati su
larga scala tra titolari per via telematica; 9 interconnessione/combinazione di
dataset; 10 dati artt. 9-10 interconnessi con dati raccolti per altre finalità;
11 biometria sistematica; 12 genetica sistematica.

## Appendice B — I 9 criteri WP 248 rev. 01

1 valutazione/scoring; 2 decisione automatizzata con effetti; 3 monitoraggio
sistematico; 4 dati sensibili o altamente personali; 5 larga scala; 6 combinazione
di dataset; 7 interessati vulnerabili; 8 innovazione tecnologica/organizzativa;
9 impedimento all'esercizio di diritti o all'accesso a servizi/contratti.
**Regola: due o più criteri → DPIA; uno solo → valutare (e motivare).**

## Appendice C — Le scale CNIL (riassunto)

**Gravità.** 1 Trascurabile: disagi superabili senza problemi (spam, perdita di
tempo). 2 Limitata: disagi significativi ma superabili (costi imprevisti, account
bloccato, stress). 3 Significativa: conseguenze serie (perdita di lavoro o casa,
frode subita, depressione). 4 Massima: conseguenze irreversibili (debiti
insostenibili, inabilità, pericolo di vita). Modulatori: identificabilità dei dati,
numero di interconnessioni e destinatari.

**Probabilità.** 1 Trascurabile: non sembra possibile. 2 Limitata: sembra
difficile. 3 Significativa: sembra possibile. 4 Massima: sembra estremamente
facile. Modulatori: esposizione a Internet, interconnessioni, stabilità del
sistema.

**Zone della griglia (funzione `rischi` e mappa).** Verde: (P1,G1), (P1,G2),
(P2,G1). Giallo: (P2,G2), (P1,G3), (P3,G1). Arancio: (P1,G4), (P4,G1), (P2,G3),
(P3,G2). Rosso: tutte le altre combinazioni, fra cui ogni coppia con G≥3 e P≥3, che
è anche la soglia dell'art. 36 per i rischi residui.

**Piano d'azione.** Difficoltà e costo su 3 livelli; termine: trimestre / anno /
3 anni; avanzamento: non avviato / in corso / completato.

## Appendice D — Glossario essenziale

Titolare (controller): chi decide finalità e mezzi. Responsabile (processor): chi
tratta per conto del titolare — attenzione al falso amico francese *responsable* =
titolare. Interessato: la persona cui i dati si riferiscono. Categorie particolari:
art. 9 (salute, biometria identificativa, opinioni…). Larga scala: numero di
interessati, volume, durata, estensione geografica (WP 248). Glossario completo
IT/EN/FR nel file `references/04_glossario.md`.

## Appendice E — Contenuto del pacchetto

`SKILL.md`; `MANUALE.md`; `references/01_metodologia-cnil.md`,
`02_normativa-italia.md`, `03_basi-conoscenza.md`, `04_glossario.md`,
`05_questionario-triage.md`, `06_profilo-it-conservazione-log.md`,
`07_profilo-it-procedura.md`, `08_matrice-copertura.md`, `09_metriche-rischio.md`,
`10_analisi-dpia.md`; `templates/analisi-dpia.md`;
`templates/indici/relazione-quattro-parti.md`, `relazione-cnil.md`,
`relazione-iso-enisa.md`, `relazione-indice-libero.md`;
`verifica/relazione_S1_quattro-parti.md`, `relazione_FVOE_pseudonimizzata.md`;
`templates/dpia-template.md`, `valutazione-necessita.md`, `esempio-compilazione.md`,
`profilo-it-inventario-log.md`, `accordo-sindacale-art4.md`;
`scripts/dpia_tool.py`, `scripts/genera_dpia.py`.

## Appendice F — Codici dei rilievi dello strumento

| Codice | Funzione | Livello tipico | Significato |
|---|---|---|---|
| V-INTEST, V-CAMPO, V-VUOTO, V-DATA | valida | DIFETTO / AVVISO | Intestazione assente, campo obbligatorio assente o vuoto, data non riconosciuta |
| V-SEZIONE, V-VUOTA, V-SINTESI | valida | DIFETTO / AVVISO | Sezione dell'art. 35.7 assente o vuota; sintesi direzionale assente |
| V-SEGNAP | valida | DIFETTO | Segnaposto del template non compilato |
| V-LACUNE | valida | LACUNA | Occorrenze di "da verificare" / [FONTE DA VERIFICARE] |
| V-SCALA, V-GP, V-GPRES | valida | DIFETTO | Valore fuori scala 1-4; G/P iniziale o residuo non valorizzato |
| V-ESITO, V-AVVERT | valida | DIFETTO / AVVISO | Riga dell'esito del triage assente; avvertenza finale assente |
| V-INTERNO | valida | DIFETTO | Riferimento a script, funzioni, file di lavoro, fasi o alla skill nel testo del documento (il documento non parla del processo che lo ha prodotto) |
| V-ALLA | valida | AVVISO | Allegato A (estratto del registro) non compilato nel documento |
| C-ESITO, C-TRIAGE, C-TIP7, C-INCERTI | coerenza | DIFETTO / AVVISO / LACUNA | Esito non riconoscibile o incoerente con le tabelle; tipologia 7 da sola; righe di triage incerte |
| C-GRES, C-PRES, C-INVAR, C-ACCETT | coerenza | DIFETTO / AVVISO | Residuo maggiore dell'iniziale; misure senza effetto sui valori; rischio rosso dichiarato accettabile |
| C-ART36 | coerenza | DIFETTO / AVVISO | Sezione 5.4 incoerente con la soglia dei residui |
| C-ORFANA | coerenza | DIFETTO | Misura aggiuntiva di 5.2 assente dal piano 6.1 |
| C-RESP, C-TERMINE, C-AVANZ, C-PIANO | coerenza | DIFETTO / AVVISO | Misura senza responsabile o termine; avanzamento non standard; riga del piano malformata |
| C-DURATA, C-GIUST | coerenza | DIFETTO | Durata di conservazione assente/illimitata o senza giustificazione |
| C-ART35-9, C-DECIS, C-SINTESI, C-RIESAME | coerenza | DIFETTO / AVVISO | Opinione degli interessati non trattata; decisione non riconoscibile; sintesi contraddittoria; riesame senza data |
| R-GP, R-SCALA, R-ART36 | rischi | DIFETTO / AVVISO | G/P non valorizzati o fuori scala; soglia art. 36 raggiunta dai residui |
| F-GDPR, F-NONBASE | fonti | DIFETTO / AVVISO / LACUNA | Articolo del GDPR inesistente; citazione non in base pre-verificata |
| P-CF, P-IBAN, P-EMAIL, P-TEL, P-NOME, P-NASCITA, P-TARGA, P-NOMENOTO | riservatezza | DIFETTO / AVVISO | Dato identificativo di persona fisica nel documento |
| SCADUTA | scadenzario | stato | Misura del piano con termine superato e non completata |
| V-GUIDA, V-CAPITOLI | valida (Modalità C) | DIFETTO | Indicazione di redazione del template lasciata nel testo; nessun capitolo |
| M-METRICA, M-NOME | valida (Modalità C) | DIFETTO / AVVISO | Metrica assente o non interpretabile (o incoerente con quella nominata); nome in intestazione diverso dalla tabella |
| C-TRIAGE, C-ART36, C-ART35-9, C-DECIS, C-RIESAME, C-RESP, C-TERMINE, C-PIANO | coerenza (Modalità C) | DIFETTO / AVVISO | Come in Modalità A, letti nei capitoli mappati sui contenuti C02, C24, C39, C40, C41, C35 |
| R-METRICA, R-TABELLA, R-VALORE, R-UNICA, R-RESIDUO, R-LIVELLO | rischi (Modalità C) | DIFETTO / AVVISO | Metrica assente; nessuna tabella dei rischi riconoscibile; valore fuori dalla scala; una sola riga; stima residua assente; livello dichiarato diverso dal calcolato |
| K-MAPPA, K-RIGA, K-IGNOTO, K-STATO, K-CONFERMA | copertura | DIFETTO / AVVISO | Mappa assente; riga mancante; identificativo ignoto; stato non ammesso; stato «da confermare» non confermato |
| K-CAPITOLO, K-VUOTO, K-NOTA, K-NA | copertura | DIFETTO | Capitolo inesistente o vuoto; nota mancante per parziale/non applicabile; «non applicabile» su contenuto non condizionato |
| K-M, K-C, K-R, K-DPO, K-INDIZI | copertura | DIFETTO / AVVISO | Contenuto obbligatorio o condizionato non coperto; raccomandato assente; parere DPO non applicabile per un titolare pubblico; indicatori lessicali assenti nel capitolo |
| N01-N24 | analizza | prescrizione / suggerimento / conforme | Verifiche normative della Modalità D (references/10): esito conforme / parziale / non conforme / non applicabile / non valutabile con motivazione |

## Appendice G — Categorie ammesse dall'inventario dei log

`ads` (access log degli amministratori di sistema; minimo 180 giorni), `posta`
(metadati/log della posta elettronica dei lavoratori; orientativo massimo 21 giorni
senza garanzie art. 4), `navigazione` (log di navigazione; aggregati senza limite
numerico, individuali come la posta), `videosorveglianza` (24 ore di regola; fino a
72 ore con motivazione; fino a 7 giorni con argomentazione rafforzata o norma
specifica; oltre, solo con norma), `dossier-sanitario` (minimo 24 mesi),
`perimetro` (soggetti del perimetro di sicurezza nazionale cibernetica; minimo 24
mesi), `nis2` (durata da definire e documentare), `traffico-fornitore` (solo
fornitori di comunicazioni elettroniche: 12/24 mesi, 30 giorni), `applicativo`,
`sistema`, `rete`, `altro` (durata finita e motivata; art. 4 se controllo a distanza
possibile). Riferimenti e regole complete in `references/06_profilo-it-conservazione-log.md`.

## Appendice H — Limiti e avvertenze

La skill fornisce supporto metodologico e documentale e **non costituisce parere
legale**; la responsabilità della DPIA è del titolare (art. 35, par. 1 GDPR). I
riferimenti normativi sono verificati alle date indicate nei file di riferimento:
per atti successivi la skill ricorre al web o segnala la fonte come da verificare.
Le scale del metodo sono ordinali: per trattamenti ad altissimo rischio valutare
un'integrazione quantitativa. I controlli dello strumento sono sintattici e di
coerenza interna: non verificano la verità dei fatti dichiarati né la qualità delle
motivazioni; la scansione di riservatezza è euristica. Sanzioni per violazione degli
artt. 35-36: fino a 10.000.000 EUR o 2% del fatturato mondiale annuo (art. 83,
par. 4, lett. a).

---
*Forma canonica di questo manuale: `01_manuale-installazione-uso.md` (R3.7). Il
rendering DOCX è generato dal medesimo sorgente; in caso di divergenza fa fede il
Markdown.*
