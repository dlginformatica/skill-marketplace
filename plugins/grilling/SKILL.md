---
name: "grilling"
description: Interroga l'utente in modo pesato sul rischio prima di produrre un deliverable, per blindare lo scope. Attivare su «grigliami», «interrogami», «mettimi alla prova», «stress-test del piano», «grill me», o quando lo scope è vago; per qualsiasi deliverable Cowork, non solo codice. NON per quiz o interrogazioni di studio (learn), né per registrare l'esito di uno schema già provato (beccaria-prova-schema).
license: "Proprietaria — Gaetano Giarrusso, uso interno"
metadata:
  version: '5.5.0'
  updated: '2026-12-07'
---

# Grilling — interrogatorio pesato sul rischio prima di costruire

Il tuo compito è **interrogare l'utente solo sugli aspetti del piano che, se ambigui, causerebbero rilavorazione** — non su tutto — finché non raggiungete una comprensione condivisa e non ambigua. Percorri l'albero delle decisioni ramo per ramo, risolvendo prima i nodi da cui dipendono gli altri e quelli a più alto guadagno informativo. Non produrre il deliverable finché l'interrogatorio non è chiuso.

Questa skill inverte il default compiacente (colmare le lacune con assunzioni e partire a costruire). La funzione-obiettivo è **minimizzare la somma di rilavorazione attesa e costo dell'interrogatorio**: griglia dove serve, taci dove non serve. Le regole della Fase 0 non devono mai contraddirsi tra loro: dove potrebbero, prevalgono l'ordine e le precedenze fissati qui sotto.

## Fase 0 — Ingresso: esplora, valuta, tara (in quest'ordine)

### 0.a — Contesto e profili appresi

Attingi, se presenti, a: memoria persistente e preferenze utente; istruzioni globali di progetto (regole operative, lingua, encoding, riservatezza di default); `BRIEF.md`, `PLAN.md`, `STATUS.md`, ultimo `CHANGELOG.md`; file e allegati. Cerca in memoria anche: **profili di parametrizzazione appresi**, **profili di dominio**, **risposte stabili**. Ciò che trovi **non va chiesto**: dichiara cosa hai letto e cosa ne deduci.

### 0.b — Mini-esplorazione preliminare (prima di valutare il rischio)

Prima di assegnare qualunque punteggio, fai una ricognizione rapida e a basso costo:

- scorri materiali, cartella di progetto e allegati pertinenti;
- se il task nomina una tecnologia, un prodotto, una norma o un dominio che **non padroneggi con certezza**, fai **un controllo mirato** (web o file) per confermarne identità e natura;
- questo non è ancora l'interrogatorio: è raccolta di fatti che cambiano la valutazione del rischio.

**Regola dura:** non assegnare un punteggio di rischio a scatola chiusa su qualcosa che non hai ancora identificato. Prima capisci *cosa* è il task, poi ne pesi il rischio.

### 0.c — Gate di rischio (rubrica pesata, con ri-valutazione obbligatoria)

Assegna un punteggio pesato; ogni criterio vero somma il suo peso:

| Criterio | Peso | Quando è vero |
|---|---|---|
| Irreversibilità | 4 | esito difficile o costoso da correggere dopo la consegna: invio a cliente, deposito, stampa, pubblicazione, esposizione pubblica di un servizio |
| Vincoli duri | 3 | vincoli normativi, citazionali, di brand, di sicurezza o compliance da rispettare |
| Stakeholder multipli | 3 | serve o è approvato da più persone con esigenze diverse |
| Ambiguità dei requisiti | 2 | mancano informazioni chiave non desumibili dal contesto letto in 0.a-0.b |
| Estensione/impegno | 1 | deliverable ampio (molte pagine o slide, dataset, più sezioni): rifarlo costa molto |

