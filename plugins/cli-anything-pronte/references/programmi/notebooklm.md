# NotebookLM (`notebooklm`)

**A che cosa serve.** Elenca taccuini, aggiunge fonti, pone domande e scarica i risultati di NotebookLM.

| Voce | Valore |
|---|---|
| Comando | `cli-anything-notebooklm` |
| Serve | Comando `notebooklm` (pacchetto notebooklm-py) con accesso già eseguito |
| Piattaforme | tutte |
| Uscita JSON | `cli-anything-notebooklm --json <sottocomando>` (l'opzione va prima del sottocomando) |
| Collaudo del 28 dicembre 2026 | installazione riuscita e comando avviato su Linux; 21 prove unitarie d'origine, nessuna fallita. Prove eseguite senza il programma reale e senza rete. |

**Avvio.** `python scripts/cli_pronte.py installa notebooklm`, poi `python scripts/cli_pronte.py esegui notebooklm -- <argomenti>`. Le istruzioni d'installazione del testo d'origine (`pip install …`, `git clone`, `npx skills add`) non vanno seguite: puntano a pacchetti assenti da PyPI, vecchi o non bloccati.

**Attenzione**

- Le fonti caricate vanno a Google.
- L'integrazione è dichiarata sperimentale dagli autori.

**Comandi che chiedono prima la conferma dell'utente**

`source add-url`.

**Comandi realmente presenti** (rilevati dal programma installato; fanno fede rispetto al testo d'origine)

- `artifact`: `generate-report`, `list`
- `auth`: `check`, `login`, `status`
- `chat`: `ask`, `history`
- `download`: `report`
- `notebook`: `create`, `list`, `summary`
- `repl`
- `share`: `status`
- `source`: `add-url`, `list`

---

## Testo d'origine (inglese, non modificato)

Da `skills/cli-anything-notebooklm/SKILL.md` di HKUDS/CLI-Anything, commit `34f5195`, licenza Apache-2.0. In caso di contrasto prevale la parte italiana.

````markdown
---
name: "cli-anything-notebooklm"
description: Experimental NotebookLM harness for listing notebooks, managing sources, asking questions, generating artifacts, and downloading outputs through an installed notebooklm CLI.
---

# cli-anything-notebooklm

Experimental NotebookLM harness for CLI-Anything.

## Installation

This package is intended to be installed from the harness directory:

```bash
cd notebooklm/agent-harness
python3 -m pip install -e .
```

Install the upstream NotebookLM CLI if needed:

```bash
python3 -m pip install --user 'notebooklm-py[browser]'
python3 -m playwright install chromium
```

## Requirements

- `notebooklm` command installed locally
- Valid local NotebookLM login session

## Usage

### Basic Commands

```bash
# Show help
cli-anything-notebooklm --help

# Start with a notebook context
cli-anything-notebooklm --notebook nb_123 source list

# Prefer JSON for agent use
cli-anything-notebooklm --json notebook list
```

## Command Groups

| Group | Purpose |
| --- | --- |
| `auth` | login and auth validation |
| `notebook` | notebook list, create, summary |
| `source` | source listing and URL add |
| `chat` | ask questions and inspect history |
| `artifact` | list and generate artifacts |
| `download` | fetch generated outputs |
| `share` | inspect sharing state |

## Agent Workflow

1. Check auth with `cli-anything-notebooklm auth status`
2. Discover notebook IDs with `cli-anything-notebooklm --json notebook list`
3. Use explicit `--notebook` for follow-up commands
4. Prefer `--json` only where the upstream `notebooklm` command supports it

## Agent Guidance

- Prefer explicit notebook IDs with `--notebook`.
- Use `--json` for machine-readable output only on commands that support it upstream.
- Treat this harness as experimental and unofficial.
- Do not expose auth files or cookies in logs.
- NotebookLM is a Google product; this harness is unofficial and not affiliated with Google.

## References

- CLI-Anything: https://github.com/HKUDS/CLI-Anything
- CLI-Anything HARNESS.md: https://github.com/HKUDS/CLI-Anything/blob/main/cli-anything-plugin/HARNESS.md
- notebooklm-py: https://github.com/teng-lin/notebooklm-py
- Google NotebookLM help: https://support.google.com/notebooklm/answer/16206563
````
