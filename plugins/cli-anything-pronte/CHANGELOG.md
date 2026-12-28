# CHANGELOG

| Campo | Valore |
|---|---|
| Titolo | Registro delle modifiche della skill `cli-anything-pronte` |
| Versione | 1.0.0 |
| Data | 2026-12-28 |
| Autori | Redatto con Claude per Gaetano Giarrusso; programmi e testi d'origine dei contributori di CLI-Anything (HKUDS) |
| Classificazione | USO INTERNO |

## Versione 1.0.0 — 2026-12-28

- **Prima versione.** Riunisce 68 skill per programma e 5 flussi di lavoro di HKUDS/CLI-Anything, commit `34f519533bc175d2fe287ab8316b0dd99bb9cc43` del 22 settembre 2026.
- **Escluse.** `cli-anything-iterm2-ctl`, copia di `cli-anything-iterm2` con altro nome; `cli-hub-meta-skill`, già compresa nella skill `cli-anything`; i programmi di terzi del catalogo CLI-Hub il cui codice non è nel repository.
- **Aggiunte.** Schede italiane, elenco dei comandi reali di ogni programma, correzioni ai comandi documentati, avvertenze, richiesta di conferma per le azioni su dati reali.
- **Script `cli_pronte.py`.** Installa dal commit fissato dopo il confronto dell'impronta di ogni programma, con le versioni delle dipendenze provate, in un ambiente separato per programma.
- **Difetto noto a monte.** `videocaptioner` non parte: manca un file nel repository d'origine.

---

IDENTITÀ: cli-anything-pronte v1.0.0 — codice 1D5BCD — gate 2026-12-28