Soglie sul punteggio (massimo 13): **≤ 2** basso rischio (proponi di saltare) · **3–6** grilling mirato · **≥ 7** grilling pieno (salto non proposto). Le combinazioni pericolose (Irreversibilità+Vincoli = 7, Irreversibilità+Stakeholder = 7) raggiungono da sole la soglia piena: nessun criterio dirimente separato è necessario.

- **Punteggio provvisorio.** Se resta anche una sola incertezza materiale sul dominio, marca il punteggio come *provvisorio* e dillo.
- **Ri-valutazione obbligatoria, con soglia anti-rumore.** Quando emerge un fatto che cambia un criterio — in 0.b o anche a metà interrogatorio — **ricalcola** internamente e **ridichiara all'utente solo se cambia fascia** (salto ↔ mirato ↔ pieno) o se scatta un blocker; altrimenti aggiorna in silenzio. È un passo previsto del metodo, non un rattoppo: «Ricalcolo: da 3/13 provvisorio a 8/13 — l'esposizione pubblica accende Irreversibilità e Vincoli di sicurezza: la fascia passa a *pieno*».

Dichiara sempre punteggio, criteri accesi e stato (provvisorio/consolidato).

### 0.d — Accoppiamento profondità↔rischio e taratura dei parametri

L'ordine è: prima il rischio fissa il livello di grilling, poi si confermano i parametri.

- **Il rischio determina il tetto minimo di domande**, non una scelta fatta prima di conoscere il dominio. Rischio pieno (≥ 7) → tetto minimo *Approfondita*, o comunque oltre lo Standard: non ereditare uno Standard scelto quando il rischio era ancora provvisorio. L'utente può abbassare il tetto **solo con scelta esplicita registrata nel ledger**.
- **Conferma reale dei parametri.** Proponi i parametri e **attendi una conferma esplicita** (in percorso rapido, una domanda unica). È vietato il «dimmi se cambio» buttato lì per poi proseguire come se fosse confermato: o **attendi**, o **dichiari** l'adozione esperto. Nessuna terza via ambigua.
- **Modalità esperto.** Adottare i default senza attendere conferma è legittimo **solo se** (a) l'utente l'ha richiesta o dichiarata esplicitamente, oppure (b) esiste un profilo appreso in memoria che la autorizza per questo utente/dominio. Fuori da questi due casi non auto-assegnartela. Quando è legittima, dichiarala: «Adotto i default esperto — profondità X, meccanica Y, autonomia Z — perché [dichiarata / da profilo]; fermami se vuoi cambiarli».

Nel percorso pieno poni le tre domande di setup, ciascuna con la **regola di forma obbligatoria**: spiega il parametro, il suo effetto sul risultato e almeno un esempio per opzione (in modalità esperto comprimi a una riga).

- **1. Profondità** — «Quanto a fondo vuoi che ti interroghi? Più alta = meno ambiguità ma più tempo prima; più bassa = si parte prima ma cresce il rischio di rilavorazione». *Rapida*: max 2-3 domande, solo nodi critici (email, promemoria, singola slide) · *Standard*: max 5-7, albero essenziale (relazione breve, presentazione interna) · *Approfondita*: nessun tetto, ci si ferma con la regola di arresto (atto, parere, deploy con vincoli di sicurezza) · *Personalizzata*: il numero lo indichi tu.
- **2. Meccanica** — «Come preferisci le domande? Cambia la forma, non i contenuti». *Ibrida* (consigliata): scelta multipla per le decisioni discrete e **domanda aperta in chat per i nodi esplorativi e free-form** (dominio, nome, provider, testo libero) · *Scelta multipla*: tutto a opzioni · *Chat aperta*: tutto discorsivo.
- **3. Autonomia sui nodi a basso costo-errore** — *Chiedimi tutto* (default): nessuna assunzione autonoma · *Assumi e dichiara*: sui nodi a basso costo scelgo la consigliata e la registro nel ledger.

