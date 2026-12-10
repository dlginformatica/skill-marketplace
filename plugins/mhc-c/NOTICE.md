# NOTICE — MHC-C (ingresso Cowork)
IDENTITÀ: mhc-c v0.2.0-cowork — codice EA9E47 — gate 2026-12-08

Questa skill di Cowork è la cartella `mhc-c/` del plugin **MHC-C**, con un
ingresso in italiano.

- Opera originale: **MHC-C**
- Autore: **Michele Loi**
- Repository: https://github.com/MicheleLoi/MHC-C
- Licenza: **GNU AGPL-3.0-only** (vedi file `LICENSE`)
- Versione plugin di origine: `mhc-c` 0.2.0 (tag `v0.2.0`, commit `ef39c9b`), dal 0.2.0-cowork; fino al 0.1.5-cowork: 0.1.0

## Cosa è stato modificato rispetto all'originale (dal 0.2.0-cowork)

- **`SKILL.md` sostituito.** L'ingresso dell'autore (909 byte, in inglese) è
  sostituito da un ingresso in italiano con tabella di instradamento,
  disambiguazione, note sull'ambiente Cowork, regole di riservatezza,
  dichiarazione di caricamento e istruzione sull'identità della copia. Il
  contenuto dell'ingresso originale (scelta della procedura, lettura di
  `skills/<nome>/SKILL.md`, dichiarazione dell'assistente reale, ponte Giano
  fornito a parte) è conservato nel nuovo testo.
- **File aggiunti.** `NOTICE.md` (questo file), `CHANGELOG.md` e `LICENSE` (testo
  integrale della GNU AGPL-3.0, assente dalla cartella `mhc-c/` del tag).
- **Tutti gli altri file** (manifest `.claude-plugin/` e `.codex-plugin/`,
  `README.md`, `examples/`, `method/`, `references/`, `scripts/`, compreso PyYAML
  incluso con la sua licenza, e `skills/`) sono quelli del tag `v0.2.0`, **non
  modificati**. La cartella `reference/` delle versioni 0.1.x-cowork è stata
  rimossa: le procedure stanno ora in `skills/` e `references/standalone/`.

## Modifiche delle versioni 0.1.x-cowork (storico)

Le otto procedure originali del plugin 0.1.0 (`mhc-note`, `mhc-trace`,
`mhc-modlog`, `mhc-pdl`, `mhc-output`, `mhc-status`, `mhc-place`, `mhc-onboard`)
erano raccolte in un'unica skill di Cowork, con i rispettivi `SKILL.md` originali
riportati integri nella cartella `reference/` e un `SKILL.md` router aggiunto.

## Obblighi di licenza

AGPL-3.0 è una licenza copyleft. La ridistribuzione e le opere derivate devono
restare sotto AGPL-3.0-only e conservare avviso di copyright, testo della
licenza e indicazione delle modifiche. Questo file e `LICENSE` adempiono a tali
obblighi per il presente adattamento.

2026-08-06 — Bonifica (0.1.1-cowork): rimosso il padding di byte NUL in coda al
`SKILL.md` (router) e aggiunto il campo `version` nel frontmatter. Nessuna riga
delle procedure originali in `reference/` è stata alterata (ai sensi degli
obblighi di indicazione delle modifiche della AGPL-3.0).

2026-08-06 — Ciclo B, dieta token (0.1.2-cowork): modificata la sola `description` del `SKILL.md` (router) — 826 → 581 byte: tolti gli otto incisi descrittivi delle procedure, accorpati i trigger inglesi in un rinvio, aggiunta la disambiguazione verso la skill `handoff` (mhc-status LEGGE lo stato, handoff lo SCRIVE). **Nessun file in `reference/` è stato toccato**: le otto procedure originali di Michele Loi restano integre e non modificate; corpo del router e tabella di instradamento invariati. Registrato qui ai sensi degli obblighi di indicazione delle modifiche della AGPL-3.0.
