# n8n (`n8n`)

**A che cosa serve.** Gestisce flussi, esecuzioni, credenziali e variabili di n8n.

| Voce | Valore |
|---|---|
| Comando | `cli-anything-n8n` |
| Serve | Server n8n 1.0 o successivo e chiave API |
| Piattaforme | tutte |
| Variabili d'ambiente lette | `N8N_API_KEY`, `N8N_BASE_URL`, `N8N_TIMEOUT` |
| Uscita JSON | `cli-anything-n8n --json <sottocomando>` (l'opzione va prima del sottocomando) |
| Collaudo del 28 dicembre 2026 | installazione riuscita e comando avviato su Linux; 91 prove unitarie d'origine, nessuna fallita. Prove eseguite senza il programma reale e senza rete. |

**Avvio.** `python scripts/cli_pronte.py installa n8n`, poi `python scripts/cli_pronte.py esegui n8n -- <argomenti>`. Le istruzioni d'installazione del testo d'origine (`pip install …`, `git clone`, `npx skills add`) non vanno seguite: puntano a pacchetti assenti da PyPI, vecchi o non bloccati.

**Attenzione**

- Attivare un flusso fa partire azioni reali.

**Comandi che chiedono prima la conferma dell'utente**

`credential create`, `credential delete`, `credential transfer`, `execution delete`, `execution retry`, `tag delete`, `template deploy`, `variable delete`, `variable update`, `workflow activate`, `workflow bulk-activate`, `workflow bulk-deactivate`, `workflow deactivate`, `workflow delete`, `workflow patch`, `workflow restore-all`, `workflow test`, `workflow transfer`, `workflow update`, `workflow versions prune`, `workflow versions rollback`.

**Comandi realmente presenti** (rilevati dal programma installato; fanno fede rispetto al testo d'origine)

- `completions`, `expression`, `health`, `status`
- `config`: `set`, `show`, `test`
- `credential`: `create`, `delete`, `schema`, `transfer`
- `execution`: `delete`, `errors`, `get`, `list`, `retry`, `watch`
- `node`: `info`, `search`
- `tag`: `create`, `delete`, `get`, `list`, `update`
- `template`: `deploy`, `get`, `search`
- `variable`: `create`, `delete`, `list`, `update`
- `workflow`: `activate`, `autofix`, `backup-all`, `bulk-activate`, `bulk-deactivate`, `create`, `deactivate`, `delete`, `diff`, `export`, `get`, `import`, `list`, `patch`, `patterns`, `restore-all`, `scaffold`, `search`, `set-tags`, `tags`, `test`, `transfer`, `update`, `validate`
- `workflow versions`: `diff`, `list`, `prune`, `rollback`, `show`, `stats`

---

## Testo d'origine (inglese, non modificato)

Da `skills/cli-anything-n8n/SKILL.md` di HKUDS/CLI-Anything, commit `34f5195`, licenza Apache-2.0. In caso di contrasto prevale la parte italiana.

````markdown
---
name: "cli-anything-n8n"
description: >-
  Command-line interface for n8n workflow automation platform.
  Manages workflows, executions, credentials, variables, and tags.
  Based on n8n Public API v1.1.1 (n8n >= 1.0.0).
---

# cli-anything-n8n

CLI harness for n8n workflow automation — built with the CLI-Anything pattern.
Verified against n8n OpenAPI spec v1.1.1.

## Installation

```bash
pip install cli-anything-n8n
```

## Configuration

```bash
cli-anything-n8n config set base_url https://your-n8n-instance.com
cli-anything-n8n config set api_key your-api-key

# Or environment variables
export N8N_BASE_URL=https://your-n8n-instance.com
export N8N_API_KEY=your-api-key
export N8N_TIMEOUT=60  # optional, default 30s
```

## Command Groups

| Group | Commands |
|-------|----------|
| workflow | list, get, create, update, delete, activate, deactivate, tags, set-tags, transfer |
| execution | list, get, delete, retry |
| credential | create, delete, schema, transfer |
| variable | list, create, update, delete |
| tag | list, get, create, update, delete |
| config | show, set |

## For AI Agents

- Always use `--json` flag for structured output
- Use `@file.json` to pass complex JSON from files
- Check return codes: 0 = success, non-zero = error
- All IDs are strings, not integers
- API key is always masked in `config show` output
- Not available in public API: data tables, credential listing, execution stop
````
