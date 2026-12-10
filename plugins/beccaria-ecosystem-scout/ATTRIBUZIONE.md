# ATTRIBUZIONE — beccaria-ecosystem-scout

## Opera originale

- **Autore originale:** Michele Loi
- **Opera di provenienza:** plugin Claude **beccaria** (BeccarIA — skill per
  l'avvocato italiano), skill `ecosystem-scout`
- **Repository di provenienza:** <https://github.com/MicheleLoi/legal-tech-cowork>
- **Versione upstream di riferimento:** **4.3.0** (in precedenza 4.2.1)
- **Licenza:** **AGPL-3.0-only** (SPDX). Testo canonico della licenza:
  <https://www.gnu.org/licenses/agpl-3.0.txt>

Questa skill è un'**opera derivata** del plugin `beccaria`, prodotta per uso
privato del titolare e non
ridistribuita. Resta soggetta alla AGPL-3.0-only: le modifiche sono annotate
qui sotto, come richiesto dalla prassi AGPL sulle opere modificate.

**Testo della licenza.** Dalla versione 4.3.1-dlg.1 il testo integrale
dell'AGPL-3.0 è incluso nel pacchetto (`LICENSE-AGPL-3.0.txt`, copia del
file `LICENSE-AGPL` del repository di provenienza): il catalogo è
sincronizzato su GitHub e su Google Drive, e una condivisione anche
accidentale farebbe scattare l'obbligo di allegarlo.

**Attribuzione all'autore.** Nessun riferimento a Michele Loi, a BeccarIA o al
bollettino editoriale è stato rimosso dal corpo della skill. Le intestazioni e
le note di attribuzione presenti nell'originale sono conservate.

**Bollettini editoriali — contenuto proprietario.** I bollettini pubblicati su
`bulletins.micheleloi.pro` (`bulletin_skills.json`, `bulletin_patterns.json`,
`bulletin_ecosystem.json`) sono **contenuto editoriale proprietario
© Michele Loi**, **distinto dal codice AGPL** della skill: la licenza AGPL
copre il codice/prompt della skill, non i contenuti che essa recupera. Vedi il
NOTICE nel repository `regia-bollettino-updater`. Applicare uno schema del
bollettino comporta l'obbligo, non derogabile, di esporre l'attribuzione
editoriale all'avvocato.

---

## Modifiche del Ciclo A (patch locali sulla copia del plugin, 2026-08-06)

Riprese da `LOCAL-PATCHES.md` della copia patchata; qui sono elencate solo
quelle che toccano **questa** skill.

Nessuna: nel Ciclo A questa skill non è stata modificata.

---

## Modifiche della conversione in skill autonoma (2026-08-11)

Versione derivata: **4.2.1-dlg.1** (versionamento locale: non si spaccia per
una release upstream).

- Cartella e campo `name` rinominati in `beccaria-ecosystem-scout` (slug valido, provenienza
  conservata nel prefisso).
- Frontmatter conforme al quality gate: solo chiavi
  `{name, description, license, allowed-tools, compatibility, metadata}`;
  aggiunti `license: AGPL-3.0-only`, `metadata.version: 4.2.1-dlg.1`,
  `metadata.updated: 2026-08-06`,
  `metadata.upstream: beccaria 4.2.1 (Michele Loi, AGPL-3.0-only)`.
- `description` riscritta e compressa: **321 → 219 byte** (changelog,
  branding e giustificazioni storiche rimossi; conservati i soli trigger reali).
- Aggiunta in testa al corpo la nota di provenienza che rinvia a questo file.
- Aggiunto in coda il rigo di attribuzione all'autore upstream.
- **Rinvii incrociati riscritti per nome** (`beccaria-schemi-di-ragionamento`,
  `beccaria-skill-installer`, `beccaria-verifica-fonti`,
  `beccaria-adattamento-italiano`, `beccaria-catalogo`), con l'avvertenza che
  sono bundle separati: se non installati, il flusso si ferma e va detto invece
  di simularlo.
- **Archeologia rimossa:** "Empirical note (2026-05-19)" con la storia della
  doctrine pointer-pure e del blocco su GitHub raw; la data di configurazione
  del VPS (headers, `X-Source-Code` e obbligo AGPL §13 restano).
- **Riformulato senza perdita:** "Avvisa Michele" → "segnalalo al curatore del
  bollettino (Michele Loi)".
- **Conservati integralmente:** schema JSON 1.0.0/1.1.0 e retrocompatibilità,
  campi `human_picked`, regola read-first e divieto di filtrare le human_picks,
  layout obbligatorio in due sezioni con il `notes_curatorial` citato verbatim,
  obbligo di citare sempre la licenza e la nota AGPL per lo studio, gestione
  errori, divieto di confabulare assenze.

---

## Ricostruzione sull'upstream 4.3.0 (2026-08-06)

