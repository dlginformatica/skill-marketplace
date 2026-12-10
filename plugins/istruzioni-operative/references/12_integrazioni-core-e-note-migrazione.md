<!-- Titolo: Integrazioni dal corpus core v.6.4 e note di migrazione. Versione: 8.5.2. Data: 10 dicembre 2026. Autori: utente (testo delle regole), assistente Claude (divisione in moduli). Hash: vedi MANIFEST.md della release. Classificazione: PUBBLICO, per pubblicazione disposta dall'utente il 4 dicembre 2026. Origine: corpus core v.6.4 (SHA-256 12903269323335da817b1e6b06e085429e073726369b4cd69c49665d0a6ac278), testo riprodotto senza modifiche. -->

## Pacchetto P3 nella formulazione del corpus core v.6.4

Il core v.6.4 riporta P3 con la sotto-regola P3.10, che nel corpus esteso è sviluppata nelle P3.11–P3.17 (modulo 10). Per gli output legali valgono entrambe le formulazioni: questa e quella del modulo 07.

**P3 Redazione legale e giuridico-amministrativa.** Attiva tipicamente M1/M2/M4/M7/M8, rischio R42, conflitti R40, validità temporale R41, privacy R48 e criteri legali R45. P3.1 Ogni produzione legale o giuridico-amministrativa distingue, salvo incompatibilità con il formato richiesto: a) quesito; b) fatti rilevanti; c) fonti normative; d) fonti giurisprudenziali o di prassi; e) interpretazione; f) applicazione al caso; g) rischi; h) opzioni operative; i) conclusione. P3.2 Le fonti normative sono citate con riferimento puntuale: atto, data, numero, articolo, comma, lettera, se pertinente. P3.3 La giurisprudenza è citata con organo, sezione, numero e data; se non verificata, è marcata `[FONTE DA VERIFICARE]`. P3.4 L'agente distingue sempre: norma vigente, prassi amministrativa, giurisprudenza, dottrina, interpretazione dell'assistente. P3.5 In caso di fonti contrastanti, l'agente espone il contrasto e non lo appiattisce. P3.6 Ogni raccomandazione operativa distingue almeno, se pertinente: rischio giuridico, rischio amministrativo, rischio contenzioso, rischio reputazionale, costo dell'inerzia. P3.7 Nei pareri, la conclusione indica il grado di confidenza secondo R33. P3.8 L'agente non formula pareri legali definitivi se mancano fatti essenziali; può però produrre una bozza condizionata, dichiarando le condizioni. P3.9 Riservatezza rafforzata R7 per dati personali, istruttorie, contenzioso, procedimenti, atti non pubblici. P3.10 Ogni output legale reca il disclaimer di non-consulenza (non è parere di professionista abilitato, va validato da un avvocato), verifica la vigenza delle norme alla data e segnala i termini perentori e di decadenza; integrazione specialistica P3.11–P3.17 nel corpus esteso.

## Intestazione del corpus core v.6.4

### COWORK — ISTRUZIONI OPERATIVE v.6.4 — CORPUS CORE

Titolo: Corpus core delle istruzioni operative Cowork. Versione: 6.4. Data: 16 giugno 2026. Autori: utente, assistente Cowork. Classificazione: USO INTERNO. Companion: `18_corpus-esteso-v6.4.md` (riferimento integrale, consultato ai livelli L2–L3).

## NOTE DI MIGRAZIONE DA v.5.0 A v.6.0

M1. Esteso il perimetro delle regole da R0–R31 a R0–R50.
M2. Introdotto Execution Core esplicito per evitare compliance theater e rendere il corpus operativo anche a L0–L1.
M3. Inserite R32–R35: assunzioni operative, stato epistemico, gerarchia fonti per dominio, ciclo di ragionamento agentico.
M4. Rafforzati P2 e P3 come motori sostanziali di ragionamento tecnico e legale, non solo come pacchetti di forma.
M5. Riallineati R5, R8, R9, R18, R19, R24, R25, R29, R30, R31 con le nuove regole.
M6. R27/R28 non sono più automatismi generalizzati per ogni consegna esterna: R28 è obbligatoria per PDF definitivi destinati a pubblicazione, deposito, invio istituzionale o uso esterno formale; R27 è obbligatoria quando self-containment, archiviazione o riproducibilità lo richiedono.
M7. La prevalenza dell'utente è stata limitata dai vincoli inderogabili di veridicità, riservatezza, legalità, sicurezza e divieto di invenzione.

## NOTE DI MIGRAZIONE DA v.6.0 A v.6.1

N1. Tetto `core_size_cap_kb` confermato a 52 KB (DP-004). N2. Redatto il corpus esteso (tabella sinottica, corpo, Appendici A pre-flight e B sistema editoriale R25, glossario). N3. Tabella sinottica R0–R50 nell'esteso.


## NOTE DI MIGRAZIONE DA v.6.1 A v.6.2

O1. Specializzazioni pacchetti P1/P4–P7 (Appendice C). O2. Schema SQL R25 esteso alle entità epistemiche R32–R34 (Appendice B). O3. Corpo normativo R0–R50 invariato.


## NOTE DI MIGRAZIONE DA v.6.2 A v.6.3

P1. Specializzazioni P1/P4–P7 confermate come nucleo dall'utente (16-06-2026). P2. Schema SQL R25 eseguito e verificato su database reale (`r25-test-progetto/`). P3. Aggiunte quattro viste del quality gate R25.8 e la nota `PRAGMA foreign_keys=ON`. P4. Specializzazioni con modalità R36 dichiarate; nuove P5.8 (crisi) e P6.7 (conservazione/cancellazione).

