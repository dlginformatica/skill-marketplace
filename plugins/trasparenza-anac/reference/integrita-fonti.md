# Protocollo di integrità delle fonti — trasparenza-anac

## Regola fondamentale

La conoscenza interna del modello NON è una fonte. Ogni estremo normativo, di delibera o giurisprudenziale negli atti è: (a) verificato su fonte primaria (normattiva.it, anticorruzione.it, gpdp.it, giustizia-amministrativa.it; canale preferenziale quando attivi: gli MCP normattiva e giustizia-amministrativa del plugin bettercallclaude-italia), oppure (b) marcato `[FONTE DA VERIFICARE]`. Mai una terza via.

## Stati di verifica

🟢 verificata su fonte primaria · 🟡 [FONTE DA VERIFICARE] — plausibile ma non riscontrata · ⚪ orientamento senza estremi, mai citato come pronuncia puntuale.

## Divieti assoluti

Mai inventare estremi (numeri di delibera, articoli, commi, importi sanzionatori, soglie); mai presentare dosimetrie o prassi interne come diritto vigente; mai attribuire a un articolo del D.Lgs. 33/2013 una rubrica non riscontrata sul testo.

## Esiti automatici (TrasparenzAI, PUT, crawler)

Gli esiti delle analisi automatiche dei siti istituzionali sono **indizi istruttori**, non accertamenti: prima di qualsiasi contestazione il funzionario verifica manualmente la pagina, conserva lo screenshot datato e annota l'URL esatto. Un falso negativo del crawler (dato presente ma non rilevato) contestato all'ente espone l'Autorità a smentita immediata.

## Check finale delle fonti

Ogni atto destinato alla firma chiude con la tabella «Check delle fonti» (fonte, tipo, stato, riscontro). Atti con citazioni 🟡 non marcate nel corpo non superano la checklist della sezione 8 di SKILL.md.

## Secondo controllo indipendente (plugin beccaria)

Per gli atti destinati alla firma che escono con marcature 🟡 residue, se il plugin `beccaria` è installato e l'utente ha dato assenso al primo avvio, la skill suggerisce — al momento della consegna — l'invocazione manuale di `beccaria:verifica-fonti` sul testo prodotto: un controllo di coerenza e plausibilità delle citazioni normative indipendente da questa skill. Regole: l'invocazione è sempre dell'utente (beccaria è opt-in per progetto); l'esito del controllo è annotato nel Check delle fonti dell'atto; un esito negativo di beccaria su una citazione 🟢 prevale prudenzialmente e riporta la voce a 🟡 fino a chiarimento.
