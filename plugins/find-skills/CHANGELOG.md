# CHANGELOG

| Campo | Valore |
|---|---|
| Titolo | Registro delle modifiche della skill `find-skills` per Cowork |
| Versione | 1.1.0 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per DLG |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## 1.1.0 — 2026-12-07

Release di manutenzione, emessa all'ingresso della skill nel catalogo `catalogo-skill-dlg` e nella cartella `D:\Claude\Claude.Gestione.Skills\find-skills`. Il comportamento delle quattro fasi non cambia.

- Frontmatter: aggiunti `license` e `metadata.version`/`metadata.updated`, prima assenti.
- Riga di identità `IDENTITÀ:` in `references/ambiente-cowork.md` e istruzione in `SKILL.md` per riportarla alla lettera.
- `scripts/converti_skill.py`: i caratteri invisibili scritti alla lettera nel sorgente (BOM nel controllo d'apertura, intervalli di caratteri a larghezza zero nell'espressione `RE_INVISIBILI`) sono ora sequenze di escape `\uXXXX`; il comportamento è identico, ma il file non contiene più caratteri invisibili, che i controlli di sicurezza segnalavano. Costante `VERSIONE` portata a `1.1.0` (compare nell'intestazione `User-Agent` delle chiamate all'API di skills.sh).
- Intestazioni dei documenti aggiornate alla versione 1.1.0; `MANIFEST.md` rigenerato.
- Aggiunto questo `CHANGELOG.md`.

Revisione con controllo di sicurezza e stima dei token: `skills/find-skills/revisione/REVISIONE_find-skills.md` nel catalogo.

## 1.0 — 2026-12-06

Prima versione: adattamento a Cowork della skill `find-skills` di `vercel-labs/skills` (commit `71e158fd4abf3aa2f1c9d51d06e83d74a1cfa862`), con fase di verifica di convertibilità e conversione in zip e trenta controlli dopo la conversione. Pacchetto `find-skills.zip` di 83.150 byte.
