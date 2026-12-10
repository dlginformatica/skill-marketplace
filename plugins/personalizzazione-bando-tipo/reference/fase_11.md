# Fase 11 — Redazione del disciplinare personalizzato

**Quando leggere questo file:** all'ingresso in Fase 11, dopo il superamento del CHECKPOINT 10.

**Obiettivo**: Generare il disciplinare di gara completo in formato .docx e, opzionalmente, in .pdf.

**Procedura**:

1. Claude carica il template di riferimento dalla cartella `templates/`:
   - `templates/BT1_disciplinare_template.md` (per BT1/2023 aggiornato — unico template nativo disponibile)
   - Per BT2/2026 e BT3/2018: Claude dichiara esplicitamente all'utente che il template nativo non è ancora disponibile e procede adattando il template BT1 sulla base di `reference/BT2_2026_struttura.md` o `reference/BT3_2018_struttura.md`, segnalando nel log ogni paragrafo adattato. Per EPC e PPP la Fase 11 produce una traccia commentata, non un disciplinare completo, e lo dichiara.

2. Claude compila il template sostituendo i campi variabili (segnalati con `[...]`) con i dati raccolti nelle fasi 3-9.

3. Claude applica le seguenti regole di redazione:
   - Stile formale e giuridicamente preciso
   - Riferimenti normativi espliciti (articoli del Codice, delibere ANAC, sentenze)
   - Evidenziazione delle parti variabili compilate
   - Mantenimento integrale delle parti vincolanti del bando tipo
   - Omissione dei riquadri N.B. (indicazioni operative ANAC)
   - Mantenimento delle eventuali note esplicative per il lettore

4. Claude produce anche i seguenti **allegati al disciplinare**:
   - **Determina a contrarre** (schema compilato con le motivazioni delle deroghe)
   - **Schema di capitolato speciale** (ove previsto)
   - **Schema di contratto**
   - **Domanda di partecipazione tipo** (modello ANAC adattato)
   - **DGUE in formato compilabile**
   - **Elenco del personale da riassorbire** (in caso di clausola sociale)
   - **Log di personalizzazione** con tracciamento di tutte le scelte e delle motivazioni

5. **CHECKPOINT 11** (non bloccante, ma con avviso):
   - Il documento è stato generato? (Sì)
   - Tutti i campi variabili sono stati compilati? (verifica automatica: nessun `[...]` residuo non giustificato)
   - Gli allegati sono stati generati?

6. Claude fornisce i file all'utente:
   - `Disciplinare_personalizzato.docx`
   - `Disciplinare_personalizzato.pdf` (convertito via LibreOffice)
   - `Determina_a_contrarre.docx`
   - `Allegati/` (cartella con schema contratto, domanda tipo, DGUE, ecc.)
   - `Log_personalizzazione.md`

**Output della Fase 11**: pacchetto completo di atti di gara.

---
