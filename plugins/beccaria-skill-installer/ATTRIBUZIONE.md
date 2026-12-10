# ATTRIBUZIONE — beccaria-skill-installer

## Opera originale

- **Autore originale:** Michele Loi
- **Opera di provenienza:** plugin Claude **beccaria** (BeccarIA — skill per
  l'avvocato italiano), skill `skill-installer`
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

- Sostituito il path assoluto
  `~/.claude/plugins/marketplace/beccaria/skills/adattamento-italiano/SKILL.md`
  con il path relativo interno al plugin (nel Ciclo B è diventato un rinvio
  per nome, vedi sotto).
- `references/allowlist.md`: path di configurazione rebasati da
  `~/.claude/plugins/config/iuris-it/` a `~/.claude/plugins/config/beccaria/`
  (la storia dei nomi beccaria ← iuris-it ← mhc-l resta nel commento di
  fork-provenance).

---

## Modifiche della conversione in skill autonoma (2026-08-11)

Versione derivata: **4.2.1-dlg.1** (versionamento locale: non si spaccia per
una release upstream).

- Cartella e campo `name` rinominati in `beccaria-skill-installer` (slug valido, provenienza
  conservata nel prefisso).
- Frontmatter conforme al quality gate: solo chiavi
  `{name, description, license, allowed-tools, compatibility, metadata}`;
  aggiunti `license: AGPL-3.0-only`, `metadata.version: 4.2.1-dlg.1`,
  `metadata.updated: 2026-08-06`,
  `metadata.upstream: beccaria 4.2.1 (Michele Loi, AGPL-3.0-only)`.
- `description` riscritta e compressa: **777 → 225 byte** (changelog,
  branding e giustificazioni storiche rimossi; conservati i soli trigger reali).
- Aggiunta in testa al corpo la nota di provenienza che rinvia a questo file.
- Aggiunto in coda il rigo di attribuzione all'autore upstream.
- **`argument-hint` spostata dentro `metadata`** (era chiave di primo livello,
  fuori dal set consentito dal quality gate).
- **File di supporto conservati nel bundle:** `references/allowlist.md` e
  `references/freshness.md` viaggiano qui, dentro la skill che li usa; nessun
  file resta orfano.
- **Rinvii incrociati riscritti per nome:** Step 7 Branch B non legge più
  `skills/adattamento-italiano/SKILL.md` ma chiede all'avvocato di attivare la
  skill `beccaria-adattamento-italiano`, **dichiarando che se non è installata
  il flusso si ferma lì**; i nudge post-install e il record di install log
  citano la skill per nome; la voce di bollettino è descritta come passata da
  `beccaria-catalogo` o fornita dall'avvocato con l'URL diretto;
  `references/allowlist.md` e `references/freshness.md` citano le skill
  sorelle per nome.
- **Riferimenti a file non distribuiti rimossi:** il tier model non rinvia più
  a `bollettino.json` / `BOLLETTINO_FORMAT.md` (assenti dalla distribuzione)
  ma alla voce di bollettino effettivamente ricevuta.
- **Archeologia rimossa:** il commento HTML di posizionamento con i rinvii al
  `decision_log.md` (2026-05-18 / 2026-05-19 / Phase II); la storia della
  doctrine 3.3.0 → 4.0.0 nella nota operativa in testa; il *rationale* dello
  Step 5 ("Removed in REV2 … cowork does not support the hook orchestration");
  le etichette REV2 / REV2.1 in "What this skill does NOT do" (le regole,
  inclusa la distinzione hook automatico ≠ risposta a prompt esplicito,
  restano).
- **Conservati integralmente:** tier model e mapping tier × verdetto interno,
  Step 1-8 con i 5 controlli di sicurezza (injection scan, structural trust,
  license verification, heuristic scan, freshness validation), testi
  per-tier e REFUSE, freshness gate preamble, record dell'install log,
  version tracking e regola "install-time trust does not transfer to
  updates", `references/*` invariati nella sostanza.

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
  4.3.0 non ne ha assorbita nessuna. Resta applicata P4 sui path residui `iuris-it` di `references/allowlist.md` e sul path assoluto di `SKILL.md`, qui già riscritto come rinvio per nome a `beccaria-adattamento-italiano`.
- **Controlli anti-regressione:** 0 occorrenze di `mcp__Claude_in_Chrome__`,
  0 occorrenze di `iuris-it` nei path di configurazione, rinvii alle skill
  sorelle per nome `beccaria-*` e non per path.

---

## Avvertenza sugli aggiornamenti

Essendo ora una skill autonoma installata da bundle, **gli aggiornamenti
upstream del plugin `beccaria` non la raggiungono più**. Eventuali novità
pubblicate su <https://github.com/MicheleLoi/legal-tech-cowork> vanno
riapplicate a mano su questo bundle.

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
  **MIT (nessuna intestazione nel file a monte)**. Le due fonti non coincidono e non si armonizzano qui: la copia
  resta sotto AGPL-3.0-only, che è compatibile con l'una e l'altra lettura
  (il testo MIT consente la ridistribuzione sotto altra licenza).
- **Mandato del titolare.** Tolti da questo file denominazione societaria e
  indirizzo email (mandato dell'11 giugno 2026).
- Le altre modifiche di questa versione sono elencate nel CHANGELOG della
  skill nel catalogo e nel corpo della skill dove indicato.

---

IDENTITÀ: beccaria-skill-installer v4.3.1-dlg.2 — codice EC5E1D — gate 2026-12-07
