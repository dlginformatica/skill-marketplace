# Filtri dell'archivio «Consulta i documenti» di anticorruzione.it

Verificato al: 2026-12-07. I nomi e gli ID dei filtri cambiano quando il sito li cambia: la fonte di verità è `python3 anac_kb.py tassonomia --aggiorna --salva tassonomia.json`. Se il risultato differisce da questa tabella, prevale il risultato e la tabella va aggiornata nella release successiva.

| Opzione | Parametro del sito | Valori ed esempi |
|---|---|---|
| `--tipologia` | `type` | Delibere, Linee Guida, Comunicati del Presidente, Pareri precontenzioso, Pareri normativa, Bandi tipo, Regolamenti, Determinazioni, Piani Nazionali Anticorruzione, Orientamenti, Prezzi di riferimento, Relazioni annuali, Segnalazione a Gov e Parl, Audizioni, Atti a firma del Presidente, Protocolli d'intesa e convenzioni, Protocolli di vigilanza collaborativa, Relazioni di vigilanza collaborativa, Provvedimenti d'ordine, Misure sanzionatorie, Misure straordinarie, Lodi, Comunicati della Camera arbitrale, Comunicati del Presidente della Camera Arbitrale, Archiviazioni, Atti di constatazione, Normativa, Osservatorio normativo, Pubblicazioni e rapporti, Piani di riordino, Direttive programmatiche, Eventi/Interventi, Altro |
| `--anno` | `year` | dal 1999 all'anno corrente (anno del documento) |
| `--dal`, `--al` | `modifiedFrom`, `modifiedTo` | AAAA-MM-GG; se ne manca uno si completa da solo |
| `--argomento` | `argument` | Anticorruzione, Contratti pubblici, Trasparenza |
| `--categoria` | `category` | Vigilanza, Regolazione, Precontenzioso, Prevenzione, Whistleblowing, Formazione, Modulistica, Servizi online, Servizi offline, Società Organismi di Attestazione, Camera Arbitrale, Consultazioni on line, Emergenza Covid-19, Organismi Indipendenti Valutazione, Relazioni internazionali, Relazioni istituzionali, Unità Operativa Speciale, Altro |
| `--destinatari` | `recipients` | Amministrazioni Pubbliche, Cittadini, Imprese |
| `--q` | `q` | testo libero; cerca in titolo e abstract |
| `--modo` | `searchType` | `or` (almeno una parola, default), `and` (tutte), `exact` (frase esatta) |
| `--allegati` | `includeDocuments=true` | estende la ricerca del testo agli allegati: con `--q pantouflage` i risultati passano da 1 a 13 |


---

IDENTITÀ: anac-kb v1.1.0 — codice 0C1629 — gate 2026-12-07
