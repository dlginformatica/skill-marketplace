# Fase 3 — Raccolta dati della stazione appaltante e verifica qualificazione

**Quando leggere questo file:** all'ingresso in Fase 3, prima di chiedere i dati dell'ente.

**Obiettivo**: Raccogliere i dati identificativi della stazione appaltante e verificare la sua qualificazione ai sensi del D.Lgs. 36/2023 e della delibera ANAC n. 334 del 30 luglio 2025 (regolamento qualificazione stazioni appaltanti).

**Procedura**:

1. Claude chiede all'utente:

**Dati identificativi**
- Denominazione ufficiale completa
- Natura giuridica (amministrazione centrale, ente locale, organismo di diritto pubblico, ente pubblico economico, società in house, azienda sanitaria)
- Codice fiscale / Partita IVA
- Indirizzo, PEC, e-mail, telefono
- Codice IPA (indice delle pubbliche amministrazioni)
- Sito istituzionale e URL sezione "Amministrazione trasparente"

**Qualificazione**
- Numero di iscrizione AUSA (Anagrafe Unica delle Stazioni Appaltanti)
- Livello di qualificazione attuale per l'area di affidamento (L1/L2/L3 o SF1/SF2/SF3 o SIA1/SIA2/SIA3)
- Validità della qualificazione (data di rilascio e scadenza)

**Figure apicali**
- Nominativo e recapiti del RUP
- Eventuali Responsabili di fase (programmazione, progettazione, affidamento, esecuzione) con deleghe formalizzate
- Dirigente competente per l'approvazione della determina a contrarre

**Piattaforma**
- Nome della PAD utilizzata
- Attestazione di certificazione ANAC della PAD (link al provvedimento)
- Eventuale centrale di committenza o soggetto aggregatore utilizzato

2. Claude verifica la **coerenza tra livello di qualificazione e importo dell'affidamento**:

| Area | Livello | Importo massimo (quadro post-correttivo) |
|------|---------|------------------------------------------|
| Servizi e forniture | SF3 | fino a 750.000 € |
| Servizi e forniture | SF2 | fino a 5.000.000 € |
| Servizi e forniture | SF1 | senza limiti di importo |
| Lavori | L3 | fino a 1.000.000 € |
| Lavori | L2 | fino a 5.000.000 € |
| Lavori | L1 | senza limiti di importo |

> **AVVERTENZA [FONTE DA VERIFICARE in sessione]**: livelli e soglie sono stati ridefiniti dal D.Lgs. 209/2024 e dalle delibere ANAC n. 236 del 3 giugno 2025 e n. 334 del 30 luglio 2025. Prima di applicare la tabella, Claude verifica il quadro vigente su anticorruzione.it (sezione Qualificazione stazioni appaltanti) e sull'Allegato II.4 al Codice come modificato. In caso di discordanza prevale la fonte ufficiale.

3. **CHECKPOINT 3** (bloccante):
   - Se la qualificazione è adeguata → procedi a FASE 4
   - Se la qualificazione è insufficiente → Claude NON può procedere con la redazione. Propone due alternative:
     a) Ricorso a centrale di committenza o soggetto aggregatore qualificato
     b) Convenzione con una stazione appaltante qualificata
   - Registra la scelta dell'utente e le modalità di gestione

**Output della Fase 3**: scheda anagrafica della stazione appaltante + verifica di qualificazione.

---
