# Secondi pareri: scanner esterni (verificati il 10/12/2026)

Facoltativi. Si usano se già installati; altrimenti si propongono una volta
all'utente, dicendo che cosa installano e quali dati escono. Non sostituiscono
la revisione F4. Versioni e opzioni cambiano spesso: verifica con `--help`.

| Strumento | Licenza | Ultima versione verificata | Dati che escono | Quando |
|---|---|---|---|---|
| NVIDIA SkillSpector | Apache-2.0 | 2.13.8 (PyPI, 2/12/2026) | nessuno con `--no-llm` (solo nomi e versioni delle dipendenze verso OSV.dev); il pacchetto al fornitore LLM se il giudice è attivo | sempre utile, anche su URL GitHub; ha analisi MCP |
| Cisco skill-scanner | Apache-2.0 | 2.3.3 (PyPI, 3/12/2026) | il pacchetto al fornitore LLM con `--use-llm` (anche modello locale) | secondo parere; senza LLM ha richiamo basso (7,7% dichiarato dagli autori) |
| Trail of Bits supply-chain-risk-auditor | CC BY-SA 4.0 | repository `trailofbits/skills` | nomi e versioni delle dipendenze verso registri e OSV | se ci sono `requirements.txt`, `pyproject.toml`, `package.json`, `go.mod` |
| Snyk Agent Scan | Apache-2.0 | 0.7.3 (PyPI, 8/12/2026) | richiede token Snyk; analisi tramite API Snyk; avvia i server MCP configurati | solo inventario periodico del PC, in sandbox, con consenso |

## Comandi

SkillSpector (Python 3.12 o 3.13; su Windows con WDAC usare WSL o Docker):

```
uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git
skillspector scan <cartella|zip|URL> --no-llm --format json --output skillspector.json
```

Cisco skill-scanner (Python 3.11–3.14):

```
uv tool install cisco-ai-skill-scanner
skill-scanner scan <cartella> --use-llm --policy balanced --fail-on-severity high
```

Con `--use-llm` il fornitore si configura con variabili d'ambiente (per
esempio modello Anthropic o modello locale): chiedere prima all'utente.

Trail of Bits, dalla cartella degli script del plugin:

```
uv run collect.py <progetto> --json findings.json
uv run render.py findings.json --out report.md
```

## Come riportarli

Nel rapporto, sezione «Secondi pareri»: strumento, versione (`--version`),
opzioni usate, esito sintetico, reperti nuovi rispetto a F2. Le divergenze
fra strumenti si espongono, non si armonizzano.

## Fonti

- https://github.com/NVIDIA/SkillSpector
- https://github.com/cisco-ai-defense/skill-scanner
- https://github.com/trailofbits/skills
- https://github.com/snyk/agent-scan
- https://github.com/getsentry/skills (skill-scanner, riferimento per F4)
