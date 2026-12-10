# Checklist Master Pre-Redazione — 30 Voci

Questa checklist è utilizzata nella **Fase 10** del wizard per verificare che tutti i dati necessari alla redazione del disciplinare siano stati raccolti. La redazione (Fase 11) NON può iniziare finché tutte le 30 voci non sono chiuse secondo la Regola unica di passaggio (v. «Valutazione finale»).

## A. Identificazione e oggetto (5 voci)

- [ ] 1. **Bando tipo di riferimento**: confermato e documentato con estremi della delibera ANAC di approvazione
- [ ] 2. **Oggetto dell'affidamento**: descritto analiticamente con evidenza delle prestazioni principali e secondarie
- [ ] 3. **CPV**: codice principale e codici secondari indicati
- [ ] 4. **CUP**: acquisito presso CIPE-DIPE (per investimenti pubblici)
- [ ] 5. **Codici ATECO**: indicati per ciascuna prestazione

## B. Importi e durata (6 voci)

- [ ] 6. **Importo a base di gara**: calcolato con metodo documentato (tabelle ministeriali, prezziari, benchmark)
- [ ] 7. **Metodo di calcolo**: documentato in relazione tecnica
- [ ] 8. **Costi della sicurezza da interferenze**: indicati (con valore 0,00 € motivato in caso di assenza di rischi)
- [ ] 9. **Costi della manodopera**: esplicitati secondo art. 41 co. 14 del Codice (o motivata l'esclusione)
- [ ] 10. **Valore globale stimato**: calcolato comprensivamente di tutte le opzioni (proroga, servizi analoghi, quinto d'obbligo)
- [ ] 11. **Durata del contratto**: definita con data di inizio, data di fine, eventuali opzioni

## C. Parti e procedure (6 voci)

- [ ] 12. **Stazione appaltante**: identificata (denominazione, codice fiscale, PEC, IPA) e qualificata (livello adeguato all'importo)
- [ ] 13. **RUP e Responsabili di fase**: nominati con atto formale
- [ ] 14. **PAD**: certificata da ANAC, verificata e documentata
- [ ] 15. **Tipo di procedura**: coerente con il bando tipo scelto
- [ ] 16. **Termini**: rispettosi dei minimi di legge (art. 74 Codice)
- [ ] 17. **Pubblicità**: dimensionata in relazione all'importo (GUUE obbligatoria sopra soglia)

## D. Requisiti (5 voci)

- [ ] 18. **Requisiti generali**: inclusi (artt. 94, 95, 96, 97, 98)
- [ ] 19. **Requisiti speciali**: proporzionati al valore e alla natura dell'affidamento
- [ ] 20. **Fatturato richiesto**: ≤ doppio dell'importo dell'appalto (art. 100 co. 9)
- [ ] 21. **Regole raggruppamenti/consorzi**: esplicitate (parr. 6.4 e 6.5 BT1)
- [ ] 22. **Modalità di verifica tramite FVOE**: indicate con consenso dell'operatore

## E. Valutazione (4 voci)

- [ ] 23. **Criterio di aggiudicazione**: definito (OEPV miglior rapporto qualità/prezzo)
- [ ] 24. **Ripartizione punti**: conforme ai limiti (es. tetto 10% o 30% per gare specifiche)
- [ ] 25. **Criteri tecnici**: descritti analiticamente con sub-criteri, tipologia D/Q/T, scale di valutazione
- [ ] 26. **Commissione giudicatrice**: dimensionata (3/5/7 membri, commissario esterno per gare sopra soglie ANAC)

## F. Clausole (4 voci)

- [ ] 27. **Avvalimento**: disciplinato (partecipazione, premiale, misto)
- [ ] 28. **Subappalto**: disciplinato (quote PMI, eventuali riserve, pagamento diretto)
- [ ] 29. **Revisione prezzi**: inclusa (art. 60 del Codice per contratti di durata)
- [ ] 30. **Clausole sociali**: valutate (obbligatorie per PNRR/PNC; facoltative altrimenti)

## Valutazione finale

**Regola unica di passaggio (F10 → F11)**: il passaggio a F11 richiede 30/30 voci chiuse; un massimo di 2 voci può essere chiuso con 🟡 motivato e piano di integrazione documentato — in tal caso il certificato finale di F12 DEVE dare atto delle integrazioni pendenti.

In ogni altro caso (voci non chiuse, oppure più di 2 voci 🟡) non si procede alla redazione: raccogliere le informazioni mancanti.

## Annotazioni

Per ciascuna voce non spuntata, il wizard chiede:
1. Quale informazione manca?
2. Può essere recuperata? (presso quali fonti?)
3. È possibile adottare un default ragionevole?
4. L'utente desidera rinviare la decisione (con nota nel log)?

Se una voce è risolta con default, il log riporta:
```
Voce X: [default adottato: ...]
Motivazione: [ragione del default]
Data: [data]
Validazione utente: [sì/no/rinvio]
```
