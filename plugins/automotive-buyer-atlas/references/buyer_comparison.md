# Profilo buyer e confronto multipiano/multilivello

Raccogliere `buyer_profile.json` prima di assegnare un verdetto. Non inferire budget, famiglia, ricarica o tolleranza al rischio senza risposta.

Eseguire quattro livelli in ordine: screening dei vincoli hard; matrice pesata; Scenario standard + scenario buyer + stress test; raccomandazione narrativa. I piani minimi sono prodotto, uso, economia/TCO, rischio, assistenza, praticità, tecnologia, valore residuo e preferenze.

Ogni cella conserva dato, unità, fonte, data, score, confidenza e peso. Un dato mancante resta `null`; non attribuire zero. Calcolare copertura del peso. Se la copertura è sotto la soglia configurata, non produrre ranking numerico definitivo.

La raccomandazione deve spiegare trade-off, condizioni che cambiano il verdetto e perché un veicolo escluso non soddisfa il profilo. Leggere `references/usage_cost_model.md` e `references/financial_simulator.md` per i piani economici.
