# NOTICE — Provenienza e modifiche

| Campo | Valore |
|---|---|
| Titolo | Avviso di provenienza della skill `rea` per Cowork |
| Versione | 1.2.0 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Opera di origine

- Repository: https://github.com/morluto/rea
- Commit: `d0e94a19e1f76f083493db4ec04427ae0aa92436`, datato 2026-12-04T09:18:23+08:00, ramo predefinito, acquisito il 2026-12-04 con `git clone --depth 1`
- Versione del pacchetto al commit indicato: `rea-agents` 7.0.0 (campo `version` di `package.json`); versione dichiarata nei metadati della skill di origine: `63`
- Licenza: MIT; testo integrale nel file `LICENSE` di questa cartella, copia identica byte per byte del file `LICENSE` nella radice del repository
- Titolare indicato nella licenza: "Copyright (c) 2026 morluto"

## File riprodotti senza modifiche

I file seguenti sono copie identiche byte per byte degli originali. La corrispondenza si verifica confrontando gli hash SHA-256 in `MANIFEST.md` con quelli dei file di origine al commit indicato.

| File in questa skill | File di origine nel repository |
|---|---|
| `LICENSE` | `LICENSE` |
| `DISCLAIMER.md` | `DISCLAIMER.md` |
| `REA.md` | `.agents/skills/reverse-engineer-anything/SKILL.md` (rinominato; contenuto invariato) |
| `references/android-applications.md` | `.agents/skills/reverse-engineer-anything/references/android-applications.md` |
| `references/connection-and-recovery.md` | `.agents/skills/reverse-engineer-anything/references/connection-and-recovery.md` |
| `references/desktop-build.md` | `.agents/skills/reverse-engineer-anything/references/desktop-build.md` |
| `references/environments.md` | `.agents/skills/reverse-engineer-anything/references/environments.md` |
| `references/evidence-workflows.md` | `.agents/skills/reverse-engineer-anything/references/evidence-workflows.md` |
| `references/javascript-applications.md` | `.agents/skills/reverse-engineer-anything/references/javascript-applications.md` |
| `references/native-and-artifacts.md` | `.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md` |
| `references/runtime-observation.md` | `.agents/skills/reverse-engineer-anything/references/runtime-observation.md` |
| `references/docs/supported-targets.md` | `docs/reference/supported-targets.md` |

Il file di istruzioni di origine è stato rinominato da `SKILL.md` a `REA.md` perché il formato delle skill ammette un solo `SKILL.md` nella radice, qui occupato dal punto di ingresso in italiano. La collocazione nella radice conserva la validità dei suoi collegamenti relativi verso `references/`. L'intestazione YAML di `REA.md` (nome `reverse-engineer-anything`) è quella originale e non ha effetto sull'attivazione di questa skill.

I collegamenti relativi contenuti in `references/docs/supported-targets.md` puntano a documenti del repository di origine non inclusi in questo pacchetto.

## File nuovi, non presenti nell'opera di origine

| File | Natura |
|---|---|
| `SKILL.md` | Opera derivata: attivazione, condizioni di uso lecito e instradamento in lingua italiana verso le istruzioni di origine; le condizioni di uso lecito riassumono `DISCLAIMER.md` |
| `references/ambiente-cowork.md` | Testo nuovo: adattamenti all'ambiente Cowork; le indicazioni su installazione e registrazione riassumono `docs/getting-started/installation.md` e `docs/getting-started/client-configuration.md` del repository di origine al commit indicato |
| `scripts/rea-bootstrap.sh` | Codice nuovo: preparazione automatica dell'ambiente Linux o macOS |
| `scripts/rea-bootstrap.ps1` | Codice nuovo: preparazione del computer Windows dell'utente |
| `CHANGELOG.md` | Testo nuovo: variazioni rispetto alla versione precedente |
| `README.md` | Testo nuovo: descrizione del pacchetto |
| `NOTICE.md` | Testo nuovo: il presente avviso |
| `MANIFEST.md` | Testo nuovo: elenco dei file con dimensioni e hash |

## Parti dell'opera di origine non incluse

Il pacchetto non contiene il codice di REA né alcun componente di terze parti in esso incorporato: il server MCP, la riga di comando, i bridge verso i motori di analisi e le dipendenze restano nel pacchetto npm `rea-agents`, che l'utente acquisisce separatamente dalla fonte ufficiale. Per questa ragione il file `THIRD_PARTY_NOTICES.md` del repository di origine non è riprodotto.

## Software scaricato dagli script

Gli script in `scripts/` non contengono software di terzi: lo scaricano al momento dell'uso dalle fonti seguenti, ciascuno con la propria licenza, che l'utente accetta usandolo.

| Software | Fonte | Verifica eseguita dallo script |
|---|---|---|
| Node.js | `https://nodejs.org/dist/latest-v24.x/` | SHA-256 confrontato con `SHASUMS256.txt` della stessa cartella |
| `rea-agents` e dipendenze | Registro npm configurato, di norma `https://registry.npmjs.org/` | Integrità verificata da npm; script di installazione delle dipendenze disattivati |
| Eclipse Temurin JDK 25 | `https://api.adoptium.net/` | SHA-256 dichiarato dalla stessa interfaccia |
| Ghidra | Release ufficiali di `https://github.com/NationalSecurityAgency/ghidra` | SHA-256 dichiarato da GitHub per l'archivio; versione ammessa 12.x (>=12.2) |
| Node.js su Windows | `winget`, pacchetto `OpenJS.NodeJS.LTS` | Verifiche proprie di `winget` |

## Dichiarazione ai sensi della licenza MIT

La licenza MIT consente l'uso, la copia, la modifica e la distribuzione dell'opera a condizione che l'avviso di copyright e l'avviso di autorizzazione siano inclusi in tutte le copie o in parti sostanziali dell'opera. Questo pacchetto adempie alla condizione includendo il file `LICENSE` invariato. L'opera di origine è fornita "così com'è", senza garanzie, come stabilito dalla licenza. L'uso dei nomi "REA" e "Reverse Engineer Anything" ha il solo scopo di descrivere l'origine dell'opera e non implica approvazione da parte del titolare.

## Avvertenza sulle fonti ufficiali

Il README del repository di origine avverte che REA va acquisito soltanto da https://github.com/morluto/rea, da https://rea.tools/ o dal pacchetto npm `rea-agents`, e che un nome di repository simile o un README copiato non dimostrano l'ufficialità di uno scaricamento. Questo pacchetto è un adattamento non ufficiale delle sole istruzioni e non sostituisce tali fonti.
