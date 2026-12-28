# AnyGen (`anygen`)

**A che cosa serve.** Genera presentazioni, documenti e altri contenuti con il servizio AnyGen.

| Voce | Valore |
|---|---|
| Comando | `cli-anything-anygen` |
| Serve | Chiave ANYGEN_API_KEY |
| Piattaforme | tutte |
| Uscita JSON | `cli-anything-anygen --json <sottocomando>` (l'opzione va prima del sottocomando) |
| Collaudo del 28 dicembre 2026 | installazione riuscita e comando avviato su Linux; 40 prove unitarie d'origine, nessuna fallita. Prove eseguite senza il programma reale e senza rete. |

**Avvio.** `python scripts/cli_pronte.py installa anygen`, poi `python scripts/cli_pronte.py esegui anygen -- <argomenti>`. Le istruzioni d'installazione del testo d'origine (`pip install …`, `git clone`, `npx skills add`) non vanno seguite: puntano a pacchetti assenti da PyPI, vecchi o non bloccati.

**Attenzione**

- Servizio esterno a consumo.

**Correzioni al testo d'origine**

- I comandi `project new` e `project info` non esistono: i gruppi reali sono `task`, `file`, `config` e `session`.

**Comandi che chiedono prima la conferma dell'utente**

`config delete`.

**Comandi realmente presenti** (rilevati dal programma installato; fanno fede rispetto al testo d'origine)

- `config`: `delete`, `get`, `path`, `set`
- `file`: `upload`
- `session`: `history`, `redo`, `status`, `undo`
- `task`: `create`, `download`, `list`, `poll`, `prepare`, `run`, `status`, `thumbnail`

---

## Testo d'origine (inglese, non modificato)

Da `skills/cli-anything-anygen/SKILL.md` di HKUDS/CLI-Anything, commit `34f5195`, licenza Apache-2.0. In caso di contrasto prevale la parte italiana.

````markdown
---
name: "cli-anything-anygen"
description: >-
  Command-line interface for Anygen - A stateful command-line interface for AnyGen OpenAPI — generate professional slides, documents, webs...
---

# cli-anything-anygen

A stateful command-line interface for AnyGen OpenAPI — generate professional slides, documents, websites, diagrams, and more from natural language prompts. Designed for AI agents and power users.

## Installation

This CLI is installed as part of the cli-anything-anygen package:

```bash
pip install cli-anything-anygen
```

**Prerequisites:**
- Python 3.10+
- anygen must be installed on your system


## Usage

### Basic Commands

```bash
# Show help
cli-anything-anygen --help

# Start interactive REPL mode
cli-anything-anygen

# Create a new project
cli-anything-anygen project new -o project.json

# Run with JSON output (for agent consumption)
cli-anything-anygen --json project info -p project.json
```

### REPL Mode

When invoked without a subcommand, the CLI enters an interactive REPL session:

```bash
cli-anything-anygen
# Enter commands interactively with tab-completion and history
```


## Command Groups


### Task

Task management — create, poll, download, and run tasks.

| Command | Description |
|---------|-------------|
| `create` | Create a generation task |
| `status` | Query task status (non-blocking) |
| `poll` | Poll task until completion (blocking) |
| `download` | Download the generated file for a completed task |
| `thumbnail` | Download thumbnail image for a completed task |
| `run` | Full workflow: create, poll, download |
| `list` | List locally cached task records |
| `prepare` | Multi-turn requirement analysis before creating a task |


### File

File operations — upload reference files.

| Command | Description |
|---------|-------------|
| `upload` | Upload a reference file to get a file_token |


### Config

Configuration management — API key and settings.

| Command | Description |
|---------|-------------|
| `set` | Set a configuration value |
| `get` | Get a configuration value (or show all) |
| `delete` | Delete a configuration value |
| `path` | Show the config file path |


### Session

Session management — history, undo, redo.

| Command | Description |
|---------|-------------|
| `status` | Show session status |
| `history` | Show command history |
| `undo` | Undo last command |
| `redo` | Redo last undone command |




## Examples


### Create a New Project

Create a new anygen project file.

```bash
cli-anything-anygen project new -o myproject.json
# Or with JSON output for programmatic use
cli-anything-anygen --json project new -o myproject.json
```


### Interactive REPL Session

Start an interactive session with undo/redo support.

```bash
cli-anything-anygen
# Enter commands interactively
# Use 'help' to see available commands
# Use 'undo' and 'redo' for history navigation
```


## State Management

The CLI maintains session state with:

- **Undo/Redo**: Up to 50 levels of history
- **Project persistence**: Save/load project state as JSON
- **Session tracking**: Track modifications and changes

## Output Formats

All commands support dual output modes:

- **Human-readable** (default): Tables, colors, formatted text
- **Machine-readable** (`--json` flag): Structured JSON for agent consumption

```bash
# Human output
cli-anything-anygen project info -p project.json

# JSON output for agents
cli-anything-anygen --json project info -p project.json
```

## For AI Agents

When using this CLI programmatically:

1. **Always use `--json` flag** for parseable output
2. **Check return codes** - 0 for success, non-zero for errors
3. **Parse stderr** for error messages on failure
4. **Use absolute paths** for all file operations
5. **Verify outputs exist** after export operations

## More Information

- Full documentation: See README.md in the package
- Test coverage: See TEST.md in the package
- Methodology: See HARNESS.md in the cli-anything-plugin

## Version

1.0.0
````
