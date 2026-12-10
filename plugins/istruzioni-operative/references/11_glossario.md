<!-- Titolo: Glossario operativo. Versione: 8.5.2. Data: 10 dicembre 2026. Autori: utente (testo delle regole), assistente Claude (divisione in moduli). Hash: vedi MANIFEST.md della release. Classificazione: PUBBLICO, per pubblicazione disposta dall'utente il 4 dicembre 2026. Origine: corpus esteso v.6.4 (SHA-256 6f9019b35365400fe5d92df310602f6bfba701408de067ea71dc89232057bf13), testo riprodotto senza modifiche. Dalla v.8.0 sono aggiunte in coda le voci relative al dettaglio recuperato. -->

# GLOSSARIO OPERATIVO

- **Blocker**: situazione che impedisce il proseguimento dell'attività in mancanza di informazione o decisione esterna, formalizzata secondo R19.
- **BRIEF.md**: documento di apertura del progetto, immutabile dopo conferma, contenente la sezione obbligatoria «Pre-flight strutturato» D-PF-1 → D-PF-14.
- **Categoria di errore OCR (A–F)**: classificazione delle cause di discrepanza nel loop R28.4.
- **CER (Character Error Rate)**: rapporto fra caratteri errati e caratteri totali nella verifica OCR; soglia di accettazione ≤ 0,5% per testo principale (R28.3).
- **CHANGELOG.md**: storia delle modifiche di release.
- **CHANGELOG-SKILL.md**: file vivo associato a ogni skill installata, traccia gli aggiornamenti R26.
- **`db/editoriale.sqlite`**: database SQLite del sistema editoriale R25.
- **DECISIONI.md**: registro delle decisioni utente Q-NN del progetto.
- **DEBITO-FACT-CHECK.md**: registro dei marcatori `[FONTE DA VERIFICARE]` aperti.
- **DEROGHE-PERMANENTI.md**: registro delle deroghe utente al corpus R0–R31 con valore trasversale.
- **DEROGHE-SKILL.md**: registro delle deroghe motivate da specificità di skill verticali.
- **DIFF.md**: sintesi tematica delle differenze fra release.
- **Embedding base64**: codifica di un asset binario in stringa base64 incorporata nel sorgente Markdown via data URI (R27.3).
- **`embed_status`**: campo della tabella `assets` del database R25 con valori `pending`, `embedded`, `exempt`.
- **Entità**: unità tracciabile del sistema editoriale R25 con UUID univoco.
- **Forma canonica Markdown**: sorgente `.md` di un deliverable testuale, fonte di verità del contenuto.
- **Layout Integrity Check**: verifica strutturale dell'ordine sequenziale di paragrafi, sezioni, didascalie nel loop OCR (R28.3).
- **Lectio criticae**: dichiarazione esplicita dei punti deboli in `REVIEW.md`.
- **MANIFEST.md**: indice di release con hash SHA-256, dimensione, descrizione.
- **`OCR-CERTIFICAZIONI.md`**: registro delle pipeline produttive certificate esenti dalla verifica OCR completa (R28.8).
- **`OCR-LOOP.md`**: file di tracciamento delle iterazioni del loop OCR (R28.4).
- **`OCR-REPORT-<deliverable>-iter<N>.md`**: report di sintesi di una singola iterazione del loop OCR (R28.9).
- **Pacchetto di dominio (P1–P7)**: blocco normativo modulare attivabile in `BRIEF.md` che specializza R0–R31.
- **Livello di applicazione (L0–L3)**: misura della porzione di corpus attiva sul task corrente, derivata dalla matrice R29.5 e confermata dall'utente in D-ST-3.
- **Tipo di task (T1–T6)**: classificazione della natura del lavoro richiesto ai sensi di R29.2.
- **Complessità (C1–C4)**: scala di impegno e rischio del task ai sensi di R29.3.
- **D-ST (domande di startup)**: le tre domande di avvio sessione (tipo, complessità e destinazione, conferma del livello) poste prima del pre-flight esteso ai sensi di R29.6.
- **BRIEF-LIGHT**: forma contratta del briefing, resa inline in chat al livello L1, con cinque campi (obiettivo, pubblico, registro, formato, vincoli).
- **Profilo di utilizzo**: insieme persistente di preferenze operative per un ambito di lavoro, con campi a stato (confermato/proposto/da_confermare) e storia (R30).
- **DB dei profili**: `setup/profili.json` con vista leggibile `setup/profili.md`; contiene tutti i profili e il default (R30.2).
- **Bootstrap del profilo**: compilazione integrale del profilo con l'utente al primo task o alla creazione di un profilo nuovo (R30.3).
- **Disamina del profilo**: esposizione compatta dei valori chiave preesistenti con raccolta di conferma prima dell'uso (R30.5).
- **Proposta skill (D-ST-4)**: elenco motivato delle skill pertinenti al task con autorizzazione utente o vie convenzionali (R31).
- **Pantheon dialettico**: insieme delle personas che alimentano il loop R15.
- **Persona dialettica**: voce di dominio impersonata nel loop di revisione R15.
- **Pilota**: deliverable rappresentativo su cui si valida una modifica prima del rollout cumulativo (R16).
- **PLAN.md**: piano di lavoro con milestone, deliverable, dipendenze.
- **Protocollo pre-flight strutturato**: cascata di domande D-PF-1 → D-PF-14 eseguita all'avvio del progetto.
- **Quality gate**: insieme delle verifiche R5 obbligatorie, integrate per dominio (P1–P7) e per sistema editoriale (R25.8).
- **REGOLE-PERMANENTI.md**: snapshot di progetto delle regole attive al momento dell'avvio, prodotto in `v.0.0/`.
- **REVIEW.md**: lectio criticae di release, con almeno tre punti deboli dichiarati.
- **Scope overlap**: condizione rilevata da R26.1 in cui una nuova regola, decisione o feedback rule cade nel perimetro di una skill installata.
- **Scratch space**: area temporanea di lavorazione, mai destinazione finale.
- **Skill verticale**: skill specialistica di dominio installata e attivata in progetto.
- **STATUS.md**: file vivo di stato fra sessioni, non versionato per release.
- **`SUMMARY-R25-DISATTIVAZIONE.md`**: deliverable prodotto in caso di teardown di R25 (R25.11).
- **SVG inline**: inclusione XML diretta `<svg>...</svg>` nel sorgente Markdown (R27.3).
- **`tools/editoriale/`**: cartella con gli script di gestione del sistema editoriale R25 e del tooling di embedding R27.
- **`tools/ocr-verify/`**: cartella con gli script di gestione del loop OCR R28.
- **`tools/skill-pr-template.md`**: template canonico per proposte di pull request a skill di terzi (R26.6).
- **TODO-SKILL.md**: registro delle candidature di aggiornamento skill accantonate.
- **UUID di entità**: identificatore univoco UUID v4 attribuito a ogni entità del sistema editoriale R25.
- **VERIFICA-RETROATTIVA.md**: file di esito della verifica R13.2.
- **v.x.y/**: sottocartella di release con `x` major e `y` minor (R3).
- **WER (Word Error Rate)**: rapporto fra parole errate e parole totali nella verifica OCR; soglia ≤ 1,0% per testo principale (R28.3).

---

- **Execution Core (EC.1–EC.6)**: ciclo cognitivo-operativo sempre attivo, proporzionato al livello (sezione del core precedente alle regole numerate).
- **Editorial/Compliance Framework**: apparato documentale, versioning, quality gate, review, self-containment, OCR, skill, profili, sistema editoriale, attivo secondo R29.
- **Classe di rischio (K0–K6)**: graduazione del rischio operativo (R42); il modificatore R29.5-bis può elevare il livello base della matrice.
- **Modalità operativa (M1–M9)**: postura dell'agente sul task (R36).
- **Tipologia di output (O1–O14)**: natura del deliverable (R38).
- **Stato epistemico**: qualificazione obbligatoria di ogni conclusione sostanziale (R33).
- **Assunzione sostanziale**: assunzione su fatti, norme, qualificazioni, responsabilità, dati o requisiti; non applicabile silenziosamente (R32.4).
- **Decision Record**: registrazione strutturata di una decisione rilevante (R39).
- **Gerarchia delle fonti per dominio**: ordine preferenziale delle fonti (R34).
- **Vincoli inderogabili**: veridicità, legalità, sicurezza, riservatezza, divieto di invenzione e falsificazione, robustezza adversariale, minimizzazione; prevalgono sull'istruzione utente.
- **Portabilità operativa**: adattamento del corpus alle capacità effettive dell'ambiente senza simulare adempimenti (R50).
- **D-ST-0…9**: domande di startup estese (operatore/profilo, tipo, complessità/destinazione, livello, skill, assunzioni, modalità, output, rischio, conflitti) ai sensi di R29.6.

---

Fine del corpus esteso v.6.4. Corpo normativo dal core v.6.1; Appendici A e B dal v.4.0 autorizzato, adattate di perimetro; tabella sinottica e voci nuove di glossario derivate. Nessuna sub-rule inventata; le specializzazioni dei pacchetti P1, P4–P7 (Appendice C) e l'estensione SQL R32–R34 (Appendice B) sono proposte per conferma dell'utente.

## Voci aggiunte nella v.8.0

- **Controlli di forma F1–F6**: i sei controlli del giro di rilettura R14 che fino alla v.4.0 erano le dimensioni D1–D6 (copertine e front-matter, terminologia, tipografia, cross-reference, immagini, fact-check di dominio); si aggiungono alle dimensioni di merito D1–D6 del testo sintetico di R14.
- **Dettaglio operativo**: sezione di un modulo che riporta le sotto-regole recuperate dal corpus v.4.0 o dalla v.1.2; si legge con la regola di lettura del modulo 02.
- **Foglio quesiti aperti**: strumento di gestione dei dati mancanti e delle decisioni attese, con quesiti puntuali identificati Q-NN (R19.6).
- **Giro G{N}**: singola passata completa di rilettura R14 su tutte le dimensioni e tutti i controlli; il loop termina dopo tre giri consecutivi senza errori CRITICO o IMPORTANTE (R14.3).
- **Note tecniche NT-1…NT-8**: integrazioni tecniche della v.1.2 conservate come note non vincolanti (modulo 13).
- **P8**: pacchetto di dominio «Manualistica tecnica», fino alla v.4.0 numerato P2.
- **Preventivo dei token**: stima, dichiarata prima di affrontare il prompt, dei token consumati dalle istruzioni caricate nel thread (R52); si calcola con la tabella dei pesi di `SKILL.md` o con `scripts/conta_token.py`.
- **R51**: regola sulla cartella di ingresso dei materiali, fino alla v.4.0 numerata R11.
- **R52**: regola sul preventivo dei token delle istruzioni, introdotta con la v.8.0.
- **REGISTRO-SCARTI.md**: registro dei materiali scartati dalla cartella di ingresso (R51.4).
- **Severità CRITICO / IMPORTANTE / MINORE**: classificazione a tre livelli degli errori rilevati in rilettura (R14.2).
- **Tavola dei registri**: elenco dei file di registro del progetto con la regola che li definisce (coda del modulo 03).
- **TODO-SKILL.md**: registro degli aggiornamenti di skill accantonati (R26.2).
- **VERIFICA-RETROATTIVA.md**: esito della verifica di conformità del deliverable contro lo snapshot delle regole (R13.2).
