# Intelwatch (`intelwatch`)

**A che cosa serve.** Raccoglie informazioni pubbliche su aziende e concorrenti.

| Voce | Valore |
|---|---|
| Comando | `cli-anything-intelwatch` |
| Serve | Node.js 18 |
| Piattaforme | tutte |
| Uscita JSON | nessuna opzione globale `--json`: leggere l'aiuto del comando |
| Collaudo del 28 dicembre 2026 | installazione riuscita e comando avviato su Linux; 3 prove unitarie d'origine, nessuna fallita. Prove eseguite senza il programma reale e senza rete. |

**Avvio.** `python scripts/cli_pronte.py installa intelwatch`, poi `python scripts/cli_pronte.py esegui intelwatch -- <argomenti>`. Le istruzioni d'installazione del testo d'origine (`pip install …`, `git clone`, `npx skills add`) non vanno seguite: puntano a pacchetti assenti da PyPI, vecchi o non bloccati.

**Attenzione**

- Esegue `npx intelwatch` senza versione bloccata: chiedere conferma alla prima esecuzione.
- Su persone fisiche valgono le regole sulla protezione dei dati.

**Comandi che chiedono prima la conferma dell'utente**

Tutti.

---

## Testo d'origine (inglese, non modificato)

Da `skills/cli-anything-intelwatch/SKILL.md` di HKUDS/CLI-Anything, commit `34f5195`, licenza Apache-2.0. In caso di contrasto prevale la parte italiana.

````markdown
---
name: "cli-anything-intelwatch"
description: >-
  Zero friction. Full context. Competitive intelligence, M&A due diligence, and OSINT directly from your terminal. Uses Node.js/npx.
---

# cli-anything-intelwatch

Intelwatch bridges the gap between hacker OSINT and B2B Sales/M&A data. It executes complex financial data aggregation, technology stack detection, and AI-powered due diligence in seconds.

## Installation

This CLI is installed as part of the cli-anything-intelwatch package:

```bash
pip install cli-anything-intelwatch
```

**Prerequisites:**
- Node.js >=18 must be installed and accessible via `npx`
- Run `node -v` and `npx -v` to ensure your system meets the requirements

## Usage

### Basic Commands

```bash
# Show help
cli-anything-intelwatch --help

# Generate a deep profile for a company
cli-anything-intelwatch profile kpmg.fr

# Generate a profile with AI Due Diligence
cli-anything-intelwatch profile kpmg.fr --ai
```

## For AI Agents

When using this CLI programmatically:

1. Provide the domain name (e.g., `doctolib.fr`)
2. Use the `--ai` flag to let Intelwatch perform due diligence automatically
3. The output is human-readable and provides a deep breakdown of the company
4. Ensure `npx` is available on the machine

## Example Scenarios

- **M&A Due Diligence:** `cli-anything-intelwatch profile company-name.com --ai`
- **Sales Intelligence:** `cli-anything-intelwatch profile target-client.com`
````
