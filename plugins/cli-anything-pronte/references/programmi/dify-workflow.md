# Dify (`dify-workflow`)

**A che cosa serve.** Crea, controlla e modifica file di flusso Dify.

| Voce | Valore |
|---|---|
| Comando | `cli-anything-dify-workflow` |
| Serve | Comando `dify-workflow` d'origine |
| Piattaforme | tutte |
| Uscita JSON | nessuna opzione globale `--json`: leggere l'aiuto del comando |
| Collaudo del 28 dicembre 2026 | installazione riuscita e comando avviato su Linux; 8 prove unitarie d'origine, nessuna fallita. Prove eseguite senza il programma reale e senza rete. |

**Avvio.** `python scripts/cli_pronte.py installa dify-workflow`, poi `python scripts/cli_pronte.py esegui dify-workflow -- <argomenti>`. Le istruzioni d'installazione del testo d'origine (`pip install …`, `git clone`, `npx skills add`) non vanno seguite: puntano a pacchetti assenti da PyPI, vecchi o non bloccati.

**Attenzione**

- Il comando d'origine si installa da un ramo non bloccato di un altro repository: chiedere conferma e indicare un commit.

**Comandi realmente presenti** (rilevati dal programma installato; fanno fede rispetto al testo d'origine)

- `checklist`, `create`, `diff`, `export`, `guide`, `import`, `inspect`, `layout`, `list-node-types`, `repl`, `validate`
- `config`: `add-question`, `add-tool`, `add-variable`, `remove-tool`, `set-model`, `set-opening`, `set-prompt`
- `edit`: `add-edge`, `add-node`, `remove-edge`, `remove-node`, `set-title`, `update-node`

---

## Testo d'origine (inglese, non modificato)

Da `skills/cli-anything-dify-workflow/SKILL.md` di HKUDS/CLI-Anything, commit `34f5195`, licenza Apache-2.0. In caso di contrasto prevale la parte italiana.

````markdown
---
name: "cli-anything-dify-workflow"
description: Wrapper for the Dify workflow DSL CLI. Create, inspect, validate, edit, and export Dify workflow files through a CLI-Anything harness.
---

# Dify Workflow CLI Skill

## Installation

Install the upstream Dify workflow CLI first:

```bash
python -m pip install "dify-ai-workflow-tools @ git+https://github.com/Akabane71/dify-workflow-cli.git@main"
```

Then install the CLI-Anything harness:

```bash
pip install git+https://github.com/HKUDS/CLI-Anything.git#subdirectory=dify-workflow/agent-harness
```

## Usage

The harness forwards to the upstream `dify-workflow` CLI.

```bash
cli-anything-dify-workflow guide
cli-anything-dify-workflow list-node-types
cli-anything-dify-workflow create -o workflow.yaml --mode workflow --template llm
cli-anything-dify-workflow inspect workflow.yaml -j
cli-anything-dify-workflow validate workflow.yaml -j
cli-anything-dify-workflow edit add-node -f workflow.yaml --type code --title "Process"
cli-anything-dify-workflow config set-model -f app.yaml --provider openai --name gpt-4o
```

## Command Groups

- `guide`
- `list-node-types`
- `create`
- `inspect`
- `validate`
- `checklist`
- `edit add-node|remove-node|update-node|add-edge|remove-edge|set-title`
- `config set-model|set-prompt|add-variable|set-opening|add-question|add-tool|remove-tool`
- `export`
- `import`
- `diff`
- `layout`

## Agent Guidance

- Prefer `-j` / `--json-output` on upstream commands when available.
- The harness itself is a wrapper. Real workflow logic is provided by the upstream project.
- If `dify-workflow` is not on PATH but the `dify_workflow` Python package is installed, the wrapper falls back to `python -m dify_workflow.cli`.
- All operations are local file edits on Dify YAML/JSON DSL files.
````