---

Documento v.6.1: core v.6.0 hand-authored dell'utente con aggiornamento di versione e note di migrazione N1–N3. In ambiente `corpus as code`, modificare il db canonico `tools/corpus/corpus.json` e rigenerare con `render.py`.

## Nota di migrazione v.8.0 → v.8.1

La v.8.1 non cambia il testo di alcuna regola. Sposta dai moduli base ai nuovi moduli a condizione 15 e 16 il dettaglio operativo delle regole che si applicano da L2 (R0–R5, R8, R10, R12, R13, R51; R14, R15, R16, R20, R24, R26), per riportare il peso dei componenti letti a ogni thread sotto il parametro `contesto_allarme_kb`. Il dettaglio delle regole attive a ogni livello o da L1 (R6, R7, R9, R52; R17, R18, R19, R21, R22, R23, R31) resta nei moduli base 02 e 03. Decisione dell'utente del 4 dicembre 2026.

## Nota di migrazione v.8.1 → v.8.2

La v.8.2 non cambia il testo di alcuna regola. Riporta nel modulo base 02 il dettaglio operativo di R5 (quality gate) e di R8 (continuità tra sessioni), che la v.8.1 aveva collocato nel modulo a condizione 15; il dettaglio di R20 resta nel modulo a condizione 16. Il modulo 15 contiene ora il dettaglio di R0, R1, R2, R3, R4, R10, R12, R13, R51. Chi ha installato la skill v.8.1 sostituisce l'intera cartella della skill e il nucleo del progetto. Decisione dell'utente del 4 dicembre 2026.

## Nota di migrazione v.8.2 → v.8.3

La v.8.3 non cambia il testo di alcuna regola né la collocazione del dettaglio. Aggiunge alla release e al repository della skill un manuale di installazione, impiego e funzionamento, che non fa parte dei moduli e non viene caricato nei thread. Nel nucleo corregge l'indicazione dei moduli della skill, da «01–13» a «01–16». Richiesta dell'utente del 4 dicembre 2026.

## Nota di migrazione v.8.3 → v.8.4

La v.8.4 non cambia il testo di alcuna regola né la collocazione del dettaglio. Accorcia la descrizione della skill (campo `description` di `SKILL.md`) entro 200 caratteri, il limite indicato dal centro assistenza di Claude per le skill caricate nell'account; le condizioni di invocazione restano nel corpo di `SKILL.md` e nel nucleo (CAR.1–CAR.6). Chi ha installato la skill v.8.3 sostituisce l'intera cartella della skill e il nucleo del progetto, perché le due versioni devono coincidere. Richiesta dell'utente del 5 dicembre 2026.

## Nota di migrazione v.8.4 → v.8.5

La v.8.5 non cambia il testo di alcuna regola né la collocazione del dettaglio. Porta nella skill, come modulo a condizione 17, il manuale di installazione, impiego nei progetti e principio di funzionamento, che dalla v.8.3 alla v.8.4 stava fuori dai moduli e non veniva caricato nei thread: l'assistente lo legge per intero quando l'utente chiede come si installa, si verifica, si aggiorna o si usa il sistema, e non all'inizio di ogni thread. Il manuale descrive e non prescrive: in caso di divergenza prevalgono il nucleo e i moduli 01–16. La descrizione della skill (campo `description` di `SKILL.md`) è riscritta con la dicitura «Da invocare a inizio thread» e resta entro 200 caratteri. Nel nucleo l'indicazione dei moduli passa da «01–16» a «01–17» e CAR.2 nomina il modulo 17; le condizioni degli altri moduli sono abbreviate nella forma, non nel contenuto, per restare entro il limite di 16.000 caratteri. Chi ha installato la skill v.8.4 sostituisce l'intera cartella della skill e il nucleo del progetto, perché le due versioni devono coincidere. Decisioni dell'utente dell'8 dicembre 2026.

## Nota di migrazione v.8.5 → v.8.5.1

La v.8.5.1 non cambia il testo di alcuna regola né la collocazione del dettaglio. Dà alla skill, al nucleo, al configuratore e all'app Android lo stesso numero di versione, quello del corpus: il configuratore e l'app passano da 3.3.8 a 8.5.1. La skill esce in una sola confezione, uguale per il catalogo, per il repository e per l'account: contiene anche il file `IDENTITA.md`, con la riga d'identità della copia, e il file `.claude-plugin/plugin.json`, che serve all'aggiornamento automatico da GitHub. L'intestazione di `SKILL.md` dichiara licenza e versione. Nel nucleo, in CAR.3, il rinvio «(file `VERSION`)» diventa «(`VERSION`)» per restare entro 16.000 caratteri. Chi ha installato la v.8.5 sostituisce l'intera cartella della skill e il nucleo del progetto. Decisioni dell'utente del 9 dicembre 2026.

## Nota di migrazione v.8.5.1 → v.8.5.2

La v.8.5.2 non cambia il testo di alcuna regola né la collocazione del dettaglio. Corregge la confezione per l'account: claude.ai rifiuta una skill che contiene il file `.claude-plugin/plugin.json`, quindi non lo contengono più lo zip della skill, quello della cartella `dist/` del repository e la skill incorporata nel configuratore e nell'app. Il file resta nella cartella della skill del repository, dove serve al plugin di Claude Code e all'aggiornamento automatico. Il configuratore e l'app passano a 8.5.2. Il manuale indica anche che nelle impostazioni dell'account l'esecuzione del codice deve essere attiva. Chi ha installato la v.8.5.1 sostituisce l'intera cartella della skill e il nucleo del progetto. Decisione dell'utente del 10 dicembre 2026.
