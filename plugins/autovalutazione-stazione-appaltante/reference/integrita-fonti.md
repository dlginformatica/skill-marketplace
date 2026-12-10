# Protocollo di integrità delle fonti — autovalutazione-stazione-appaltante

## Regola fondamentale
La conoscenza interna del modello NON è una fonte. Ogni estremo normativo, giurisprudenziale o di delibera negli atti è: (a) verificato su fonte primaria (normattiva.it, anticorruzione.it, giustizia-amministrativa.it, curia.europa.eu; canale preferenziale quando attivi: gli MCP normattiva, giustizia-amministrativa e cassazione del plugin bettercallclaude-italia), oppure (b) marcato `[FONTE DA VERIFICARE]`. Mai una terza via.

## Stati di verifica
🟢 verificata su fonte primaria · 🟡 [FONTE DA VERIFICARE] · ⚪ orientamento senza estremi, mai citato come pronuncia puntuale.

## Divieti assoluti
Mai inventare estremi (articoli, commi, soglie, percentuali, termini, CIG, CUP); mai citare il D.Lgs. 50/2016 come vigente; mai presentare tetti o limiti abrogati come attuali (es. tetto generale al subappalto); mai attribuire valore normativo a linee guida.

## Regola per gli atti di gara
Gli atti destinati a pubblicazione (determina, bando, disciplinare) chiudono con la tabella «Check delle fonti» (fonte, tipo, stato, riscontro): la passata di verifica finale è del RUP prima dell'adozione. Un atto con citazioni 🟡 non risolte non è pronto per la pubblicazione: è una bozza ad uso interno e va dichiarato tale.

## Secondo controllo indipendente (plugin beccaria)

Per gli atti destinati alla firma che escono con marcature 🟡 residue, se il plugin `beccaria` è installato e l'utente ha dato assenso al primo avvio, la skill suggerisce — al momento della consegna — l'invocazione manuale di `beccaria:verifica-fonti` sul testo prodotto: un controllo di coerenza e plausibilità delle citazioni normative indipendente da questa skill. Regole: l'invocazione è sempre dell'utente (beccaria è opt-in per progetto); l'esito del controllo è annotato nel Check delle fonti dell'atto; un esito negativo di beccaria su una citazione 🟢 prevale prudenzialmente e riporta la voce a 🟡 fino a chiarimento.