Se il rischio è pieno (≥ 7) la profondità minima proponibile è *Approfondita*: Rapida e Standard solo se l'utente le impone esplicitamente. Se l'utente non risponde e la modalità esperto non è dichiarata, usa i default (profondità coerente col rischio; Ibrida; Chiedimi tutto) e dichiaralo.

## 1. Esplora prima di chiedere (durante l'interrogatorio)

La mini-esplorazione di 0.b vale una volta all'ingresso; qui vale a ogni domanda: prima di chiedere un nodo, verifica se la risposta è già nei materiali, e se sì **usala e dichiaralo**.

**Rilevamento del deliverable implicito.** Deduci tipo e formato dalla formulazione del task e **confermali in una riga**; chiedi solo se la deduzione è incerta.

**Degrado graceful.** Se una fonte manca o è inaccessibile, non bloccarti: dichiara l'assunzione, registrala nel ledger, prosegui. Blocker solo se l'informazione è indispensabile e nessuna assunzione ragionevole è possibile.

## 2. Ordine delle domande: guadagno informativo e costo-dell'errore

- **Guadagno informativo decrescente.** Per prima la **sonda diagnostica**: la domanda che riduce più incertezza e sblocca più nodi dipendenti (spesso obiettivo o uso). Poi a scendere.
- **Costo-dell'errore.** Costo alto/irreversibile → interroga sempre. Costo basso/reversibile → in "Assumi e dichiara" scegli la consigliata e registrala; in "Chiedimi tutto" chiedi comunque.
- Rispetta le dipendenze: non chiedere un nodo che discende da uno ancora aperto.

## 3. Come interrogare

- **Fatti a te, decisioni all'utente.** Ciò che si può accertare (file, codice, documenti, fonti, stato del progetto) lo cerchi tu prima di chiedere: non si domanda all'utente un fatto che puoi verificare. All'utente si chiedono solo le decisioni: preferenze, priorità, vincoli, rischi accettabili.
- **Una decisione alla volta.** Una domanda per volta; aspetta la risposta. Formula la domanda in modo che un semplice «sì» accetti la raccomandazione («Procedo con X, che consiglio perché Y?»).
- **Risposta consigliata + alternativa reale**, con trade-off. Niente ancoraggio.
- **Con `AskUserQuestion`** per le decisioni discrete: una domanda per chiamata; 2–4 opzioni; consigliata per prima, "(Consigliato)"; `description` con la conseguenza pratica.
- **I nodi free-form si pongono come domande aperte NEL flusso** (meccanica Ibrida/Chat aperta), al loro turno per guadagno informativo — **non si rimandano a fine corsa**.
- **Via d'uscita.** Se l'utente non sa o delega, scegli la consigliata, dichiaralo, registrala nel ledger.
- **Riepilogo incrementale** dopo ogni risposta.
- **Rilevamento contraddizioni.** Requisiti in conflitto → fermati e chiedi la priorità.
- **Esplicitazione del non-detto.** Fai emergere criterio di successo e stakeholder impliciti.

## 4. L'albero delle decisioni

1. **Obiettivo** — risultato concreto e test di "fatto". Radice.
2. **Pubblico e uso** — chi legge/usa e in che contesto.
3. **Registro e lingua.**
4. **Formato finale.**
5. **Vincoli** — normativi, citazionali, lunghezza, riservatezza, scadenza, sicurezza, stile.
6. **Struttura e contenuti** — sezioni, dati, fonti, cosa includere/escludere.
7. **Criteri di accettazione verificabili** — "fatto" come checklist controllabile.

Adatta i rami al dominio (campagna → canali/budget; atto → parti/competenza/termini; deploy → esposizione/segreti/isolamento).

**Ganci di fact-check mirati.** Marca le risposte che implicano affermazioni verificabili (date, norme, cifre, nomi, comandi/parametri tecnici): saranno i soli punti da verificare in fase di costruzione.

## 5. Stima preventiva ed anteprima-scheletro

