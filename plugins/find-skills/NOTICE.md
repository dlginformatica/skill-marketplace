# NOTICE — Provenienza e modifiche

| Campo | Valore |
|---|---|
| Titolo | Avviso di provenienza della skill `find-skills` per Cowork |
| Versione | 1.1.0 |
| Data | 2026-12-07 (prima edizione 2026-12-06) |
| Autori | Adattamento Cowork redatto con Claude per DLG |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Opera di origine

- Repository: https://github.com/vercel-labs/skills
- Commit: `71e158fd4abf3aa2f1c9d51d06e83d74a1cfa862`, datato 2026-12-04T03:27:36+00:00, ramo predefinito, acquisito il 2026-12-06 con `git clone --depth 1`
- Versione del pacchetto al commit indicato: `skills` 1.10.1 (campo `version` di `package.json`)
- Skill di origine: `find-skills`, file `skills/find-skills/SKILL.md`, unico file della sua cartella
- Licenza: MIT; testo integrale nel file `LICENSE` di questa cartella, copia identica byte per byte del file `LICENSE` nella radice del repository
- Titolare indicato nella licenza: "Copyright (c) 2026 Vercel, Inc."

## File riprodotti senza modifiche

I file seguenti sono copie identiche byte per byte degli originali. La corrispondenza si verifica confrontando gli hash SHA-256 in `MANIFEST.md` con quelli dei file di origine al commit indicato.

| File in questa skill | File di origine nel repository |
|---|---|
| `LICENSE` | `LICENSE` |
| `FIND-SKILLS.md` | `skills/find-skills/SKILL.md` (rinominato; contenuto invariato) |
| `references/originale/README.md` | `README.md` |
| `references/originale/docs/agents.md` | `docs/agents.md` |
| `references/originale/docs/api.md` | `docs/api.md` |
| `references/originale/docs/commands.md` | `docs/commands.md` |
| `references/originale/docs/creating-skills.md` | `docs/creating-skills.md` |
| `references/originale/docs/troubleshooting.md` | `docs/troubleshooting.md` |

Il file di istruzioni di origine è stato rinominato da `SKILL.md` a `FIND-SKILLS.md` perché il formato delle skill ammette un solo `SKILL.md`, qui occupato dal punto di ingresso in italiano. La sua intestazione YAML (nome `find-skills`) è quella originale e non ha effetto sull'attivazione di questa skill.

I documenti di `references/originale/` conservano fra loro la posizione relativa che hanno nel repository, sicché i collegamenti reciproci fra `README.md` e `docs/` restano validi. Due collegamenti relativi di questi documenti non si risolvono nel pacchetto: quello di `references/originale/README.md` al file `LICENSE`, che qui si trova nella radice della skill, e quello di `references/originale/docs/api.md` alla cartella `__snapshots__/tsnapi` del repository, non inclusa.

## File nuovi, non presenti nell'opera di origine

| File | Natura |
|---|---|
| `SKILL.md` | Opera derivata: attivazione e instradamento in lingua italiana verso le istruzioni di origine; fasi di verifica di convertibilità, conversione e consegna, assenti nell'origine |
| `references/ambiente-cowork.md` | Testo nuovo: adattamenti all'ambiente Cowork; le indicazioni sulla telemetria e sull'API di ricerca riassumono `docs/troubleshooting.md` e `src/sources/search.ts` del repository di origine al commit indicato |
| `references/criteri-convertibilita.md` | Testo nuovo: criteri per il verdetto di convertibilità |
| `references/procedura-conversione.md` | Testo nuovo: procedura di conversione e di consegna |
| `scripts/find-skills-bootstrap.sh` | Codice nuovo: preparazione automatica dell'ambiente Linux o macOS |
| `scripts/converti_skill.py` | Codice nuovo: ricerca, acquisizione, controlli prima e dopo la conversione, confezionamento. Il sottocomando `cerca` riproduce in Python la logica di interrogazione e di ripiego sui termini parziali di `src/sources/search.ts`; le regole di validità di nome, descrizione e intestazione riprendono quelle dello strumento di validazione della skill `skill-creator` di Anthropic |
| `README.md` | Testo nuovo: descrizione del pacchetto, limiti e deroghe |
| `NOTICE.md` | Testo nuovo: il presente avviso |
| `MANIFEST.md` | Testo nuovo: elenco dei file con dimensioni e hash |

## Parti dell'opera di origine non incluse

Il pacchetto non contiene il codice della riga di comando `skills` né alcun componente di terze parti in esso incorporato: restano nel pacchetto npm `skills`, che lo script di preparazione acquisisce dalla fonte ufficiale. Per questa ragione il file `ThirdPartyNoticeText.txt` del repository di origine non è riprodotto. Non sono inclusi il codice sorgente (`src/`), le prove (`tests/`, `e2e/`), gli script di sviluppo e il file `AGENTS.md`.

## Software scaricato dagli script

| Software | Fonte | Verifica |
|---|---|---|
| Node.js, soltanto se quello presente manca o è precedente alla versione 22.20.0 | `https://nodejs.org/dist/latest-v24.x` | SHA-256 confrontato con `SHASUMS256.txt` della stessa fonte |
| Pacchetto npm `skills`, ultima versione pubblicata | `https://registry.npmjs.org` | Verifica di integrità di npm; script di installazione delle dipendenze disattivati |
| Repository o archivio della skill da esaminare | Indirizzo indicato dall'utente o risultante dalla ricerca | Nessuna esecuzione; contenuto esaminato in quarantena dai controlli prima della conversione |

Questo software non fa parte del pacchetto ed è soggetto alle rispettive licenze.
