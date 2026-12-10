<!-- Titolo: Appendice A — protocollo pre-flight D-PF-1…14. Versione: 8.5.2. Data: 10 dicembre 2026. Autori: utente (testo delle regole), assistente Claude (divisione in moduli). Hash: vedi MANIFEST.md della release. Classificazione: PUBBLICO, per pubblicazione disposta dall'utente il 4 dicembre 2026. Origine: corpus esteso v.6.4 (SHA-256 6f9019b35365400fe5d92df310602f6bfba701408de067ea71dc89232057bf13), testo riprodotto senza modifiche. -->

# APPENDICE A — PROTOCOLLO PRE-FLIGHT STRUTTURATO (D-PF-1…14)

Il protocollo pre-flight strutturato è obbligatorio all'apertura di ogni nuovo progetto immediatamente dopo la conferma di cartella Windows e diritti R/W (R1.1) e prima della redazione di `BRIEF.md` (R1.2). Il protocollo è preceduto dalla fase zero di startup (domande D-ST, R29.6), che determina tipo, complessità e livello di applicazione: la cascata che segue si applica integralmente ai livelli L2–L3, in forma contratta al livello L1, e non si applica al livello L0. Il protocollo si svolge come cascata di quattordici domande puntuali veicolate mediante `AskUserQuestion`, raccolte e riversate automaticamente nel `BRIEF.md` sezione «Pre-flight strutturato».

## Cascata canonica delle domande

1. **D-PF-1 Profilo del progetto**. Opzioni: «Manualistica tecnica», «Redazione legale», «Audit normativo», «Editoria accademica», «Documentazione interna», «Comunicazione esterna», «Change management», «Altro/personalizzato». Determina i default di registro, pubblico, citazioni.

2. **D-PF-2 Classificazione di riservatezza**. Opzioni: «PUBBLICO», «USO INTERNO», «RISERVATO», «RISERVATISSIMO». Default «USO INTERNO» se non risposto.

3. **D-PF-3 Formato finale e forma canonica**. Opzioni sui formati richiesti: «Markdown nativo», «PDF», «DOCX», «PPTX», «HTML», «EPUB», «misto». La forma canonica Markdown è sempre attivata in parallelo ai sensi di R3.7.

4. **D-PF-4 Pacchetti di dominio**. Multi-select: «P1 Appalti Pubblici», «P2 Manualistica Tecnica», «P3 Redazione Legale», «P4 Editoria Accademica», «P5 Comunicazione Esterna», «P6 Documentazione Interna Aziendale», «P7 Change Management», «Nessuno».

5. **D-PF-5 Skill verticali da pre-caricare**. Multi-select sulle skill rilevanti per il dominio dichiarato. La selezione popola `skill_attivate` di `BRIEF.md` ai sensi di R24.2.

6. **D-PF-6 Attivazione metodologie pesanti R14 ed R15**:
   - D-PF-6a: «Attivare R14 rilettura sistematica spietata?» (sì / no / condizionato a soglia di parole).
   - D-PF-6b: «Attivare R15 loop personas dialettiche?» (sì / no).
   - D-PF-6c: se R15 è attivata, «Numero di personas» (3 / 4 / 5 / 6 / 7 / personalizzato).
   - D-PF-6d: se R15 è attivata, «Pantheon di personas» — per ciascuna persona si elicitano nome simbolico, ruolo, skill, parametri, peso del parere 0,0–1,0.

7. **D-PF-7 Soglia di parole per attivazione condizionata di R14**. Numerica, default 30 000 parole.

8. **D-PF-8 Vincoli citazionali specifici**. Domanda aperta su eventuali norme citazionali di dominio (per esempio Chicago, APA, Bluebook, formato ANAC, formato Cassazione, Vancouver).

9. **D-PF-9 Cadenza di chiusura ciclo**. Opzioni: «Per release» (R12 applicata a ogni `v.x.y/`), «Per milestone», «Solo a fine progetto».

10. **D-PF-10 Modalità di autonomia operativa**. Opzioni: «Ibrida (default plan → confirm → execute)», «Autonoma», «Supervisione stretta».

11. **D-PF-11 Lingua dei deliverable**. Default italiano; opzioni: «Italiano», «Inglese», «Italiano + Inglese paralleli», «Altra lingua».

12. **D-PF-12 Override durante il progetto**. Domanda informativa: conferma che ogni modifica successiva alle scelte di pre-flight sarà registrata in `DECISIONI.md` come decisione utente Q-NN con motivazione.

13. **D-PF-13 Sistema editoriale Git + SQLite (R25)**. Opzioni: «Attiva» (R25 attivato, setup Git + SQLite in `v.0.0/`), «Non attiva», «Differita» (attivazione possibile in corso d'opera mediante decisione Q-NN). Quando attiva, l'assistente esegue il setup nei minuti successivi alla conferma del `BRIEF.md`.

14. **D-PF-14 Embedding asset (R27) e verifica OCR PDF (R28)**:
   - D-PF-14a Embedding obbligatorio degli asset grafici nel Markdown (R27): «Attivo», «Non attivo», «Esenzione per sistema di pubblicazione esterno» (specificare il sistema).
   - D-PF-14b Verifica OCR del rendering PDF (R28): «Attiva», «Non attiva», «Esenzione per pipeline certificata» (allegare `OCR-CERTIFICAZIONI.md`).
   - D-PF-14c Strumento OCR (se R28 attivo): «Tesseract OCR (default)», «Google Cloud Vision», «Microsoft Azure AI Document Intelligence», «ABBYY FineReader Engine», «Altro».
   - D-PF-14d Soglia massima di iterazioni del loop OCR: default 7.

## Registrazione e override

Le risposte sono raccolte in sezione strutturata del `BRIEF.md` intitolata «Pre-flight strutturato» con i campi numerati D-PF-1 → D-PF-14. La sezione è immutabile dopo conferma del `BRIEF.md` salvo override registrato in `DECISIONI.md` ai sensi di R1.4. Modifiche successive sono ammesse mediante decisione utente Q-NN con identificativo, data, campo D-PF-n modificato, valore nuovo, motivazione. L'override genera annotazione in `CHANGELOG.md` della release in corso e, se interessa pacchetti di dominio, metodologie pesanti, attivazione/disattivazione di R25, R27 o R28, possibile aggiornamento dello snapshot `REGOLE-PERMANENTI.md` ai sensi di R13.6 e setup/teardown delle rispettive procedure.

---