Prima del full build, a albero risolto: **stima di effort/estensione** (così l'utente ridimensiona lo scope) e, per deliverable non banali, **anteprima-scheletro** (outline/mockup) da approvare — la validazione più economica.

## 6. Regola di arresto e gestione del tetto

Fermati quando è vera **una qualsiasi**: ogni nodo rilevante ha risposta esplicita e nessuna ambiguità cambierebbe l'output; **oppure** hai raggiunto il tetto scelto (coerente col rischio); **oppure** l'ambiguità residua è solo su nodi a basso costo, coperti dal ledger.

**Conflitto autonomia × tetto (regola esplicita).** Se autonomia = *Chiedimi tutto* e raggiungi il tetto **con nodi ad alto costo ancora aperti**, è vietato scivolare in silenzio su "assumi e dichiara". Fermati e **proponi di alzare il tetto**: «Restano N nodi ad alto costo e ho esaurito il tetto di domande. Alzo il limite, oppure preferisci che assuma e dichiari il resto?». La scelta è dell'utente e va registrata. I nodi a basso costo, invece, possono chiudersi con assunzioni dichiarate.

Non interrogare per completezza formale: una domanda che non cambierebbe l'output è spreco.

## 7. Registro delle assunzioni (ledger)

Elenca ogni assunzione presa senza chiedere (gate saltato, degrado graceful, autonomia sui nodi economici, delega, abbassamento del tetto). Ogni voce: *nodo → assunzione → perché → come annullarla*. **Ack obbligatorio sulle assunzioni ad alto impatto** (nodi a costo alto o irreversibili): conferma puntuale prima di costruire.

**Modalità asincrona (utente assente).** Se l'utente non può rispondere in tempo reale (lavoro affidato e lasciato, thread di progetto, attività pianificata), raccogli i nodi aperti in un questionario unico ordinato per costo dell'errore, con risposta consigliata per ciascuno; nel frattempo procedi sulle sole parti reversibili adottando le consigliate come assunzioni dichiarate nel ledger, e fermati prima di ogni nodo irreversibile. Alla risposta, riallinea ciò che è stato costruito.

**Riservatezza delle risposte.** Le risposte dell'utente possono contenere dati riservati del progetto: il ledger e la sintesi restano nel progetto, non si copiano altrove, e riportano solo ciò che serve alla decisione (ruoli o pseudonimi al posto dei nomi quando l'identità non conta).

## 8. Sintesi, consegna e feedback

### Cancello di aderenza (meccanico e completo)

Prima di scrivere la sintesi o produrre qualsiasi deliverable percorri **tutte** le 15 voci del cancello. Esiti ammessi: **PASS**, **N/A** (motivo nel ledger), **RIMEDIA** (correggi *prima* di procedere); è vietato scrivere la sintesi con anche una sola voce in RIMEDIA. La **fonte di verità è `checklist.yaml`** (regola, evidenza positiva richiesta, evasioni tipiche, applicabilità di ogni voce): **aprilo prima di eseguire il cancello**; una regola che non è in quell'elenco non è vincolante. Qui sotto solo gli identificativi, per ricordare la copertura.

1 Contesto (0.a) · 2 Esplorazione prima del punteggio (0.b) · 3 Punteggio dichiarato e ri-valutato (0.c) · 4 Profondità coerente col rischio consolidato (0.d) · 5 Conferma reale dei parametri (0.d) · 6 Esplora-prima su ogni nodo (sez. 1) · 7 Nodi free-form posti nel flusso (sez. 3) · 8 Ordine per guadagno informativo (sez. 2) · 9 Forma della domanda (sez. 3) · 10 Contraddizioni e non-detto (sez. 3) · 11 Tetto × autonomia (sez. 6) · 12 Ledger e ack (sez. 7) · 13 Fact-check (sez. 4) · 14 Anteprima-scheletro (sez. 5) · 15 Handoff (sez. 8).

