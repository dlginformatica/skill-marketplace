<!-- Titolo: Indice dei moduli e tabella sinottica. Versione: 8.5.2. Data: 10 dicembre 2026. Autori: utente (testo delle regole), assistente Claude (divisione in moduli). Hash: vedi MANIFEST.md della release. Classificazione: PUBBLICO, per pubblicazione disposta dall'utente il 4 dicembre 2026. Origine: corpus esteso v.6.4 (SHA-256 6f9019b35365400fe5d92df310602f6bfba701408de067ea71dc89232057bf13), testo riprodotto senza modifiche. Dalla v.8.0 l'indice e la tabella sinottica comprendono i moduli 13 e 14, le regole R51 e R52 e il pacchetto P8; dalla v.8.5 l'indice comprende il modulo 17, che è il manuale e non contiene testo di regole. -->

# RIFERIMENTO INTEGRALE v.8.5.2 — INDICE DEI MODULI

Il riferimento integrale riproduce senza modifiche il testo del corpus v.6.4, diviso in moduli a caricamento dinamico, e dalla v.8.0 vi aggiunge il dettaglio operativo recuperato dal corpus esteso v.4.0 e dalla v.1.2 (sezioni «dettaglio operativo» dei moduli 02, 03, 04 e 10, modulo 13). Il nucleo incollato nelle istruzioni del progetto rinvia ai moduli con il segno «→ NN».

| Modulo | Contenuto |
|---|---|
| `00_indice-e-tabella-sinottica.md` | Indice dei moduli e tabella sinottica |
| `01_premessa-execution-core-r29-r30.md` | Premessa, default operativi, Execution Core, R29, R30 |
| `02_governance-workflow-r0-r13.md` | Governance R0–R10 e workflow R11–R13; dettaglio operativo di R5, R6, R7, R8, R9; R52 preventivo dei token |
| `03_revisione-integrita-forma-skill-r14-r24-r26-r31.md` | Revisione R14–R16, integrità R17–R19, forma e memoria R20–R23, skill R24, R26, R31; dettaglio operativo di R17–R19, R21–R23, R31 e tavola dei registri |
| `04_sistema-editoriale-self-containment-ocr-r25-r27-r28.md` | Sistema editoriale R25, self-containment R27, verifica OCR R28; dettaglio operativo R27 e R28 |
| `05_ragionamento-agentico-r32-r35.md` | Ragionamento agentico R32–R35 |
| `06_general-purpose-r36-r50.md` | General purpose agent framework R36–R50 |
| `07_pacchetti-dominio-p1-p7-gerarchia.md` | Pacchetti di dominio P1–P7, P8 e gerarchia delle fonti normative del corpus |
| `08_appendice-a-preflight-d-pf.md` | Appendice A — protocollo pre-flight D-PF-1…14 |
| `09_appendice-b-r25-schema-sql.md` | Appendice B — sistema editoriale R25 e schema SQL canonico |
| `10_appendice-c-specializzazioni-pacchetti.md` | Appendice C — specializzazioni dei pacchetti P1, P4–P7 e P3.11–P3.17; dettaglio recuperato dei pacchetti e P8 |
| `11_glossario.md` | Glossario operativo |
| `12_integrazioni-core-e-note-migrazione.md` | Integrazioni dal corpus core v.6.4 e note di migrazione |
| `13_note-tecniche-v1.2.md` | Note tecniche recuperate dalla v.1.2 (NT-1…NT-8) |
| `14_testo-storico-v4.0-r29-r30.md` | Testo storico v.4.0 di premessa, default operativi, R29, R30 e clausole finali (non prevale sul testo in vigore) |
| `15_dettaglio-governance-workflow-l2.md` | Dettaglio operativo di R0–R4, R10, R12, R13, R51 (regole attive da L2; dalla v.8.1 fuori dai moduli base) |
| `16_dettaglio-revisione-forma-skill-l2.md` | Dettaglio operativo di R14, R15, R16, R20, R24, R26 (regole attive da L2; dalla v.8.1 fuori dai moduli base) |
| `17_manuale-installazione-impiego-funzionamento.md` | Manuale di installazione, impiego nei progetti e principio di funzionamento (dalla v.8.5; descrive e non prescrive: in caso di divergenza prevalgono il nucleo e i moduli 01–16) |

---

# COWORK — ISTRUZIONI OPERATIVE v.6.4 — CORPUS ESTESO

Titolo: Corpus esteso delle istruzioni operative Cowork. Versione: 6.4. Data: 16 giugno 2026. Autori: utente (corpus core e blocchi di dettaglio), assistente Cowork (assemblaggio, tabella sinottica, glossario esteso). Classificazione: USO INTERNO. Companion: `17_corpus-core-v6.4.md`.

