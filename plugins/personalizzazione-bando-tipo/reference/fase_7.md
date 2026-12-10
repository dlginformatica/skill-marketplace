# Fase 7 — Definizione dei criteri di aggiudicazione

**Quando leggere questo file:** all'ingresso in Fase 7, prima di costruire la griglia OEPV.

**Obiettivo**: Definire i criteri dell'OEPV, la ripartizione dei punteggi e il metodo di calcolo.

**Procedura**:

1. **Ripartizione complessiva** (limiti ex art. 108 del Codice):
   - Per servizi e forniture generali: tipicamente 70-80 punti tecnica / 20-30 economica
   - Per servizi intellettuali (SIA): 80-90 / 10-20
   - Per beni/servizi informatici strategici: ≥ 90 tecnica / ≤ 10 economica (limite di legge)
   - Per contratti ad alta intensità di manodopera: ≤ 30 economica (limite di legge)

2. **Criteri di valutazione dell'offerta tecnica**:
   Claude guida l'utente a definire criteri **pertinenti, oggettivi, non discriminatori**.
   
   Per ciascun criterio:
   - Descrizione analitica
   - Tipologia (D = discrezionale, Q = quantitativo, T = tabellare)
   - Punteggio massimo
   - Sub-criteri (se applicabili)
   - Scala di valutazione per i criteri discrezionali (es. eccellente 1,0 / ottimo 0,8 / buono 0,6 / sufficiente 0,4 / scarso 0,2)
   - Formula matematica per i criteri quantitativi
   - Elenco dei requisiti che attribuiscono il punteggio tabellare

3. **Principio di non duplicazione**:
   Claude verifica che nessun elemento valutato come criterio tecnico coincida con un requisito di partecipazione.

4. **Metodi di attribuzione**:
   - Confronto a coppie (AHP) per criteri discrezionali complessi
   - Media dei coefficienti individuali per criteri discrezionali semplici
   - Formula lineare, bilineare o con alpha per l'offerta economica
   - Eventuale riparametrazione al punteggio massimo

5. **Commissione giudicatrice**:
   - Numero di commissari (3, 5, 7)
   - Composizione (interni/esterni, con almeno un esterno per gare sopra determinate soglie)
   - Requisiti di competenza
   - Presidente
   - Segretario verbalizzante (non RUP, non commissario)

6. **CHECKPOINT 7** (bloccante) — CHECKLIST CRITERI:
   - [ ] Ripartizione dei punteggi conforme ai limiti di legge
   - [ ] Criteri tecnici descritti analiticamente
   - [ ] Sub-criteri quantificati
   - [ ] Scale di valutazione esplicitate per criteri D
   - [ ] Formule matematiche definite per criteri Q
   - [ ] Principio di non duplicazione rispettato
   - [ ] Composizione della commissione adeguata

**Output della Fase 7**: matrice dei criteri + schema di verbalizzazione.

---
