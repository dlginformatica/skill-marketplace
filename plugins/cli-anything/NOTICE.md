# NOTICE — Provenienza e modifiche

| Campo | Valore |
|---|---|
| Titolo | Avviso di provenienza della skill `cli-anything` per Cowork |
| Versione | 2.1.1 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Opera di origine

- Repository: https://github.com/HKUDS/CLI-Anything
- Commit: `34f519533bc175d2fe287ab8316b0dd99bb9cc43`, datato 2026-09-22T10:01:28+08:00, ramo predefinito, acquisito il 2026-12-04 con `git clone --depth 1`. Controllo del 2026-12-07 con `git ls-remote`: il ramo predefinito punta ancora allo stesso commit, quindi non ci sono novità a monte da recepire.
- Licenza: Apache License, Version 2.0; testo integrale nel file `LICENSE` di questa cartella, copia identica byte per byte del file `LICENSE` nella radice del repository
- Titolari: i contributori di CLI-Anything, come risultano dal repository di origine. Il repository non contiene un file `NOTICE` nella radice alla data del commit indicato.

## File riprodotti senza modifiche

I file seguenti sono copie identiche byte per byte degli originali. La corrispondenza si verifica confrontando gli hash SHA-256 in `MANIFEST.md` con quelli dei file di origine al commit indicato.

| File in questa skill | File di origine nel repository |
|---|---|
| `LICENSE` | `LICENSE` |
| `references/HARNESS.md` | `cli-anything-plugin/HARNESS.md` |
| `references/commands/cli-anything.md` | `cli-anything-plugin/commands/cli-anything.md` |
| `references/commands/refine.md` | `cli-anything-plugin/commands/refine.md` |
| `references/commands/test.md` | `cli-anything-plugin/commands/test.md` |
| `references/commands/validate.md` | `cli-anything-plugin/commands/validate.md` |
| `references/commands/list.md` | `cli-anything-plugin/commands/list.md` |
| `references/guides/auto-save-dry-run.md` | `cli-anything-plugin/guides/auto-save-dry-run.md` |
| `references/guides/filter-translation.md` | `cli-anything-plugin/guides/filter-translation.md` |
| `references/guides/mcp-backend.md` | `cli-anything-plugin/guides/mcp-backend.md` |
| `references/guides/preview-methodology.md` | `cli-anything-plugin/guides/preview-methodology.md` |
| `references/guides/pypi-publishing.md` | `cli-anything-plugin/guides/pypi-publishing.md` |
| `references/guides/session-locking.md` | `cli-anything-plugin/guides/session-locking.md` |
| `references/guides/skill-generation.md` | `cli-anything-plugin/guides/skill-generation.md` |
| `references/guides/timecode-precision.md` | `cli-anything-plugin/guides/timecode-precision.md` |
| `references/docs/PREVIEW_PROTOCOL.md` | `docs/PREVIEW_PROTOCOL.md` |
| `references/cli-hub-meta-skill.md` | `cli-hub-meta-skill/SKILL.md` (rinominato; contenuto invariato) |
| `scripts/repl_skin.py` | `cli-anything-plugin/repl_skin.py` |
| `scripts/preview_bundle.py` | `cli-anything-plugin/preview_bundle.py` |
| `scripts/skill_generator.py` | `cli-anything-plugin/skill_generator.py` |
| `scripts/templates/SKILL.md.template` | `cli-anything-plugin/templates/SKILL.md.template` |

La disposizione in `references/` e `scripts/` ricalca quella adottata dall'installatore della skill per Codex presente nel repository di origine (`codex-skill/scripts/install.sh`).

## File nuovi, non presenti nell'opera di origine

| File | Natura |
|---|---|
| `SKILL.md` | Opera derivata: instradamento in lingua italiana verso la metodologia di origine, redatto prendendo a riferimento `codex-skill/SKILL.md` e `cli-anything-plugin/commands/*.md` |
| `references/ambiente-cowork.md` | Testo nuovo: adattamenti all'ambiente Cowork |
| `scripts/cli-anything-bootstrap.sh` | Codice nuovo (dalla versione 2.0): risoluzione automatica delle dipendenze su Linux e macOS |
| `scripts/cli-anything-bootstrap.ps1` | Codice nuovo (dalla versione 2.0): risoluzione automatica delle dipendenze su Windows |
| `CHANGELOG.md` | Testo nuovo (dalla versione 2.0): registro delle modifiche |
| `README.md` | Testo nuovo: descrizione del pacchetto |
| `NOTICE.md` | Testo nuovo: il presente avviso |
| `MANIFEST.md` | Testo nuovo: elenco dei file con dimensioni e hash |

## Software di terzi scaricato in esecuzione

Gli script di bootstrap non contengono codice di terzi, ma ne scaricano durante l'esecuzione. Nessuno di questi componenti è incluso nel pacchetto.

| Componente | Fonte | Quando |
|---|---|---|
| Pacchetti Python `pip`, `setuptools`, `wheel`, `click`, `prompt_toolkit`, `jinja2`, `pytest`, `cli-anything-hub` e quelli indicati con `--pip` | Indice PyPI configurato nell'ambiente | Sempre, se mancanti |
| `uv` (Astral) | https://github.com/astral-sh/uv/releases/latest, con verifica della somma di controllo SHA-256 pubblicata nella stessa release | Soltanto se manca un Python adeguato o il modulo `venv` e il gestore di pacchetti non può provvedere |
| Interprete Python gestito | Scaricato da `uv` | Come sopra |
| Pacchetti di sistema (Python, git, software di destinazione) | Archivi del gestore di pacchetti del sistema (`apt-get`, `dnf`, `yum`, `zypper`, `pacman`, `apk`, `brew`, `winget`) | Se mancanti e se i privilegi lo consentono |

Ciascun componente è soggetto alla propria licenza.

## Dichiarazione ai sensi della licenza Apache-2.0, sezione 4

Questo pacchetto ridistribuisce parti dell'opera di origine insieme a una copia della licenza (sezione 4, lettera a). I file riprodotti non sono stati modificati; i file nuovi sono identificati nella tabella precedente come tali (sezione 4, lettera b). Nei file riprodotti sono conservati tutti gli avvisi di attribuzione presenti nell'originale (sezione 4, lettera c). L'uso dei nomi "CLI-Anything" e "CLI-Hub" ha il solo scopo di descrivere l'origine dell'opera (sezione 6) e non implica approvazione da parte dei titolari.
