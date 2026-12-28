# Zoom (`zoom`)

**A che cosa serve.** Gestisce riunioni, partecipanti e registrazioni.

| Voce | Valore |
|---|---|
| Comando | `cli-anything-zoom` |
| Serve | Account Zoom con credenziali OAuth |
| Piattaforme | tutte |
| Uscita JSON | `cli-anything-zoom --json <sottocomando>` (l'opzione va prima del sottocomando) |
| Collaudo del 28 dicembre 2026 | installazione riuscita e comando avviato su Linux; 28 prove unitarie d'origine, nessuna fallita. Prove eseguite senza il programma reale e senza rete. |

**Avvio.** `python scripts/cli_pronte.py installa zoom`, poi `python scripts/cli_pronte.py esegui zoom -- <argomenti>`. Le istruzioni d'installazione del testo d'origine (`pip install …`, `git clone`, `npx skills add`) non vanno seguite: puntano a pacchetti assenti da PyPI, vecchi o non bloccati.

**Attenzione**

- Agisce sull'account reale: inviti e riunioni raggiungono altre persone.

**Correzioni al testo d'origine**

- I comandi `project new` e `project info` non esistono: i gruppi reali sono `auth`, `meeting`, `participant` e `recording`.

**Comandi che chiedono prima la conferma dell'utente**

`meeting create`, `meeting delete`, `meeting start`, `meeting update`, `participant add`, `participant add-batch`, `participant remove`, `recording delete`.

**Comandi realmente presenti** (rilevati dal programma installato; fanno fede rispetto al testo d'origine)

- `auth`: `login`, `logout`, `setup`, `status`
- `meeting`: `create`, `delete`, `info`, `join`, `list`, `start`, `update`
- `participant`: `add`, `add-batch`, `attended`, `list`, `remove`
- `recording`: `delete`, `download`, `files`, `list`
- `repl`

---

## Testo d'origine (inglese, non modificato)

Da `skills/cli-anything-zoom/SKILL.md` di HKUDS/CLI-Anything, commit `34f5195`, licenza Apache-2.0. In caso di contrasto prevale la parte italiana.

````markdown
---
name: "cli-anything-zoom"
description: >-
  Command-line interface for Zoom - CLI harness for **Zoom** — manage meetings, participants, and recordings from the command line via t...
---

# cli-anything-zoom

CLI harness for **Zoom** — manage meetings, participants, and recordings from the command line via the Zoom REST API.

## Installation

This CLI is installed as part of the cli-anything-zoom package:

```bash
pip install cli-anything-zoom
```

**Prerequisites:**
- Python 3.10+
- zoom must be installed on your system


## Usage

### Basic Commands

```bash
# Show help
cli-anything-zoom --help

# Start interactive REPL mode
cli-anything-zoom

# Create a new project
cli-anything-zoom project new -o project.json

# Run with JSON output (for agent consumption)
cli-anything-zoom --json project info -p project.json
```

### REPL Mode

When invoked without a subcommand, the CLI enters an interactive REPL session:

```bash
cli-anything-zoom
# Enter commands interactively with tab-completion and history
```


## Command Groups


### Auth

Authentication and OAuth2 setup.

| Command | Description |
|---------|-------------|
| `setup` | Configure OAuth app credentials |
| `login` | Login via OAuth2 browser flow |
| `status` | Check authentication status |
| `logout` | Remove saved tokens |


### Meeting

Meeting management commands.

| Command | Description |
|---------|-------------|
| `create` | Create a new Zoom meeting |
| `list` | List meetings |
| `info` | Get meeting details |
| `update` | Update a meeting |
| `delete` | Delete a meeting |
| `join` | Open meeting join URL in browser |
| `start` | Open meeting start URL in browser (host only) |


### Participant

Participant management commands.

| Command | Description |
|---------|-------------|
| `add` | Register a participant for a meeting |
| `add-batch` | Batch register participants from a CSV file |
| `list` | List registered participants |
| `remove` | Cancel a participant's registration |
| `attended` | List participants who attended a past meeting |


### Recording

Cloud recording management.

| Command | Description |
|---------|-------------|
| `list` | List cloud recordings |
| `files` | List recording files for a specific meeting |
| `download` | Download a recording file |
| `delete` | Delete all recordings for a meeting |




## Examples


### Create a New Project

Create a new zoom project file.

```bash
cli-anything-zoom project new -o myproject.json
# Or with JSON output for programmatic use
cli-anything-zoom --json project new -o myproject.json
```


### Interactive REPL Session

Start an interactive session with undo/redo support.

```bash
cli-anything-zoom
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
cli-anything-zoom project info -p project.json

# JSON output for agents
cli-anything-zoom --json project info -p project.json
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
