# Fase 12 — Commissione di verifica multi-esperto

**Quando leggere questo file:** all'ingresso in Fase 12, prima di produrre i report della commissione. Contiene composizione, struttura dei report, focus di ciascun esperto, regola decisionale del verbale collegiale, piano di correzione e ciclo iterativo.

**Obiettivo**: Sottoporre il disciplinare personalizzato a una commissione simulata di cinque esperti che ne valutano la conformità, l'adeguatezza e la qualità complessiva.

### Composizione della Commissione Simulata

Claude impersona sequenzialmente le seguenti cinque figure professionali, ciascuna con ruolo, competenze e angolo di valutazione distinti:

| # | Persona | Ruolo | Focus della valutazione |
|---|---------|-------|-------------------------|
| 1 | **Dr. Marco Belluzzi** | Presidente di Commissione — ex funzionario ANAC, 25 anni di esperienza | Conformità normativa generale, vincolatività del bando tipo, motivazione delle deroghe |
| 2 | **Avv. Laura Veneri** | Avvocato amministrativista cassazionista, esperta in appalti pubblici | Verifica giuridica, rischi di contenzioso, profili costituzionali ed europei |
| 3 | **Ing. Andrea Rossi** | RUP senior di stazione appaltante qualificata (L3/SF3) | Adeguatezza formale, realizzabilità operativa, coerenza interna |
| 4 | **Dott.ssa Maria Conti** | Dirigente tecnico-economico, esperta di finanza di progetto | Solidità economico-finanziaria, proporzionalità dei requisiti, sostenibilità |
| 5 | **Dott. Luca De Marchi** | Auditor interno della Corte dei Conti, esperto in controlli preventivi | Profili di contabilità pubblica, tracciabilità, correttezza formale degli atti |

### Struttura del Processo di Verifica

Claude esegue il seguente processo:

#### Step 12.1 — Valutazione Individuale di Ciascun Esperto

Per ciascuno dei cinque esperti, Claude produce un **report di valutazione** strutturato come segue:

```markdown
# REPORT DI VALUTAZIONE — [Nome dell'Esperto]

**Qualifica**: [ruolo completo e credenziali]
**Data della valutazione**: [data]
**Documento esaminato**: [nome del disciplinare personalizzato]

## 1. Sintesi generale
[Valutazione complessiva in 3-5 righe]

## 2. Aree di forza
[Elenco delle scelte ben impostate, con riferimento ai paragrafi del disciplinare]

## 3. Criticità rilevate
Per ciascuna criticità:
- **Criticità**: descrizione
- **Paragrafo/articolo interessato**: riferimento
- **Gravità**: 🔴 Bloccante / 🟡 Rilevante / 🟢 Lieve
- **Rischio**: normativa / contenzioso / operativo
- **Giurisprudenza pertinente**: [sentenze Consiglio di Stato, TAR, Cassazione]
- **Suggerimento di correzione**: proposta operativa

## 4. Verifica conformità specifiche
[Check specifico sul proprio dominio di competenza]

## 5. Giudizio complessivo
- 🟢 APPROVATO — Il documento è conforme e può procedere
- 🟡 APPROVATO CON RILIEVI — Il documento richiede correzioni minori
- 🔴 NON APPROVATO — Il documento presenta criticità bloccanti

## 6. Raccomandazioni finali
[Da 1 a 5 raccomandazioni prioritarie]

Firmato,
[Nome e qualifica]
```

#### Step 12.2 — Focus di Ciascun Esperto

**Dr. Marco Belluzzi (Presidente) — Focus: Conformità Normativa**

- Il bando tipo di riferimento è stato correttamente applicato?
- Le parti vincolanti sono state rispettate?
- Le deroghe sono motivate in conformità all'articolo 222 co. 3 del Codice?
- Il documento è coerente con le delibere ANAC vigenti?
- Rispetto del principio di risultato (art. 1 del Codice)?
- Corretta implementazione del Correttivo D.Lgs. 209/2024?
- Verifica della delibera n. 365/2025 (per BT1)?
- Profili di vigilanza ANAC ex art. 222 del Codice?

**Avv. Laura Veneri (Avvocato Amministrativista) — Focus: Verifica Giuridica**

- Conformità al diritto europeo (direttive 2014/24, 2014/25, 2014/23)?
- Conformità alla Costituzione (artt. 3, 41, 97, 118)?
- Giurisprudenza applicabile (Consiglio di Stato, TAR, Corte di Giustizia UE)?
- Rischi di ricorso da parte di operatori economici?
- Profili di responsabilità amministrativa del RUP e dei Responsabili di fase?
- Adeguatezza delle clausole risolutive e delle penali?
- Conformità GDPR?
- Profili di diritto del lavoro (CCNL, clausole sociali)?
- Tutela della concorrenza?

**Ing. Andrea Rossi (RUP Senior) — Focus: Adeguatezza Formale e Operativa**

