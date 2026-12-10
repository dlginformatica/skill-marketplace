# 11 — Documento di check delle fonti (DCF) — OBBLIGATORIO

## 1. Regola di obbligatorietà

OGNI volta che la skill produce un deliverable (parere, atto, contratto, memorandum consegnato, analisi documentale, verifica citazioni, risposta di merito), produce ANCHE il Documento di check delle fonti. Nessuna eccezione discrezionale. Il DCF censisce TUTTE le fonti usate — norme, sentenze, prassi, dottrina — e organizza la verifica in DUE passate: la prima a carico della skill (compilata integralmente prima della consegna), la seconda a carico dell'operatore umano (predisposta dalla skill come checklist operativa, da completare prima di qualunque uso esterno del deliverable).

Su OPZIONE ESPRESSA dell'utente per pratiche bagatellari o seriali è ammesso il **DCF-lite**: tabella unica fonti+esito+cosa-fare, leggenda a tre righe, niente sezioni separate — l'obbligo e la doppia passata restano, si riduce solo la forma. La scelta si registra nel DCF stesso.
Proporzionalità della forma, non dell'obbligo:
- deliverable consegnato come FILE → DCF come file separato nella stessa cartella, nome `<radice-deliverable>_CHECK-FONTI.md`;
- risposta di merito resa SOLO in chat (complessità bassa) → DCF in forma compatta in coda alla risposta (tabella unica + blocco passata 2 ridotto);
- più deliverable della stessa sessione sullo stesso caso → un DCF unico cumulativo è ammesso, purché la colonna «dove usata» distingua i documenti.

Per gli atti passati dal tribunale simulato (rif. 14) si allega ANCHE il Verbale del ciclo: DCF e Verbale sono i due allegati gemelli dell'atto. L'appendice «Verifiche effettuate» dei deliverable NON sostituisce il DCF: lo richiama («v. Documento di check delle fonti allegato») e ne riporta solo la sintesi.

## 2. Struttura del DCF