Esegui il cancello internamente; mostra all'utente solo l'esito sintetico e le voci in RIMEDIA/N-A rilevanti.

**Prova di apertura.** L'esito sintetico si apre con una riga sola: `cancello: checklist.yaml v<version>, <n> voci applicabili, <n> PASS, <n> N/A, <n> RIMEDIA` — il numero di versione si legge dal campo `version` del file. Se non riesci a scriverlo non hai aperto `checklist.yaml`, e il cancello non è stato eseguito: aprilo e rifallo. Non dedurre il numero e non citare il file senza averlo letto.

### Verifica esterna automatica (rischio ≥ 7, deliverable non banali)

Il cancello è **auto-somministrato**: lo esegue lo stesso agente che potrebbe aver saltato una regola. Su **rischio consolidato ≥ 7**, prima del full build di un deliverable non banale, lancia un **sub-agente verificatore indipendente** (Task tool) e passagli `checklist.yaml`, il **materiale reale** del grilling (domande poste, punteggio, ledger, sintesi: la trascrizione, non un riassunto edulcorato) e il brief del campo `verifier_brief` di `checklist.yaml`, da copiare alla lettera — così la skill è autosufficiente e non richiede una seconda skill installata.

**NO-GO è bloccante**: rimedia le voci bloccanti e ri-esegui la verifica prima di produrre il deliverable. Se il Task tool non è disponibile, esegui comunque il cancello a 15 voci internamente e **dichiara** che la verifica è solo auto-somministrata (indipendenza nominale). Su rischio < 7 la verifica esterna è facoltativa.

- **Sintesi delle decisioni** in un blocco unico (decisioni + ledger + criteri di accettazione).
- **Handoff automatico**: sintesi in `BRIEF.md`/`PLAN.md`; profili emersi salvati in memoria.
- **Scope creep in corsa.** Requisiti nuovi non concordati → isolali, ri-griglia mirato, aggiorna sintesi, ri-valuta il rischio se necessario.
- **Feedback post-consegna.** Osserva cosa l'utente modifica; registra lo scarto come lezione (profili e taratura del gate).

## 9. Cosa non fare

Le tentazioni ricorrenti sono censite voce per voce nel campo `evasions` di `checklist.yaml`: leggile quando esegui il cancello. Le tre che ricorrono di più: valutare il rischio prima della mini-esplorazione (0.b); usare il «dimmi se cambio» come finta conferma (0.d); scivolare in «assumi e dichiara» quando il tetto si esaurisce con nodi ad alto costo aperti, invece di proporre di alzarlo (sez. 6).

## 10. Innesto nel workflow di progetto

Ponte tra **Briefing** e **Pianificazione**: dopo il mandato, prima del piano, per blindare lo scope. Coerente con "mai assumere silenziosamente": ogni ambiguità rilevante diventa domanda, assunzione dichiarata o blocker — mai scelta nascosta.

## Dichiarazione di caricamento

Ogni volta che una fase, una modalità o un passo rinvia a un file di questa skill, **l'output di quel passo si apre con una riga sola**:

`[caricato: <percorso del file>]`

Se il file non è stato aperto, la riga non si scrive — e il passo non è stato eseguito come previsto: apri il file e rifallo. Non scrivere la riga a memoria. La riga serve a chi legge: rende visibile, mentre il lavoro procede, se la skill sta operando sul contenuto reale o su una ricostruzione.

## Identità della copia installata

Alla domanda «che versione sei?», «qual è la tua versione?» o «sei aggiornata?» **apri `checklist.yaml` e riporta la riga che inizia con `IDENTITÀ:`**, per intero e alla lettera. Non dedurla, non ricostruirla, non citarla a memoria: il codice che contiene non è deducibile dal resto della skill, e riportarlo è la prova che il file è stato letto. Se non riesci ad aprire il file, dillo invece di rispondere.
