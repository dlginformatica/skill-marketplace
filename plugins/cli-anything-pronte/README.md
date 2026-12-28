# cli-anything-pronte

Sessantotto programmi comandabili da un agente e cinque flussi di lavoro, in una sola skill. Versione 1.0.0 del 28 dicembre 2026, licenza Apache-2.0.

| Percorso | Contenuto |
|---|---|
| `SKILL.md` | Procedura, regole di sicurezza, elenco dei programmi |
| `references/programmi/` | Una scheda per programma: parte italiana e testo d'origine in inglese |
| `references/flussi/` | Cinque flussi di lavoro che uniscono più strumenti |
| `scripts/cli_pronte.py` | Ricerca, installazione verificata, esecuzione |
| `dati/programmi.json` | Requisiti, impronte, avvertenze e comandi da confermare |
| `dati/vincoli.json` | Versioni delle dipendenze provate |

Prova rapida, senza rete: `python scripts/cli_pronte.py elenco`. Il codice dei programmi non è nel pacchetto: arriva da GitHub, al commit fissato, solo quando se ne installa uno.
