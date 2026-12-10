# CHANGELOG — verifica-sicurezza-preinstallazione

## 1.0.0 — 2026-12-10

Prima release.

- Fasi F0–F6: bersaglio, acquisizione in quarantena, scansione statica locale, secondi pareri facoltativi, revisione comportamentale obbligatoria, verdetto VERDE/GIALLO/ROSSO e consegna.
- `scripts/acquisisci.py`: scarica lo zip di un repository GitHub (anche privato con `GITHUB_TOKEN`) o copia un pacchetto locale in quarantena senza estrarlo; registra URL, ramo, SHA-256 e byte. Solo redirect https.
- `scripts/scansiona.py` 1.0.0: 68 regole in 16 famiglie (iniezione di istruzioni, caratteri invisibili, esfiltrazione, segreti, esecuzione remota e offuscata, persistenza, configurazione dell'agente, hook, server MCP, catena di fornitura, binari, zip slip, collegamenti simbolici, metadati PNG, struttura, licenza, copertura). Legge cartelle, zip e `.skill` in memoria, opzione `--sotto`, soppressioni motivate con `--ignora`, rapporti JSON e Markdown, segreti oscurati. Solo libreria standard, nessuna rete.
- Riferimenti: regole e falsi positivi, revisione comportamentale, plugin/hook/MCP, scanner esterni (SkillSpector, Cisco skill-scanner, Trail of Bits, Snyk), formato del rapporto.
- `tests/test_scansiona.py`: 16 prove automatiche; campioni malevoli costruiti a pezzi in una cartella temporanea, con domini `.invalid`.
- Taratura sui 48 pacchetti del catalogo DLG del 7/12/2026: eliminati i falsi positivi alti trovati in sei skill (frasi tra virgolette, elenchi di esclusione, `sudo` nelle istruzioni d'installazione, simboli `>` dell'HTML).

---

IDENTITÀ: verifica-sicurezza-preinstallazione v1.0.0 — codice 2C322B — gate 2026-12-10
