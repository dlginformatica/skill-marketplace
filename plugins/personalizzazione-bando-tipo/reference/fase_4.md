# Fase 4 — Definizione dell'oggetto e analisi del fabbisogno

**Quando leggere questo file:** all'ingresso in Fase 4, prima di definire oggetto, CPV e importo a base di gara.

**Obiettivo**: Definire in modo analitico l'oggetto dell'affidamento, il fabbisogno sottostante e i risultati attesi.

**Procedura**:

1. Claude chiede all'utente:

**Oggetto dell'affidamento**
- Descrizione sintetica e descrizione analitica
- Codici CPV principale e secondari (con tabella delle prestazioni)
- Codici ATECO di riferimento
- Qualificazione delle prestazioni come principali (P) o secondarie (S)
- CUP (Codice Unico di Progetto)

**Importi**
- Importo a base di gara (A) al netto di IVA
- Costi della sicurezza da interferenze non soggetti a ribasso (B)
- Importo complessivo (A+B)
- Costi della manodopera stimati (per servizi non intellettuali)
- Metodologia di calcolo della base d'asta (tabella ministeriale, tariffario, preventivi di mercato, benchmark, prezziario regionale)

**CCNL applicabile**
- Codice alfanumerico del CCNL (Allegato I.01 del Codice)
- Per appalti con prestazioni scorporabili ≥ 30%: CCNL per prestazione prevalente e per scorporabili

**Durata**
- Durata del contratto
- Eventuali opzioni di proroga (durata massima, importo stimato)
- Eventuali ripetizioni di servizi analoghi ex art. 76 co. 6 (durata, importo)

**Fabbisogno**
- Descrizione del fabbisogno che giustifica l'affidamento
- Obiettivi strategici perseguiti
- Risultati attesi (qualitativi e quantitativi)
- Impatto atteso sull'organizzazione
- Eventuali benchmark di riferimento

**Finanziamento**
- Fonte di finanziamento (risorse proprie, mutui, PNRR, PNC, fondi europei FESR/FSE+, altri)
- Copertura finanziaria (capitolo di bilancio, provvedimento di approvazione)
- Vincoli di destinazione
- Eventuali cofinanziamenti

**CAM (Criteri Ambientali Minimi)**
- Esistenza di un decreto CAM applicabile (verifica su https://gpp.mase.gov.it/CAM-vigenti)
- Se sì: estremi del decreto, specifiche tecniche e clausole contrattuali da recepire
- Se sì: eventuali criteri premianti nell'offerta tecnica

**Suddivisione in lotti**
- L'affidamento è suddiviso in lotti? (Sì/No)
- Se sì: numero di lotti, criteri di suddivisione (qualitativi/quantitativi/geografici/funzionali), CIG per ciascun lotto
- Se no: motivazione della mancata suddivisione (obbligatoria ex art. 58 del Codice)
- Eventuali limitazioni (numero massimo di lotti aggiudicabili, numero massimo partecipabili, associazione di lotti)

2. **CHECKPOINT 4** (bloccante) — CHECKLIST DI COMPLETEZZA:
   - [ ] Oggetto descritto analiticamente con CPV e ATECO
   - [ ] Importo a base di gara calcolato e motivato
   - [ ] Costi della manodopera esplicitati (o motivata l'esclusione)
   - [ ] CCNL identificato con codice Allegato I.01
   - [ ] Durata e opzioni definite
   - [ ] Fabbisogno analiticamente documentato
   - [ ] Finanziamento coperto
   - [ ] CAM verificati e applicati (se esistenti)
   - [ ] Decisione su lotti motivata

Se una o più voci risultano incomplete, Claude chiede all'utente di integrare prima di procedere.

**Output della Fase 4**: scheda analitica dell'oggetto + prospetto economico.

---
