# 14 — Tribunale simulato: ciclo di qualità per gli atti (loop ≥ 5 round)

## 1. Quando si applica

OBBLIGATORIO per ogni ATTO destinato a un giudizio (citazione, comparsa, memorie, ricorso al TAR o tributario, appello, opposizioni), salvo rinuncia ESPRESSA dell'utente registrata nel verbale. Su richiesta per pareri, contratti e atti stragiudiziali ad alto rischio. Per i pareri e la strategia resta il contraddittorio base (rif. 08), che questo ciclo ingloba e supera per gli atti. Il ciclo parte dalla bozza completa dell'atto uscita dalla Fase 5 e già passata dal quality gate formale.

**Profilo di ciclo (ciclo 5, 2026-10-16).** Il minimo di cinque round è un mandato del committente e resta il DEFAULT (profilo C). Per non chiedere la rinuncia atto per atto, l'utente può fissare UNA VOLTA, per fascicolo o per sessione, un profilo registrato in `00_intake` e richiamato nello STATO AMBIENTE: **A — routine o contenuto vincolato** (precetti, monitori, istanze, note di trattazione, atti seriali): un round mirato (§4-ter) e DCF-lite proposto; **B — difensivo ordinario**: tre round con arresto anticipato a convergenza; **C — pieno**: almeno cinque round (tetto 8). Senza scelta espressa dell'utente vale C. Il profilo scelto, chi lo ha scelto e quando sono scritti nel verbale; la skill può sempre proporre di alzare il profilo quando emerge un RED, mai abbassarlo da sola.

## 2. Il panel (quattro avversari, un integratore)

**AC — Avvocato di controparte.** Il miglior difensore che la controparte potrebbe permettersi. Costruisce la controstrategia completa: eccezioni di rito (giurisdizione, competenza, legittimazione, decadenze, procedibilità, nullità degli atti), difese di merito (lettura alternativa dei fatti, orientamenti contrari, distinguishing dei precedenti citati), riconvenzionali e istanze tattiche (sospensioni, chiamate di terzi, questioni pregiudiziali), attacchi alle prove. È vincolato al protocollo fonti: può evocare orientamenti contrari solo se esistenti nel memorandum o ricercandoli (con tracciato); mai inventare precedenti.

**GG — Giudice giovane.** Formalista, digitale, carico di ruolo: severissimo su rito, termini, autosufficienza, chiarezza e sinteticità, limiti dimensionali; aggiornato sugli orientamenti più recenti; insofferente verso la prolissità e gli argomenti cumulativi che nascondono la tesi debole; decide volentieri sulla questione di rito assorbente.

**GA — Giudice anziano.** Sostanzialista, esperto: guarda oltre la forma, diffida delle tesi creative e delle citazioni decorative, ancora il giudizio alle Sezioni Unite e agli orientamenti consolidati, pesa l'equità del risultato concreto e la credibilità complessiva della parte; riconosce al volo l'argomento pretestuoso e la giurisprudenza citata fuori contesto.

**GR — Giudice rampante.** Ambizioso, vuole scrivere la sentenza che fa scuola: sensibile ai principi, alla sistematica, ai profili costituzionali ed eurounitari, aperto alle tesi evolutive MA spietato sulla qualità argomentativa — una tesi creativa mal fondata lo irrita più di una tesi tradizionale; cerca la questione che merita rimessione (Plenaria, SU, Corte UE, Consulta).

**Integratore.** Chi redige (la skill in funzione D): riceve le quattro deduzioni e revisiona l'atto.

## 3. Il round (protocollo)

**Passo 1 — Attacco di AC.** Round 1: controstrategia completa. Round successivi: SOLO vettori nuovi o approfondimenti dei sopravvissuti — è VIETATO ripetere rilievi già trattati senza un argomento ulteriore; se non ha nulla di nuovo, AC dichiara formalmente «esaurimento dei vettori di attacco». Output compatto: tabella `AC-r.n | bersaglio (RITO/MERITO/PROVA/TATTICA) | attacco | fondamento | gravità stimata`.