```
DOCUMENTO DI CHECK DELLE FONTI
Deliverable: <titolo e nome file> | Caso: <riferimento> | Data: <AAAA-MM-GG>
Prodotto da: skill avvocato-italia v<versione> | Stato: PASSATA 1 COMPLETATA — PASSATA 2 IN ATTESA OPERATORE

== LEGGENDA DEI SEMAFORI — leggere PRIMA di toccare qualunque riga ==

| Semaforo | Cosa significa | Cosa devi fare tu |
|---|---|---|
| 🟢 VERIFICATA | Qualcuno ha APERTO la fonte ufficiale (Normattiva, sito della Corte, GU...), ha LETTO il testo e il testo dice davvero cio' che il documento gli fa dire. | Controllo rapido di conferma dalla colonna «Cosa fare», poi sigla. Le 🟢 di contorno si controllano a campione. |
| 🟡 PLAUSIBILE, NON VERIFICATA | Citazione quasi certamente giusta (piu' fonti indipendenti concordano), MA nessuno ha ancora aperto il testo ufficiale. Non e' un errore: e' un controllo che manca. | OBBLIGATORIO: apri il link/registro indicato nella riga, confronta col criterio scritto, poi sigla. Finche' ci sono 🟡 non siglate, il documento NON esce dallo studio. |
| 🟡 forte | Come 🟡, ma il testo e' stato letto per intero su fonte secondaria affidabile: manca solo il riscontro sulla fonte ufficiale. | Stesso obbligo del 🟡. |
| 🔴 SOSPETTA | Probabilmente sbagliata o inventata. Non deve MAI comparire nel documento finale. | Se la trovi nel deliverable: ferma tutto e segnala a chi ha redatto. Non «aggiustarla» da solo. |

Quattro regole senza eccezioni:
1. 🟡 = «non ancora controllata», NON «probabilmente sbagliata» — ma nemmeno «va bene cosi'»: va controllata.
2. Il verde non si assegna MAI a memoria o per fiducia: solo dopo aver aperto e letto la fonte.
3. Siglare senza aver fatto il controllo scritto nella riga equivale a firmare il falso.
4. Se non capisci cosa fare su una riga, NON siglare: chiedi.

I marcatori tra quadre ([FORMATO ANOMALO], [POSSIBILE CITAZIONE INVENTATA], [VERIFICA AGGIORNAMENTO],
[DOTTRINA DA RISCONTRARE]...) spiegano PERCHE' una fonte non e' verde e cosa controllare con priorita'.

== PASSATA 1 — VERIFICA DELLA SKILL (compilata) ==

A. NORME
| # | Estremi canonici (come restituiti dalla fonte: denominazione, data, numero, G.U.) | Art./comma | Dove usata | Affermazione che sostiene | Strumento, query, data e ora (fonte.consultato_il; «da cache del __» se dichiarato) | Esito LexItalia e avvertenze | Link (solo se restituito) | Vigenza alla data rilevante | Esito |
(una riga per OGNI norma citata nel deliverable; esito: 🟢/🟡/🔴 + eventuale marcatore [.]; nessuna norma del deliverable può mancare; la colonna «Esito LexItalia» riporta VERIFICATO / ATTO_VERIFICATO / ... o «non interrogato» con il motivo; se almeno una riga proviene da LexItalia la tabella chiude con la riga «Dati: Normattiva Open Data (dati.normattiva.it), licenza CC BY 4.0» — questa tabella È la nota sulle fonti del metodo LexItalia 2.0, rif. 01 §7)

B. GIURISPRUDENZA
| # | Estremi | Dove usata | Principio per cui è citata | Testo/massima recuperati? (sì/no + estratto) | Strumento, query, data | Pertinenza confermata | Esito |

C. PRASSI (delibere, circolari, comunicati, linee guida)
| # | Estremi | Dove usata | Natura (vincolante/non) | Strumento, query, data | Esito |

D. DOTTRINA
| # | Autore, anno, titolo, sede, riferimento puntuale | Dove usata | Tesi attribuita | Fonte consultata (URL/registro, data) | Esito |
(le voci senza riferimento puntuale verificato sono SEMPRE marcate [DOTTRINA DA RISCONTRARE])

E. DATI A SCADENZA usati (tassi, soglie, parametri): valore, fonte, data ultimo riscontro, prossima riverifica.

F. DICHIARAZIONI DELLA SKILL
1. Completezza: nel deliverable non esistono citazioni assenti da queste tabelle. [sì/no — se no, il deliverable NON è consegnabile]
2. Integrità di filiera: ogni citazione proviene dal memorandum di ricerca. [sì/no]
3. Lacune e fonti 🟡/🔴: elenco con conseguenze sulla solidità delle tesi.
4. Strumenti indisponibili in sessione e vie degradate percorse (in particolare: server LexItalia collegato sì/no; esiti SERVIZIO_NON_DISPONIBILE).
5. Conteggio dei caratteri degli atti soggetti a limite (civile: D.M. 110/2023; amministrativo: decreto PCdS 167/2016) e profilo di ciclo applicato (rif. 14 §1: A/B/C, chi lo ha scelto).

== PASSATA 2 — VERIFICA DELL'OPERATORE (da completare prima dell'uso esterno) ==

Istruzioni: per OGNI riga delle tabelle A-D l'operatore esegue il controllo indicato e sigla.
Priorità: prima tutte le 🟡 e le [.] marcate; poi le 🟢 PORTANTI (fondano una tesi o una domanda); le 🟢
notorie di contorno possono essere verificate a campione (dichiarando il campione).

| # rif. | Cosa fare (registro/URL da aprire, cosa confrontare) | Esito operatore (CONFERMATA / DA SOSTITUIRE / ESPUNTA) | Sigla | Data |
(la skill precompila la colonna «Cosa fare» con il percorso di verifica più diretto: URL Normattiva/ELI
dell'articolo, link ECLI della Consulta, ricerca SentenzeWeb per la Cassazione, openga/sito GA per TAR e CdS,
pagina delibere ANAC, ecc.)

ESITO FINALE PASSATA 2 (a cura dell'operatore):
[ ] Tutte le fonti confermate — il deliverable è utilizzabile.
[ ] Fonti sostituite/espunte: il deliverable VA AGGIORNATO prima dell'uso (elenco modifiche: ...).
Operatore: ______________  Data: __________

AVVERTENZA: fino al completamento della Passata 2 il deliverable è una BOZZA AD USO INTERNO e non può
essere depositato, notificato o trasmesso a terzi. (Limite professionale ex L. 247/2012 in calce al deliverable.)
```