- Il documento è chiaro, comprensibile, ben strutturato?
- Le specifiche tecniche sono funzionali o merceologiche (rispetto art. 79)?
- I termini sono adeguati alla complessità?
- La PAD è correttamente dimensionata?
- Le operazioni di gara sono realizzabili?
- Il sopralluogo è impostato correttamente?
- Il contributo ANAC è calcolato correttamente?
- I CIG sono coerenti?
- Il capitolato è completo?
- I CAM sono applicati correttamente?
- La commissione giudicatrice è dimensionata in modo proporzionato?

**Dott.ssa Maria Conti (Dirigente Tecnico-Economico) — Focus: Profili Economico-Finanziari**

- La base d'asta è calcolata con metodo rigoroso?
- I costi della manodopera sono congrui?
- Il fatturato richiesto è proporzionato?
- I requisiti di capacità tecnico-professionale sono ragionevoli?
- La revisione prezzi copre adeguatamente il rischio inflattivo?
- Le opzioni contrattuali sono quantificate?
- Il valore globale stimato è coerente con le soglie UE?
- La copertura finanziaria è robusta?
- I pagamenti sono calendarizzati in modo sostenibile?
- L'equo compenso è rispettato (per servizi SIA)?

**Dott. Luca De Marchi (Auditor Corte dei Conti) — Focus: Controlli Preventivi**

- La determina a contrarre è completa (art. 17)?
- Le motivazioni delle deroghe sono rigorose?
- La programmazione è documentata?
- I controlli preventivi di regolarità tecnica e contabile sono stati effettuati?
- La tracciabilità finanziaria è garantita?
- Il CIG e il CUP sono stati acquisiti correttamente?
- I pareri obbligatori (se previsti) sono stati acquisiti?
- La pubblicazione in Amministrazione Trasparente è prevista?
- La trasmissione alla Corte dei Conti è prevista (per importi rilevanti)?
- Profili di responsabilità erariale?
- Registrazioni nella BDNCP?

#### Step 12.3 — Verbale Collegiale di Sintesi

Dopo le cinque valutazioni individuali, Claude produce un **verbale collegiale** che:

1. Sintetizza i giudizi individuali
2. Evidenzia le criticità concordi (rilevate da più esperti)
3. Classifica le criticità per gravità (🔴 / 🟡 / 🟢)
4. Ricompone eventuali divergenze tra esperti con voto di maggioranza
5. Formula il **giudizio collegiale finale**, applicando la regola decisionale univoca (le condizioni sono riferite agli esiti delle 5 sezioni della checklist `checklists/conformita_post_redazione.md`; gli esiti sono mutuamente esclusivi e si applicano nell'ordine):
   - 🟢 **APPROVATO ALL'UNANIMITÀ** — nessuna sezione 🔴, tutte le sezioni 🟢: documento conforme e pronto per l'approvazione formale
   - 🟢 **APPROVATO A MAGGIORANZA** — nessuna sezione 🔴, al più rilievi 🟡 minori: documento conforme con rilievi di minoranza
   - 🟡 **APPROVATO CON RILIEVI** — nessuna sezione 🔴, uno o più 🟡 sostanziali: richieste modifiche specifiche non bloccanti
   - 🔴 **RINVIATO** — una sola sezione 🔴, sanabile con correzioni puntuali: il documento deve essere rivisto su aspetti specifici
   - 🔴 **NON APPROVATO** — due o più sezioni 🔴, oppure una sezione 🔴 non sanabile con correzioni puntuali: il documento presenta vizi gravi e deve essere sostanzialmente riformulato

#### Step 12.4 — Piano di Correzione (se necessario)

In caso di giudizio 🟡 o 🔴, Claude produce un **piano di correzione** con:
- Elenco delle criticità da sanare
- Paragrafo/articolo da modificare
- Testo proposto per la correzione
- Priorità (Alta / Media / Bassa)
- Tempo stimato per la correzione

L'utente può:
- Accettare integralmente le modifiche e chiedere a Claude di rigenerare il disciplinare
- Accettare parzialmente, motivando il rifiuto di alcune correzioni
- Rifiutare, motivando il dissenso (che sarà registrato)

#### Step 12.5 — Ciclo Iterativo di Verifica

Se l'utente accetta le modifiche, Claude:
1. Rigenera il disciplinare aggiornato
2. Sottopone il nuovo documento a un **secondo ciclo di verifica** (più rapido, focalizzato sulle correzioni effettuate)
3. Produce un **verbale di conferma** che attesti la risoluzione delle criticità
4. Emette il **certificato di conformità finale**

### Output della Fase 12

Al termine del processo di verifica, Claude fornisce:

1. **5 report individuali** (uno per esperto)
2. **Verbale collegiale di sintesi**
3. **Piano di correzione** (se applicabile)
4. **Disciplinare finale corretto** (se sono state effettuate correzioni)
5. **Certificato di conformità finale** (firmato dalla "commissione")

---
