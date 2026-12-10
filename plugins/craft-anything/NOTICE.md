# NOTICE — provenienza e licenza

| Campo | Valore |
|---|---|
| Titolo | Skill `craft-anything` per ambiente Cowork — provenienza dei file e dichiarazione di licenza |
| Versione | 2.2.1 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Opera di origine

- Nome: Craft Anything
- Repository: https://github.com/storytold/craft-anything
- Commit di riferimento: `0d0d6c473154ec54cc3550659be63aab222e6d58` del 2026-12-03 (ramo predefinito, clone superficiale eseguito il 2026-12-04). Allineamento del 2026-12-07 al commit `92fb575e7288e8c63dfeae67f6d38f9d691130a5` (ramo predefinito in quella data, rilevato con `git ls-remote`): dei quattordici file riprodotti sono cambiati solo `README.md` (pacchetto Flatpak e versione minima di FreeBSD), `docs/tools.md` e `docs/tool-status.md` (312 strumenti; nuovi `web_openapi_export` e `project_ai_requests_show`), ricopiati senza modifiche; gli altri undici sono identici byte per byte.
- Versione dichiarata nel file `Cargo.toml` a quel commit: 0.7.0
- Titolarità dichiarata nel file `NOTICE` originale: "Copyright (c) 2026 ArtCraft Team and the Craft Anything contributors"
- Licenza: doppia, MIT oppure Apache License 2.0, a scelta del licenziatario. I testi integrali sono riprodotti senza modifiche nei file `LICENSE-MIT` e `LICENSE-APACHE` di questo pacchetto. Il file `NOTICE` originale è riprodotto in `references/originale/NOTICE`.

## Criterio di identificazione del repository

La richiesta nominava "craft anything" senza indicare l'organizzazione. La ricerca su GitHub ha restituito più repository con quel nome. È stato scelto `storytold/craft-anything` perché è l'opera originale: gli altri risultati si dichiarano copie speculari, derivazioni o integrazioni di quello (per esempio `Terry-9988/craft-anything`, "Mirror of storytold/craft-anything", e `saintedKyle/craft-anything-skill`, involucro attorno al motore originale).

## File riprodotti senza modifiche

I file seguenti sono copie identiche byte per byte dei file del repository al commit indicato. L'identità è verificabile con gli hash di `MANIFEST.md`.

| File nel pacchetto | File nel repository di origine |
|---|---|
| `LICENSE-APACHE` | `LICENSE-APACHE` |
| `LICENSE-MIT` | `LICENSE-MIT` |
| `references/originale/NOTICE` | `NOTICE` |
| `references/originale/README.md` | `README.md` |
| `references/originale/README.it.md` | `README.it.md` |
| `references/originale/SECURITY.md` | `SECURITY.md` |
| `references/originale/skill-originale.md` | `crates/setup/src/skill.md` |
| `references/originale/recovery.md` | `crates/setup/src/skill_recovery.md` |
| `references/originale/prompts-rs.txt` | `crates/mcp/src/prompts.rs` |
| `references/originale/docs/tools.md` | `docs/tools.md` |
| `references/originale/docs/tool-ids.md` | `docs/tool-ids.md` |
| `references/originale/docs/tool-status.md` | `docs/tool-status.md` |
| `references/originale/docs/claude-code.md` | `docs/claude-code.md` |
| `references/originale/docs/schemas/craft.schema.json` | `docs/schemas/craft.schema.json` |

Tre file hanno nel pacchetto un nome diverso da quello di origine, con contenuto invariato: `skill.md` diventa `skill-originale.md`, perché un secondo file di nome `skill.md` con propria intestazione YAML può essere scambiato per il punto di ingresso della skill su sistemi che non distinguono maiuscole e minuscole; `skill_recovery.md` diventa `recovery.md`, che è il nome con cui il programma stesso lo installa; `prompts.rs` diventa `prompts-rs.txt`, per usare un'estensione di testo comune.

## File nuovi

I file seguenti sono stati redatti per questo pacchetto e non provengono dal repository di origine: `SKILL.md`, `README.md`, `CHANGELOG.md`, `MANIFEST.md`, `NOTICE.md`, `references/ambiente-cowork.md`, `scripts/installa-aggiorna.sh`, `scripts/installa-aggiorna.ps1`, `scripts/verifica-ambiente.sh`.

Gli script di installazione non contengono codice dell'opera di origine: scaricano il programma dalla pagina dei rilasci del progetto al momento dell'uso. Il programma scaricato resta soggetto alle proprie licenze, i cui testi sono inclusi nei pacchetti del rilascio.

`SKILL.md` è un'opera derivata: i paragrafi 3, 4, 5, 6, 8 e 9 traducono e adattano in italiano il contenuto di `crates/setup/src/skill.md`, e il paragrafo 2 riprende la sezione "Responsible use" di `README.md`. Le modifiche consistono nella traduzione, nella riorganizzazione e nell'aggiunta delle indicazioni per l'ambiente Cowork. Questa dichiarazione adempie all'obbligo di segnalare le modifiche previsto dall'articolo 4, lettera b), della Apache License 2.0, per chi scelga tale licenza.

## Marchi

Il file `NOTICE` originale dichiara che il nome, il marchio denominativo e i loghi ArtCraft contenuti nella cartella `docs/brand/` del repository sono marchi dell'ArtCraft Team, non sono coperti dalla licenza del codice e sono disciplinati da `docs/brand/LICENSE-brand.txt`. Nessun file di quella cartella e nessuna immagine del repository sono inclusi in questo pacchetto. Le copie dei README conservano i riferimenti a tali immagini, che nel pacchetto risultano quindi non risolti. I nomi "Craft Anything" e "ArtCraft" sono usati qui al solo scopo di identificare l'opera di origine.

## Materiale di terzi non incluso

Il file `NOTICE` originale elenca caratteri tipografici, icone e librerie di terzi inclusi nel programma. Nessuno di essi è incluso in questo pacchetto, che non contiene né il programma né sue parti eseguibili.

## Assenza di affiliazione

Questo pacchetto non è prodotto, approvato o sostenuto dall'ArtCraft Team né dai contributori di Craft Anything. È distribuito senza garanzie, nei termini delle licenze sopra indicate.