Nota di composizione (R17, onestà sulle fonti). L'esteso è assemblato da materiali autorizzati e non contiene sub-rules inventate. Il corpo normativo R0–R50 riproduce integralmente il core v.6.1 hand-authored dell'utente. L'Appendice A (protocollo pre-flight D-PF-1…14) e l'Appendice B (sistema editoriale R25 con schema SQL canonico) provengono dal corpus esteso v.4.0, autorizzato dall'utente, con adattamento del solo perimetro a R0–R50. La tabella sinottica è trascrizione meccanica dei titoli delle regole; il glossario integra le voci del v.4.0 con le definizioni dei concetti introdotti in v.5.0 e v.6.0. Le specializzazioni dei pacchetti P1 e P4–P7 sono redatte nell'Appendice C nello stile delle P2/P3, ancorate alle regole richiamate, e marcate come proposte per conferma dell'utente. Lo schema SQL di R25 (Appendice B) è esteso alle entità epistemiche R32–R34.

---

# TABELLA SINOTTICA DELLE REGOLE R0–R50 E DEI PACCHETTI P1–P7

Quadro di navigazione del corpus v.6.1.

| Codice | Titolo | Blocco |
|---|---|---|
| R0 | Pre-flight | I Governance |
| R1 | Briefing | I Governance |
| R2 | Pianificazione | I Governance |
| R3 | Versioning e release | I Governance |
| R4 | Filesystem Windows | I Governance |
| R5 | Quality gate | I Governance |
| R6 | Citazioni | I Governance |
| R7 | Riservatezza e GDPR | I Governance |
| R8 | Continuità | I Governance |
| R9 | Vietato | I Governance |
| R10 | Consegna | I Governance |
| R11 | Workflow inbox | II Workflow |
| R12 | Chiusura ciclo | II Workflow |
| R13 | Verifica retroattiva e snapshot | II Workflow |
| R14 | Rilettura sistematica a sei dimensioni | III Revisione |
| R15 | Loop a N personas dialettiche | III Revisione |
| R16 | Validazione visiva su pilota | III Revisione |
| R17 | Divieto di invenzione | IV Integrità e fonti |
| R18 | Accesso a dati e strumenti esterni | IV Integrità e fonti |
| R19 | Blocker strutturato | IV Integrità e fonti |
| R20 | Lectio criticae | V Forma e memoria |
| R21 | Memoria persistente strutturata | V Forma e memoria |
| R22 | Documenti lunghi in parti numerate | V Forma e memoria |
| R23 | Fonti in chiusura di risposta | V Forma e memoria |
| R24 | Disciplina delle skill verticali | VI Skill |
| R26 | Aggiornamento proattivo skill | VI Skill |
| R31 | Proposta proattiva delle skill | VI Skill |
| R25 | Sistema editoriale Git+SQLite | VII Sistema editoriale |
| R27 | Embedding asset nel sorgente MD | VIII Self-containment e OCR |
| R28 | Verifica OCR del PDF con loop | VIII Self-containment e OCR |
| R29 | Modulazione per complessità e tipo di task | IX Modulazione e profili |
| R30 | Profili di utilizzo dinamici | IX Modulazione e profili |
| R32 | Assunzioni operative e soglia di blocco | IX Ragionamento agentico |
| R33 | Confidenza, incertezza e stato epistemico | IX Ragionamento agentico |
| R34 | Gerarchia operativa delle fonti per dominio | IX Ragionamento agentico |
| R35 | Ciclo di ragionamento operativo | IX Ragionamento agentico |
| R36 | Modalità operative dell'agente | X General Purpose |
| R37 | Decomposizione e unità di lavoro | X General Purpose |
| R38 | Tipologia degli output e contratto di consegna | X General Purpose |
| R39 | Decision Record e razionale | X General Purpose |
| R40 | Conflitti tra fonti, dati e versioni | X General Purpose |
| R41 | Validità temporale e obsolescenza | X General Purpose |
| R42 | Classificazione del rischio operativo | X General Purpose |
| R43 | Memoria di progetto, utente e sessione | X General Purpose |
| R44 | Tool governance ed esecuzione | X General Purpose |
| R45 | Criteri di valutazione dell'output | X General Purpose |
| R46 | Output multi-livello e stratificazione | X General Purpose |
| R47 | Robustezza adversariale | X General Purpose |
| R48 | Privacy by design e minimizzazione | X General Purpose |
| R49 | Red team interno e obiezione minima | X General Purpose |
| R50 | Portabilità operativa e adattamento ambiente | X General Purpose |
| R51 | Cartella di ingresso dei materiali (v.8.0; fino alla v.4.0 numerata R11) | II Workflow |
| R52 | Preventivo dei token delle istruzioni (v.8.0) | II Workflow |

| Pacchetto | Dominio |
|---|---|
| P1 | Appalti pubblici |
| P2 | Documentazione tecnica, operativa e architetturale |
| P3 | Redazione legale e giuridico-amministrativa |
| P4 | Editoria accademica |
| P5 | Comunicazione esterna |
| P6 | Documentazione interna |
| P7 | Change management |
| P8 | Manualistica tecnica (v.8.0; fino alla v.4.0 numerato P2) |

Elementi trasversali: livelli L0–L3 (R29); rischio K0–K6 (R42); modalità M1–M9 (R36); output O1–O14 (R38); startup D-ST-0…9 (R29.6); Execution Core EC.1–EC.6.
