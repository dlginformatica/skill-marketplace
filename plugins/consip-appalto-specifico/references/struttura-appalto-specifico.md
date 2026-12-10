# Struttura Dettagliata dell'Appalto Specifico
IDENTITÀ: consip-appalto-specifico v1.5.0 — codice 4134E5 — gate 2026-12-07

## Scopo

Questo template definisce la struttura completa del documento di Appalto Specifico da redigere come output finale del processo. Il documento deve essere conforme alla Convenzione CONSIP di riferimento, rispettare la normativa vigente (D.Lgs. 36/2023 e ss.mm.ii.), e incorporare tutti i desiderata fattibili dell'Amministrazione.

---

## Note sulla Redazione

### Linguaggio e Stile
- Utilizzare il linguaggio giuridico-amministrativo proprio degli atti della PA italiana
- Mantenere coerenza terminologica con il capitolato della convenzione
- Evitare ambiguità: ogni clausola deve avere un'unica interpretazione possibile
- Utilizzare il condizionale ("il Fornitore dovrà...") per gli obblighi futuri
- Utilizzare il presente indicativo per i fatti e le condizioni attuali
- Numerare tutti gli articoli e i commi per facilitare i riferimenti

### Riferimenti Normativi Standard
Includere sempre i seguenti riferimenti normativi (aggiornare secondo la normativa vigente):
- D.Lgs. 36/2023 (Codice dei Contratti Pubblici)
- D.Lgs. 82/2005 (Codice dell'Amministrazione Digitale - CAD)
- Regolamento UE 2016/679 (GDPR)
- D.Lgs. 196/2003 e ss.mm.ii. (Codice Privacy)
- Piano Triennale per l'Informatica nella PA (edizione vigente)
- Linee Guida AgID applicabili
- Normativa settoriale specifica dell'Amministrazione

---

## Struttura del Documento

### Frontespizio

```
[LOGO DELL'AMMINISTRAZIONE]

[DENOMINAZIONE COMPLETA DELL'AMMINISTRAZIONE]

═══════════════════════════════════════════════════════════

APPALTO SPECIFICO
nell'ambito della Convenzione CONSIP
"[Nome Convenzione]" - [Codice] - Lotto [n]

═══════════════════════════════════════════════════════════

CAPITOLATO TECNICO E CONDIZIONI PARTICOLARI DI CONTRATTO

CIG: [codice]
CUP: [codice, se applicabile]

═══════════════════════════════════════════════════════════

Responsabile Unico del Procedimento/Progetto: [Nome e Cognome]
Direttore dell'Esecuzione del Contratto: [Nome e Cognome]

Data: [data]
Versione: [versione]
```

---

### PARTE I - PREMESSE E DISPOSIZIONI GENERALI

#### Art. 1 - Premesse e Riferimenti Normativi

Contenuto:
- Richiamo alla Convenzione CONSIP stipulata tra CONSIP S.p.A. e [Aggiudicatario]
- Data di stipula della Convenzione
- Estremi della determina a contrarre dell'Amministrazione
- Riferimento alla normativa applicabile (elenco completo)
- Richiamo al D.Lgs. 36/2023 e alle disposizioni applicabili
- Riferimento al Piano Triennale ICT dell'Amministrazione (se rilevante)
- Motivazione dell'acquisto e contesto strategico

Clausola tipo: "Il presente Appalto Specifico è stipulato nell'ambito della Convenzione CONSIP denominata '[nome]', codice [codice], Lotto [n], stipulata in data [data] tra CONSIP S.p.A. e [Aggiudicatario], ai sensi dell'art. [x] del D.Lgs. 36/2023. L'Amministrazione aderisce alla suddetta Convenzione con il presente atto, che ne costituisce parte integrante e sostanziale unitamente a tutti i documenti in esso richiamati."

#### Art. 2 - Definizioni

Contenuto:
- Glossario dei termini utilizzati nel documento
- Definizioni specifiche della convenzione
- Definizioni specifiche dell'Amministrazione
- Acronimi

Includere almeno:
- "Amministrazione": [denominazione completa]
- "Fornitore": [denominazione completa aggiudicatario]
- "Convenzione": la Convenzione CONSIP [codice]
- "Contratto Esecutivo" o "Appalto Specifico": il presente documento
- "Capitolato Tecnico": il capitolato tecnico della Convenzione
- "RUP": Responsabile Unico del Procedimento/Progetto
- "DEC": Direttore dell'Esecuzione del Contratto

#### Art. 3 - Documenti Contrattuali e Ordine di Prevalenza

Contenuto:
- Elenco completo dei documenti che costituiscono il contratto
- Ordine di prevalenza in caso di contrasto

Ordine di prevalenza tipico:
1. Convenzione CONSIP (inclusi allegati)
2. Presente Appalto Specifico (inclusi allegati)
3. Capitolato Tecnico della Convenzione
4. Offerta Tecnica dell'Aggiudicatario
5. Offerta Economica dell'Aggiudicatario

---

### PARTE II - OGGETTO E AMBITO DELLA FORNITURA

#### Art. 4 - Oggetto dell'Appalto Specifico

Contenuto:
- Descrizione precisa e dettagliata dell'oggetto della fornitura
- Elenco dei servizi/prodotti richiesti (derivati dai blueprint)
- Ambito di applicazione
- Esclusioni esplicite

Per ciascun servizio/prodotto:
```
[Codice Servizio]: [Nome Servizio]
Descrizione: [descrizione dalla convenzione + personalizzazioni]
Quantità: [quantità richiesta]
Riferimento Convenzione: [articolo/paragrafo del capitolato]
Blueprint: BP-[nnn]
```

#### Art. 5 - Contesto dell'Amministrazione

Contenuto:
- Descrizione dell'Amministrazione e della sua missione istituzionale
- Struttura organizzativa rilevante
- Sistemi informativi esistenti
- Infrastruttura tecnologica di riferimento
- Sedi interessate dalla fornitura
- Numero di utenti / postazioni / unità

#### Art. 6 - Requisiti Specifici

Contenuto:
- Requisiti funzionali specifici dell'Amministrazione
- Requisiti tecnici specifici
- Requisiti di integrazione con sistemi esistenti
- Requisiti di compatibilità
- Requisiti prestazionali

Per ciascun requisito:
```
REQ-[nnn]: [Titolo]
Tipo: [funzionale / tecnico / prestazionale / integrazione]
Descrizione: [descrizione dettagliata]
Priorità: [obbligatorio / desiderato]
Desideratum: DES-[nnn]
Verifica: [criterio di accettazione]
```

---

### PARTE III - MODALITÀ DI EROGAZIONE

#### Art. 7 - Piano di Implementazione

Contenuto:
- Fasi dell'implementazione
- Cronoprogramma dettagliato
- Milestones e deliverable
- Criteri di accettazione per ciascuna fase
- Dipendenze e vincoli temporali
- Attività a carico dell'Amministrazione
- Attività a carico del Fornitore

#### Art. 8 - Consegna e Installazione (se applicabile)

Contenuto:
- Sedi di consegna/installazione
- Modalità di consegna
- Condizioni di accettazione
- Procedure di collaudo
- Documentazione richiesta

#### Art. 9 - Avvio del Servizio

Contenuto:
- Condizioni di avvio del servizio
- Periodo di affiancamento/presa in carico
- Criteri di superamento del periodo di prova
- Procedure di escalation in fase di avvio

#### Art. 10 - Migrazione (se applicabile)

Contenuto:
- Piano di migrazione dal sistema precedente
- Responsabilità del Fornitore entrante
- Responsabilità del Fornitore uscente (se applicabile)
- Responsabilità dell'Amministrazione
- Garanzie di integrità dei dati
- Periodo di coesistenza
- Criteri di completamento della migrazione

#### Art. 11 - Formazione

Contenuto:
- Piano di formazione
- Numero di partecipanti per tipologia
- Contenuti formativi
- Modalità (aula, e-learning, on-the-job)
- Calendario
- Materiale didattico
- Certificazione

---

### PARTE IV - LIVELLI DI SERVIZIO

#### Art. 12 - Service Level Agreement

Contenuto:
- Tabella completa degli SLA applicabili
- SLA della convenzione (minimi inderogabili)
- SLA personalizzati dall'Amministrazione
- Metriche e metodi di misurazione
- Periodi di misurazione
- Procedure di monitoraggio

#### Art. 13 - Penali

Contenuto:
- Tabella delle penali associata agli SLA
- Modalità di calcolo delle penali
- Procedura di contestazione
- Tetto massimo delle penali
- Relazione tra penali e risoluzione

#### Art. 14 - Rendicontazione e Reportistica

Contenuto:
- Report periodici richiesti (contenuto, formato, frequenza)
- Strumenti di monitoraggio
- Dashboard e indicatori
- Riunioni di stato avanzamento (frequenza, partecipanti, agenda tipo)
- Procedure di approvazione dei report

---

### PARTE V - ORGANIZZAZIONE E GOVERNANCE

#### Art. 15 - Struttura Organizzativa del Fornitore

Contenuto:
- Figure professionali richieste
- Requisiti minimi delle figure professionali
- Team dedicato vs condiviso
- Sostituzione del personale
- Sede operativa del team

#### Art. 16 - Governance del Contratto

Contenuto:
- Comitato di Direzione/Guida (composizione, ruolo, frequenza)
- Referenti dell'Amministrazione (RUP, DEC, referente tecnico)
- Referenti del Fornitore (responsabile del servizio, PM)
- Procedure di comunicazione
- Procedure di escalation
- Gestione delle variazioni contrattuali

---

### PARTE VI - DISPOSIZIONI ECONOMICHE

#### Art. 17 - Corrispettivi

Contenuto:
- Quadro economico dettagliato per voce
- Riferimento al listino della convenzione
- Modalità di calcolo dei corrispettivi
- Importo complessivo del contratto (IVA esclusa e IVA inclusa)

Tabella tipo:
| # | Descrizione | Rif. Listino | Quantità | UdM | Prezzo Unit. | Importo |
|---|-------------|-------------|----------|-----|-------------|---------|
| 1 | [servizio] | [codice] | [n] | [udm] | € [prezzo] | € [totale] |
| | **TOTALE IVA ESCLUSA** | | | | | **€ [totale]** |
| | IVA 22% | | | | | € [iva] |
| | **TOTALE IVA INCLUSA** | | | | | **€ [totale]** |

#### Art. 18 - Fatturazione e Pagamenti

Contenuto:
- Modalità di fatturazione (fatturazione elettronica tramite SDI)
- Cadenza di fatturazione
- Documenti a supporto della fattura
- Termini di pagamento (D.Lgs. 231/2002)
- Codice Univoco Ufficio per fatturazione elettronica
- CIG da indicare in fattura
- Tracciabilità dei flussi finanziari (L. 136/2010)

---

### PARTE VII - DURATA E CLAUSOLE FINALI

#### Art. 19 - Durata del Contratto

Contenuto:
- Durata del contratto esecutivo
- Decorrenza
- Opzioni di rinnovo (se previste dalla convenzione)
- Opzioni di proroga tecnica
- Clausole di uscita anticipata

#### Art. 20 - Garanzia Definitiva

Contenuto:
- Importo della garanzia (percentuale sull'importo contrattuale)
- Forma della garanzia (fideiussione bancaria/assicurativa)
- Durata
- Condizioni di svincolo
- Riferimento all'art. 117 D.Lgs. 36/2023

#### Art. 21 - Recesso e Risoluzione

Contenuto:
- Cause di recesso dell'Amministrazione
- Cause di risoluzione di diritto
- Cause di risoluzione per inadempimento
- Procedura di contestazione
- Effetti del recesso/risoluzione
- Clausola risolutiva espressa

#### Art. 22 - Riservatezza e Trattamento Dati Personali

Contenuto:
- Obblighi di riservatezza
- NDA
- Designazione del Fornitore come Responsabile del Trattamento (art. 28 GDPR)
- Categorie di dati trattati
- Finalità del trattamento
- Misure di sicurezza richieste
- Procedura per data breach
- Sub-responsabili
- Trasferimento dati extra-UE (se applicabile)
- DPIA (se necessaria)
- Allegare o richiamare l'Accordo sul Trattamento dei Dati (DPA)

#### Art. 23 - Proprietà Intellettuale

Contenuto:
- Proprietà dei deliverable prodotti
- Licenze d'uso
- Proprietà del codice sorgente (se applicabile)
- Diritti di accesso ai dati dell'Amministrazione
- Clausole di escrow (se applicabili)

#### Art. 24 - Subappalto

Contenuto:
- Limiti al subappalto (conformi alla convenzione e alla normativa)
- Procedure di autorizzazione
- Responsabilità del Fornitore principale
- Obblighi del subappaltatore

#### Art. 25 - Clausola di Benchmarking (se applicabile)

Contenuto:
- Diritto dell'Amministrazione al benchmarking periodico
- Modalità e frequenza
- Conseguenze in caso di disallineamento

#### Art. 26 - Disposizioni Finali

Contenuto:
- Comunicazioni tra le parti (modalità, indirizzi PEC)
- Spese contrattuali
- Registrazione del contratto
- Foro competente
- Clausola di rinvio alla normativa vigente
- Codice di comportamento dei dipendenti pubblici

---

### ALLEGATI

#### Allegato A - Dettaglio Tecnico della Fornitura
Descrizione tecnica dettagliata di tutti i servizi/prodotti richiesti, con configurazioni, specifiche e requisiti. Questo allegato incorpora il contenuto dei Blueprint di Integrazione.

#### Allegato B - Listino Prezzi Applicabile
Estratto del listino della convenzione limitato alle voci applicabili all'appalto specifico, con quantità e importi.

#### Allegato C - Piano di Implementazione Dettagliato
Cronoprogramma di dettaglio, GANTT, milestones, deliverable, criteri di accettazione. Incorpora i piani di implementazione dei singoli blueprint.

#### Allegato D - Matrice SLA e Penali
Tabella completa degli SLA con soglie, metodi di misurazione, penali associate, frequenza di rendicontazione.

#### Allegato E - Modello di Rendicontazione
Template dei report periodici che il Fornitore deve produrre.

#### Allegato F - Accordo sul Trattamento dei Dati (DPA)
Documento conforme all'art. 28 GDPR che disciplina il trattamento dei dati personali.

#### Allegato G - Piano di Migrazione (se applicabile)
Dettaglio del piano di migrazione dal sistema precedente.

---

## Checklist di Qualità del Documento

Prima di finalizzare il documento, verificare:

### Completezza
- [ ] Tutte le sezioni sono compilate
- [ ] Tutti i desiderata fattibili sono tracciabili nel documento
- [ ] Tutti gli allegati sono presenti o richiamati
- [ ] I riferimenti normativi sono completi e aggiornati
- [ ] CIG e CUP sono inseriti

### Conformità alla Convenzione
- [ ] L'oggetto è conforme al catalogo della convenzione
- [ ] I prezzi corrispondono al listino
- [ ] Gli SLA rispettano i minimi della convenzione
- [ ] Le clausole non contraddicono la convenzione
- [ ] La durata è nei limiti previsti

### Qualità Giuridica
- [ ] Il linguaggio è non ambiguo
- [ ] I diritti e gli obblighi sono chiaramente definiti
- [ ] Le clausole di penale sono proporzionate e applicabili
- [ ] La disciplina della privacy è conforme al GDPR
- [ ] Le clausole di recesso/risoluzione sono equilibrate

### Qualità Tecnica
- [ ] Le specifiche tecniche sono precise e verificabili
- [ ] I criteri di accettazione sono misurabili
- [ ] Le integrazioni sono dettagliate
- [ ] Il piano di implementazione è realistico

### Coerenza Interna
- [ ] Non ci sono contraddizioni tra le sezioni
- [ ] La terminologia è coerente in tutto il documento
- [ ] I riferimenti incrociati sono corretti
- [ ] Gli importi sono coerenti tra corpo e allegati
