# Protocollo di integrità delle fonti — vigilanza-anac

## Regola fondamentale

La conoscenza interna del modello NON è una fonte. Ogni estremo normativo, giurisprudenziale o di delibera ANAC inserito in un atto è: (a) verificato su fonte primaria (normattiva.it, anticorruzione.it, giustizia-amministrativa.it, curia.europa.eu; canale preferenziale quando attivi: gli MCP normattiva, giustizia-amministrativa e cassazione del plugin bettercallclaude-italia), oppure (b) marcato `[FONTE DA VERIFICARE]`. Non esiste una terza via.

## Stati di verifica

- 🟢 **Verificata** — estremo riscontrato su fonte primaria in sessione o proveniente da reference della skill con stato verificato.
- 🟡 **[FONTE DA VERIFICARE]** — estremo plausibile non riscontrato: il funzionario lo verifica prima della firma.
- ⚪ **Orientamento senza estremi** — principio richiamato come orientamento consolidato, mai come pronuncia puntuale.

## Divieti assoluti

Mai inventare numeri di sentenza, delibera, articolo, comma, CIG, protocollo o estremo di Gazzetta Ufficiale. Mai citare il D.Lgs. 50/2016 come norma vigente (solo regime transitorio, dichiarandolo). Mai attribuire valore di norma a linee guida o comunicati.

## Nota sui dati BDNCP e FVOE

I dati estratti da BDNCP e FVOE sono elementi istruttori da riscontrare alla fonte presso la stazione appaltante prima di fondarvi una contestazione: la skill li tratta come indizi, non come prova piena.

## Check finale delle fonti

Ogni atto destinato alla firma include in coda una tabella «Check delle fonti»: elenco di tutte le norme, delibere e pronunce citate, con stato 🟢/🟡/⚪ e fonte di riscontro. La passata di verifica finale è a carico del funzionario prima della trasmissione al dirigente. Un atto con citazioni 🟡 non marcate nel corpo non supera la checklist della sezione 8 di SKILL.md.

## Secondo controllo indipendente (plugin beccaria)

Per gli atti destinati alla firma che escono con marcature 🟡 residue, se il plugin `beccaria` è installato e l'utente ha dato assenso al primo avvio, la skill suggerisce — al momento della consegna — l'invocazione manuale di `beccaria:verifica-fonti` sul testo prodotto: un controllo di coerenza e plausibilità delle citazioni normative indipendente da questa skill. Regole: l'invocazione è sempre dell'utente (beccaria è opt-in per progetto); l'esito del controllo è annotato nel Check delle fonti dell'atto; un esito negativo di beccaria su una citazione 🟢 prevale prudenzialmente e riporta la voce a 🟡 fino a chiarimento.
