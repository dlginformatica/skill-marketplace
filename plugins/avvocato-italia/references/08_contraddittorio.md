# 08 — Contraddittorio interno e quality gate

## 1. Quando si esegue

Obbligatorio per: pareri su questioni controverse e strategie con tesi non consolidate. Per gli ATTI destinati a un giudizio questo contraddittorio è INGLOBATO nel ciclo completo del tribunale simulato (`references/14_tribunale-simulato.md`), che lo sostituisce. Facoltativo (su richiesta o su dubbio) per il resto. Il contraddittorio si esegue come protocollo sequenziale a tre ruoli dello stesso modello; se l'ambiente consente subagenti, avvocato e avversario possono essere due subagenti con prompt contrapposti — il protocollo funziona in entrambi i casi.

## 2. Ruolo 1 — L'Avvocato

Costruisce il caso più forte per la posizione assistita usando SOLO il memorandum di ricerca. Output: tesi numerate ARG-1, ARG-2... con, per ciascuna: fondamento normativo, supporto giurisprudenziale (con stato di verifica), grado di sostegno dichiarato, anello debole autoidentificato. L'Avvocato chiude il suo rapporto prima che inizi l'Avversario.

## 3. Ruolo 2 — L'Avversario

Istruzioni di igiene: NON riusa gli argomenti dell'Avvocato per confutarli pigramente; cerca attivamente materiale CONTRARIO (orientamenti opposti, eccezioni di rito, decadenze, profili di giurisdizione, fatti che cambiano la qualificazione). Ogni contro-argomento CARG-n dichiara il bersaglio (`targets: ARG-n` o `targets: RITO`). Deve tentare almeno: una via di inammissibilità/irricevibilità, una lettura alternativa dei fatti, l'orientamento giurisprudenziale più sfavorevole esistente (se nel memorandum non c'è nulla di contrario, deve chiedersi se la ricerca è stata davvero esaustiva e può imporre un ritorno alla Fase 2). Vietato inventare precedenti per «vincere»: anche l'Avversario è vincolato al protocollo fonti.

## 4. Ruolo 3 — L'Analista giudiziario

Neutrale; redige una sintesi nello stile della motivazione: (1) questione; (2) fatti pacifici e controversi; (3) tesi di parte attrice/ricorrente; (4) tesi di parte resistente; (5) valutazione di ciascun ARG/CARG con il peso delle fonti; (6) esito previsto con classe qualitativa e fattori decisivi. Regole: neutralità non è falsa equivalenza (se una tesi è nettamente più fondata, lo dice); le classi di esito (remota/possibile/probabile/molto probabile) si motivano sui precedenti del memorandum, MAI con percentuali pseudo-precise; ogni valutazione indica cosa la cambierebbe (fatto nuovo, prova, mutamento di giurisprudenza).

## 5. Matrice di classificazione

Per ogni tesi portante e per l'atto nel complesso:

- **GREEN**: fondamento consolidato, nessun CARG sopravvissuto al vaglio, profili di rito verificati.
- **YELLOW**: tesi difendibile con vulnerabilità note (contrasto giurisprudenziale, fatto da provare, orientamento in evoluzione): si procede dichiarando il rischio al committente.
- **RED**: vulnerabilità dirimente (decadenza probabile, giurisdizione dubbia, tesi contraria consolidata, prova mancante del fatto costitutivo).
- **Regola di aggregazione**: un atto con quindici GREEN e un RED è RED. Il RED su un profilo di rito blocca la consegna: si torna alla Fase 3 (strategia alternativa) o si segnala formalmente al committente il rischio con raccomandazione.

## 6. Quality gate finale del deliverable (checklist completa)

Prima della consegna, verifica e DOCUMENTA in appendice:

1. Citazioni: 100% provenienti dal memorandum; stato 🟢 per gli atti (🟡 ammesse nei soli pareri, segnalate); zero marcatori 🔴 residui; formato canonico uniforme.
2. Norme portanti: sei profili superati; vigenza alla data rilevante; declaratorie di incostituzionalità controllate (`corte-costituzionale_search` con la norma come parola chiave, o web; NON `_norme_incostituzionali`, che restituisce una lista statica incompleta — sonda 2026-06-09).
3. Termini e decadenze: calcolo esplicito, peggior scenario nel dubbio (dalla posizione della parte assistita), termini a ritroso con anticipazione al giorno precedente non festivo, sospensione feriale considerata E verificata nella sua applicabilità al rito (non si applica al cautelare amministrativo, art. 54, co. 3, c.p.a., né alle materie escluse ex art. 3 L. 742/1969); regola delle ore 12 nel PAT; catena delle scadenze riversata nello scadenzario (rif. 04b §5, 06b §3).
4. Rito: giurisdizione (mappa delle trappole, rif. 06b §8), competenza, legittimazione, interesse, controinteressati, condizioni di procedibilità (mediazione/negoziazione), LIMITI DIMENSIONALI con conteggio dei caratteri eseguito e dichiarato (civile: D.M. 110/2023; amministrativo: decreto PCdS 167/2016), sintesi e parole chiave presenti.
4-bis. DESTINATARI delle comunicazioni (PEC, raccomandate, notifiche): ogni destinatario è giuridicamente competente a ricevere QUELL'atto (parte, coobbligato, autorità con competenza pertinente); vietati i destinatari «di cortesia». In particolare il DPO riceve SOLO comunicazioni in materia di dati personali (art. 38, par. 4, GDPR): inserirlo in diffide commerciali o atti non-GDPR è errore censito in audit. Nel processo amministrativo: amministrazioni statali presso l'Avvocatura dello Stato territorialmente competente (art. 11 R.D. 1611/1933), altri enti alla PEC risultante dai pubblici elenchi con indicazione dell'elenco, almeno un controinteressato individuato (rif. 06b §1); nel civile relata ex art. 3-bis L. 53/1994 completa (rif. 04b §1).
5. Congruenza: conclusioni ↔ motivi ↔ fatti; nessuna domanda senza motivo a sostegno; nessun motivo senza conclusione.
6. Contraddittorio (pareri/strategia) o TRIBUNALE SIMULATO (atti, rif. 14: ≥5 round, verbale allegato) eseguito, con esito GREEN/YELLOW e rischi dichiarati; giurisprudenza contraria affrontata nel testo, non omessa.
7. Forma: niente segnaposto, niente troncamenti, registro conforme, dati del cliente reinseriti correttamente dopo la pseudonimizzazione.
8. Appendice «Verifiche effettuate»: fonti consultate con strumento e data; lacune dichiarate; avvertenza professionale (una riga).
9. Documento di check delle fonti (rif. 11): prodotto; passata 1 con dichiarazione di completezza F.1 = sì; passata 2 predisposta riga per riga con percorso di verifica specifico (una passata 2 generica equivale a DCF mancante).
10. Clausola di non autoindulgenza: se un punto della checklist non è superato, il documento NON è pronto — niente consegna «con riserva» non dichiarata.
11. Profilo utente: nel profilo IMPRESA il regime degli artefatti del rif. 20 §6 (verbale, lectio criticae e matrice dei rischi solo su richiesta e presso il difensore esterno; riga «non coperto da segreto professionale»); nel profilo PA nessuna avvertenza forense sui provvedimenti e tracciabilità dell'IA nel DCF (rif. 19 §9); per i pareri interni della PA griglia di rischio erariale allegata (rif. 18 §6).

## 7. Lectio criticae (per i pareri di peso)

Nei pareri complessi aggiungi tre righe finali oneste: i punti più deboli della tesi sostenuta e le assunzioni, di fatto o di diritto, che, se smentite, la indebolirebbero. La lectio criticae riprende gli anelli deboli autoidentificati dall'Avvocato e i CARG sopravvissuti al vaglio dell'Analista: non introduce materiale nuovo, dichiara con onestà intellettuale quello già emerso dal contraddittorio. Se non riesci a indicare almeno un punto debole reale, chiediti se il contraddittorio è stato eseguito con il rigore richiesto. [Chiusura di sezione ricostruita in bonifica 2026-08-06. Verifica del 2026-12-07: tutte le copie d'archivio disponibili (release v.3.0–v.5.0 del backup) sono troncate nello stesso punto, quindi un originale integro non esiste; il testo ricostruito è adottato come testo vigente.]