## 3. Regole di compilazione (passata 1)

1. Il DCF si compila DALLE tabelle del memorandum di ricerca, non rileggendo «a memoria» il deliverable: poi si esegue il controllo inverso (grep/rilettura) per garantire la dichiarazione F.1 di completezza — ogni «art.», «sent.», «delibera», «Cass.», «Cons. Stato», «Corte cost.», «D.Lgs.», «L.», «Reg.», «Dir.» deve avere la sua riga. Il controllo inverso copre TUTTO il fascicolo consegnato: atto/parere, MA ANCHE strategia, verbale del tribunale simulato e appendici — la verifica incrociata del ciclo 3 (2026-06-11) ha trovato proprio lì le citazioni sfuggite. Inoltre il 🟢 «notorio» (eccezione rif. 01 §2) è legittimo SOLO se la verifica del testo vigente è DOCUMENTATA nel tracciato: un notorio non documentato si dichiara 🟡, punto.
2. Gli esiti riportano lo stato REALE della verifica (disciplina dei flag, rif. 01 §2): mai promuovere un 🟡 nel DCF per estetica; il DCF esiste per esporre i 🟡, non per nasconderli.
3. La colonna «Affermazione che sostiene» è obbligatoria e specifica: è ciò che consente all'operatore di controllare la PERTINENZA, non solo l'esistenza.
4. Per i deliverable senza citazioni (rarissimi: es. una bozza organizzativa) il DCF si produce comunque, con le tabelle vuote e la dichiarazione esplicita «il deliverable non contiene citazioni».
5. Il DCF è registrato nel MANIFEST di release insieme al deliverable, quando si lavora a release.
6. La LEGGENDA DEI SEMAFORI si riproduce SEMPRE integrale in ogni DCF, anche nella forma compatta in chat (in chat è ammessa la versione a tre righe: 🟢 = fonte ufficiale aperta e letta; 🟡 = quasi certa ma nessuno ha aperto il testo ufficiale, controllo obbligatorio prima dell'uso; 🔴 = probabilmente inventata, non usare). Un DCF senza leggenda non è conforme: il documento deve essere leggibile da un collaboratore che non ha mai visto la skill.
7. LINK: nel deliverable un link a Normattiva compare solo se restituito da LexItalia con esito VERIFICATO o ATTO_VERIFICATO (o composto da dati ufficiali con esito «non verificabile», dichiarato come tale); mai composto a mano; negli atti da depositare i link restano nel DCF.

## 4. Predisposizione della passata 2 (dovere della skill)

La skill NON può eseguire la passata 2 (è il controllo umano indipendente: questa separazione è lo scopo del doppio livello), ma deve renderla ESEGUIBILE IN MINUTI: ogni riga della checklist operatore contiene il percorso più breve alla fonte (URL diretto quando esiste, altrimenti registro + chiave di ricerca esatta) e il criterio di confronto («verificare che il comma 3 preveda ...», «verificare che la massima riguardi ...»). Una passata 2 generica («verificare la fonte») è una passata 2 NON predisposta: errore di quality gate.