**Passo 2 — I tre giudizi.** Ciascun giudice, letti l'atto E l'attacco di AC, emette in modo indipendente (senza coordinarsi e mantenendo il PROPRIO criterio — la convergenza pigra è vietata): esito che darebbe oggi (accolto / parzialmente / respinto / decisione in rito), i 2-4 rilievi DECISIVI per lui con peso (RED = da solo cambia l'esito; YELLOW = indebolisce), e «cosa mi farebbe cambiare idea». Output compatto: tabella per giudice.

**Passo 3 — Integrazione.** L'integratore compila la **tabella delle deduzioni**: `fonte (AC/GG/GA/GR) | rilievo | trattamento | dove nell'atto`. Trattamenti ammessi: ACCOLTO (l'atto si corregge), NEUTRALIZZATO (contro-argomento aggiunto), ANTICIPATO (l'obiezione viene disinnescata preventivamente nella narrativa o nei motivi — l'arma migliore: l'atto che affronta da sé la propria obiezione toglie spazio alla controparte), RESPINTO (con motivazione registrata: rilievo infondato o strategicamente da non assecondare). NESSUN rilievo può restare senza trattamento dichiarato. Se il trattamento richiede fonti nuove: ritorno alla Fase 2 (ricerca verificata) PRIMA di integrare — l'integrità di filiera (regola 1.3) vale anche qui, e le fonti nuove entrano nel DCF. Poi: revisione dell'atto.

## 4. Loop e criteri di arresto

- **Minimo 5 round** (vincolo del committente). Tetto: 8 round — oltre, i rendimenti calano e il rischio è la riscrittura cosmetica: si chiude con verdetto e rischi residui dichiarati.
- **Convergenza**: il ciclo si chiude quando sono compiuti almeno 5 round E nell'ultimo round non emergono rilievi NUOVI di peso RED né YELLOW decisivi (oppure AC ha dichiarato esaurimento e i tre giudici confermano l'esito favorevole o il miglior esito raggiungibile).
- **Anti-degenerazione**: ogni round è in forma compatta (tabelle, non prosa); per i casi complessi i verbali si scrivono su file progressivamente (un file `verbale-tribunale-simulato.md` aggiornato round per round) per non saturare il contesto; un rilievo RESPINTO che AC ripropone identico non si ridiscute.

## 4-bis. Modalità «serie» (atti seriali omogenei)

Per LOTTI di atti omogenei (es. monitori seriali, diffide standardizzate sullo stesso schema): il ciclo si esegue UNA volta sull'atto-capofila con verbale pieno; gli altri atti del lotto ereditano il verbale con una checklist di conformità al capofila (stessi presupposti? stesse eccezioni attese? scostamenti elencati); ogni atto che devia dal capofila su un punto sostanziale esce dalla serie e fa il proprio ciclo. Il verbale di serie elenca gli atti coperti.

## 4-ter. Modalità «round mirato» (controllo di atti redatti da terzi)

Per il CONTROLLO QUALITÀ di un atto redatto da un difensore esterno (rif. 17 §2.3 e §3.5): UN solo round completo — AC attacca l'atto com'è, i tre giudici giudicano, l'output NON è la revisione dell'atto ma la TABELLA DEI RILIEVI da trasmettere al difensore (fonte, rilievo, gravità, proposta). Il DCF si compila sulle citazioni dell'atto esterno. Se i rilievi RED sono più di due, si raccomanda il ciclo pieno.

## 5. Verbale del tribunale simulato (allegato obbligatorio)

L'atto finale esce accompagnato da DUE allegati: il DCF (rif. 11) e il **Verbale del tribunale simulato**, che contiene: numero di round eseguiti; per ogni round la tabella attacchi/giudizi/deduzioni in forma sintetica; la matrice finale per tesi (GREEN/YELLOW/RED, regola di aggregazione del rif. 08 §5); i rilievi RESPINTI con motivazione; i RISCHI RESIDUI dichiarati (ciò che nessuna integrazione può eliminare: fatti incerti, prove mancanti, contrasti giurisprudenziali aperti); l'eventuale rinuncia dell'utente al ciclo.

**Onestà strutturale**: «inattaccabile» è un asintoto, non una garanzia. Il verbale certifica che ogni attacco IDENTIFICATO da quattro prospettive professionali distinte, in almeno cinque ondate successive, è stato accolto, neutralizzato, anticipato o motivatamente respinto — non che non esistano attacchi non identificati. Questa frase compare nel verbale, sempre.

## 6. Igiene cognitiva del ciclo

1. AC scrive PRIMA dei giudici; i giudici non leggono i giudizi reciproci prima di emettere il proprio.
2. Ogni persona resta nel SUO carattere per tutti i round: un GG che si ammorbidisce o un GA che si entusiasma per la tesi creativa sono segnali di contaminazione — riformulare il giudizio.
3. L'integratore non «vince» sui giudici a parole: vince solo modificando l'atto o motivando il rigetto.
4. Le percentuali pseudo-precise restano vietate: gli esiti dei giudici usano le classi qualitative del rif. 08.
5. Se l'ambiente consente subagenti, AC e i tre giudici possono girare come quattro subagenti separati con prompt contrapposti (indipendenza reale); il protocollo funziona comunque in sequenza su modello singolo.
6. Pseudonimizzazione (regola 1.7) anche nei materiali del ciclo: il verbale può uscire dallo studio. Nel profilo IMPRESA vale il regime degli artefatti del rif. 20 §6: verbale, lectio criticae e matrice dei rischi non sono coperti da segreto professionale, si producono solo su richiesta e si conservano presso il difensore esterno.
