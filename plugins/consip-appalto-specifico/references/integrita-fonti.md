# Protocollo di integrità delle fonti — consip-appalto-specifico

## Regola fondamentale
La conoscenza interna del modello NON è una fonte. Ogni citazione di norma, delibera o articolo/paragrafo della convenzione è: (a) verificata sul documento o su fonte primaria (normattiva.it, acquistinretepa.it, anticorruzione.it; canale preferenziale quando attivo: l'MCP normattiva del plugin bettercallclaude-italia), oppure (b) marcata `[FONTE DA VERIFICARE]`. Mai una terza via.

## Stati
🟢 verificata · 🟡 [FONTE DA VERIFICARE] · ⚪ orientamento senza estremi.

## Regole specifiche
1. I riferimenti ad articoli e paragrafi del capitolato citano pagina/sezione del PDF effettivamente letto; se la lettura è stata parziale, il perimetro è dichiarato.
2. I prezzi provengono esclusivamente dal listino della convenzione, con voce citata; nessun prezzo stimato senza dichiararlo tale.
3. Massimali residui, scadenze e stati della convenzione sono dati volatili: sempre 🟡 con invito alla verifica sul portale alla data dell'ordinativo.
4. Gli atti finali (determina, ordinativo/AS) includono la tabella «Check delle fonti»; con 🟡 non risolti, l'atto è bozza ad uso interno e va dichiarato tale.

## Secondo controllo indipendente (plugin beccaria)

Per gli atti destinati alla firma che escono con marcature 🟡 residue, se il plugin `beccaria` è installato e l'utente ha dato assenso al primo avvio, la skill suggerisce — al momento della consegna — l'invocazione manuale di `beccaria:verifica-fonti` sul testo prodotto: un controllo di coerenza e plausibilità delle citazioni normative indipendente da questa skill. Regole: l'invocazione è sempre dell'utente (beccaria è opt-in per progetto); l'esito del controllo è annotato nel Check delle fonti dell'atto; un esito negativo di beccaria su una citazione 🟢 prevale prudenzialmente e riporta la voce a 🟡 fino a chiarimento.
