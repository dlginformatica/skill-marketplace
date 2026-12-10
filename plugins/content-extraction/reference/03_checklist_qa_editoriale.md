---
titolo: Checklist QA editoriale in 30 voci
progetto: skill-content-extraction
versione: v.1.0
data: 2026-05-24
autori: Gaetano Giarrusso (committente), Claude (operatore)
classificazione: USO INTERNO
---

# 03 — Checklist QA editoriale (30 voci)

La skill esegue questa checklist mentalmente prima di consegnare il report. Ogni voce è binaria: passa o non passa. Le voci non passate generano una nota nella sezione "Esito QA" del report finale, con gravità (lieve, media, alta) e proposta di rimedio.

## A. Tracciabilità alla fonte (1-5)

1. Ogni idea è ricollegabile a un passaggio specifico della fonte.
2. Le quote citate sono letterali o segnalate come parafrasate.
3. I numeri e le statistiche citate hanno origine identificabile.
4. Nessuna idea contiene informazioni assenti nella fonte spacciate come presenti.
5. Le storie personali sono presenti nella fonte oppure marcate come ipotetiche.

## B. Coerenza con registro e pubblico (6-10)

6. Tutte le righe rispettano il registro selezionato in fase 1.
7. Il lessico nei brief è coerente con quello del pubblico dichiarato.
8. Nessun anglismo non glossato nei testi di registro accademico.
9. Le frasi rispettano la lunghezza media tipica del registro.
10. Le CTA sono proporzionate al livello di funnel del registro.

## C. Coerenza fra le tabelle delle piattaforme (11-15)

11. Nessuna duplicazione testuale fra tabelle diverse senza adattamento.
12. La distribuzione fra piattaforme rispecchia le scelte dichiarate dall'utente.
13. Le idee non si cannibalizzano fra loro.
14. Le date del calendario non collidono in modo problematico.
15. Gli hashtag e i tag sono coerenti con la piattaforma di destinazione.

## D. Completezza dei campi (16-20)

16. Nessuna cella è vuota o contiene "[TBD]" non risolto.
17. Ogni gancio supera il test "regge da solo nei primi 3 secondi".
18. Ogni idea ha almeno tre punti chiave.
19. Ogni idea ha almeno una CTA o una motivazione esplicita di assenza.
20. Ogni idea ha un punteggio RICE, ICE e viralità stimata.

## E. Conformità legale e classificazione fonte (21-25)

21. Nessun dato identificativo non autorizzato rispetto alla classificazione.
22. Nessuna citazione di terzi senza fonte verificabile.
23. Nessuna affermazione che possa configurare claim sanitario, finanziario o legale ingannevole.
24. Nessun marchio terzo usato in modo improprio.
25. Eventuali immagini suggerite hanno indicazione di liceità d'uso (stock, propria, generata, autorizzata).

## F. Pulizia formale e portabilità (26-30)

26. Encoding UTF-8 senza BOM; line ending coerenti con lo standard del progetto di destinazione (CRLF per progetti Windows, LF per pipeline cross-platform).
27. Header dei file conforme a R3.4 (titolo, versione, data, autori, classificazione).
28. Naming coerente (NN_titolo_snake_case.estensione).
29. Le tabelle sono ben formate Markdown (pipe correttamente allineati, niente colonne mancanti).
30. Il report è leggibile end-to-end in Markdown puro e in rendering HTML standard.

## Esito QA atteso

- "Tutto verde": 30/30 passano. Procedere alla consegna.
- "Verde con note": 27-29/30 passano, le voci non passate sono lievi e dichiarate. Consegna con nota.
- "Richiede revisione": meno di 27/30 passano oppure presenza di almeno una voce di gravità alta. Rigenerare le parti coinvolte prima della consegna.

Fine checklist.