Ciclo di sorveglianza upstream: confronto 4.2.1 → 4.3.0 e ricostruzione dei
bundle derivati.

- **Versione derivata:** **4.3.0-dlg.1**. Il contatore locale riparte da 1 al
  cambio di versione upstream (non si spaccia mai per una release upstream).
  Aggiornati `metadata.version: 4.3.0-dlg.1`, `metadata.updated: 2026-08-06`,
  `metadata.upstream: beccaria 4.3.0 (Michele Loi, AGPL-3.0-only)`.
- **Licenza a monte riverificata** sul manifesto `.claude-plugin/plugin.json`
  della 4.3.0: **AGPL-3.0-only**, invariata rispetto alla 4.2.1. Restano validi
  il rinvio al testo canonico e la distinzione fra codice AGPL e contenuto
  editoriale proprietario dei bollettini.
- **Che cosa è cambiato a monte fra 4.2.1 e 4.3.0** (diff sull'intero albero):
  solo due file. `verifica-fonti/SKILL.md` (+40 −20 righe: secondo connettore
  di banca dati giuridica di terzi, **Simpliciter MCP**) e
  `adattamento-italiano/SKILL.md` (+6 righe, tutte dentro la `description`:
  precisazione di scope). **Tutti gli altri file sono identici**: `catalogo`,
  `skill-installer`, `ecosystem-scout`, `prova-schema`,
  `schemi-di-ragionamento`, `adaptation_prompt.md`, `references/allowlist.md`,
  `references/freshness.md`.
- **Questa skill NON è stata rigenerata dal testo.** Il file a monte è
  **identico byte per byte** fra 4.2.1 e 4.3.0 (verificato con `cmp` su tutti i
  file del bundle): rigenerarla avrebbe prodotto lo stesso risultato con il
  rischio di perdere per strada un pezzo di conversione. Su questo bundle sono
  stati **allineati solo i metadati di versione derivata e la nota di
  provenienza**. È una scelta dichiarata, non una dimenticanza.
- **Patch locali di questo bundle: invariate e ancora necessarie** — l'upstream
  4.3.0 non ne ha assorbita nessuna. Questo bundle non porta patch locali proprie.
- **Controlli anti-regressione:** 0 occorrenze di `mcp__Claude_in_Chrome__`,
  0 occorrenze di `iuris-it` nei path di configurazione, rinvii alle skill
  sorelle per nome `beccaria-*` e non per path.

---

## Avvertenza sugli aggiornamenti

Essendo ora una skill autonoma installata da bundle, **gli aggiornamenti
upstream del plugin `beccaria` non la raggiungono più**. Eventuali novità
pubblicate su <https://github.com/MicheleLoi/legal-tech-cowork> vanno
riapplicate a mano su questo bundle.

## Modifica locale del 2026-08-11 (v4.3.0-dlg.2)

Rispetto alla 4.3.0-dlg.1: controllo di completezza sul recupero del bollettino ecosistema. Nessun altro contenuto dell'opera a monte e' stato alterato. La licenza AGPL-3.0-only resta invariata e si applica anche a questa modifica.

## Allineamento all'upstream 4.3.1 e piano di upgrade del catalogo (2026-12-07, v4.3.1-dlg.1)

- **Upstream 4.3.1 (16 novembre 2026).** Il server che generava i bollettini è
  stato dismesso il 15 novembre 2026: i tre bollettini restano agli stessi
  indirizzi come file fermi. La 4.3.1 a monte ha tolto le frasi che
  promettevano aggiornamenti mensili, «real-time» o automatici e fa dichiarare
  la data `generated_at`. Recepita qui dove la skill tocca i bollettini.
- **Licenza: punto da verificare.** Il manifesto del plugin dichiara
  AGPL-3.0-only; il file `LICENSE` del repository (letto il 2026-12-07) assegna
  invece licenze per file: AGPL-3.0-only solo a `ecosystem-scout`,
  `schemi-di-ragionamento` e ai file con intestazione SPDX AGPL (fra cui
  `prova-schema`), MIT ai file scritti per il progetto senza altra intestazione,
  Apache-2.0 ai file ereditati da `anthropics/claude-for-legal` con intestazione
  Anthropic. Per il file di origine di questa skill l'indicazione per file è:
  **AGPL-3.0-only (intestazione SPDX)**. Le due fonti non coincidono e non si armonizzano qui: la copia
  resta sotto AGPL-3.0-only, che è compatibile con l'una e l'altra lettura
  (il testo MIT consente la ridistribuzione sotto altra licenza).
- **Mandato del titolare.** Tolti da questo file denominazione societaria e
  indirizzo email (mandato dell'11 giugno 2026).
- Le altre modifiche di questa versione sono elencate nel CHANGELOG della
  skill nel catalogo e nel corpo della skill dove indicato.

---

IDENTITÀ: beccaria-ecosystem-scout v4.3.1-dlg.1 — codice 49503C — gate 2026-12-07
