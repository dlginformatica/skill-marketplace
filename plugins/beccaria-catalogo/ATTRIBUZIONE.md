# ATTRIBUZIONE — beccaria-catalogo

## Opera originale

- **Autore originale:** Michele Loi
- **Opera di provenienza:** plugin Claude **beccaria** (BeccarIA — skill per
  l'avvocato italiano), skill `catalogo`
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

- Risolta la contraddizione fra la doctrine 3.3.0 (pointer-pure) e il
  comportamento dichiarato 4.x: § "Cosa fa questa skill" punto 1 e § "Errori da
  NON commettere" #1 e #2 riscritti — il fetch del bollettino è autonomo dopo
  trigger esplicito dell'avvocato, il pointer-pure resta solo come fallback.
- Allineato lo schema dati del Passo 2: iterazione sull'array `skills` (schema
  del bollettino VPS) invece che su `entries`; stelle Qualità e Tendenza rese
  **opzionali** (colonna omessa se i campi di reputazione non ci sono: mai
  calcolate né inventate); `last_verifica_skipped: true` allineato a
  `last_verifica_skipped_turns_remaining: 3`.
- A livello di plugin erano stati rimossi `bollettino.json` e
  `community_validations.json`, entrambi auto-dichiarati superseded/vuoti.

---

## Modifiche della conversione in skill autonoma (2026-08-11)

Versione derivata: **4.2.1-dlg.1** (versionamento locale: non si spaccia per
una release upstream).

- Cartella e campo `name` rinominati in `beccaria-catalogo` (slug valido, provenienza
  conservata nel prefisso).
- Frontmatter conforme al quality gate: solo chiavi
  `{name, description, license, allowed-tools, compatibility, metadata}`;
  aggiunti `license: AGPL-3.0-only`, `metadata.version: 4.2.1-dlg.1`,
  `metadata.updated: 2026-08-06`,
  `metadata.upstream: beccaria 4.2.1 (Michele Loi, AGPL-3.0-only)`.
- `description` riscritta e compressa: **703 → 226 byte** (changelog,
  branding e giustificazioni storiche rimossi; conservati i soli trigger reali).
- Aggiunta in testa al corpo la nota di provenienza che rinvia a questo file.
- Aggiunto in coda il rigo di attribuzione all'autore upstream.
- **Rinvii incrociati riscritti per nome:** `skills/skill-installer/SKILL.md`
  → «chiedi all'avvocato di attivare la skill `beccaria-skill-installer`»;
  `ecosystem-scout/SKILL.md §3` → rinvio per nome a
  `beccaria-ecosystem-scout`; `adattamento-italiano [nome]` e
  `/adattamento-italiano` → attivazione per nome di
  `beccaria-adattamento-italiano`; `verifica-fonti` →
  `beccaria-verifica-fonti`. In ogni punto è dichiarato che, se la skill
  sorella non è installata, **il flusso si ferma lì** e non va simulato.
- **Duplicazione voluta:** la disciplina anti-confabulazione sulle
  `human_picks` (read first / never filter out / never confabulate absence)
  resta scritta qui per esteso pur essendo documentata anche in
  `beccaria-ecosystem-scout`: le due skill sono installabili separatamente.
- **Archeologia rimossa** (~55 righe, nessun flusso operativo toccato):
  - "Riferimento decisione: MHC-Work `_org/decision_log.md` 2026-05-18 …
    doctrine pointer 2026-05-19 … revert 3.3.1 …";
  - l'intera sezione "## Doctrine evolution 3.x → 4.0.0 — autonomous fetch su
    VPS RegIA" (storia della migrazione da GitHub raw al VPS), sostituita da
    quattro righe operative su fetch, onboarding allowlist e fallback;
  - "Empirical note (2026-05-19)" sul validator UI;
  - i riferimenti a "doctrine 3.3.1 / 4.0.0" e alla "REV2 cascade refactor"
    negli errori #1, #2, #4, #5, #6 e nel Passo 3 (le regole restano
    invariate, senza il numero di revisione);
  - il *rationale* sul disaccoppiamento install/adattamento.
- **Chiarito, non rimosso:** la sezione con lo schema esteso della voce di
  bollettino (array `entries`) è ora intitolata "Schema esteso della voce di
  bollettino (riferimento)" e dichiara che l'array operativo da iterare è
  `skills` (Passo 1) — così il documento resta utilizzabile senza riaprire la
  contraddizione risolta nel Ciclo A.
- **Conservati integralmente:** disclaimer globale al primo uso e logica di
  stato a 3 livelli, Passo 1 (fetch + fallback allowlist + bollettino vuoto),
  Passo 2 con i due pannelli e i formati, Passo 3 con delega, ri-audit e
  rigenerazione dell'adattamento, Passo 4 con il contatore
  `last_verifica_skipped_turns_remaining`, schema dello stato locale, tono,
  elenco degli errori da non commettere.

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
  4.3.0 non ne ha assorbita nessuna. Restano applicate P1 (fetch autonomo vs pointer-pure) e P2 (schema dati del Passo 2), e restano esclusi i due file dead-weight `bollettino.json` e `community_validations.json`, tuttora presenti a monte (P5).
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

Rispetto alla 4.3.0-dlg.1: controllo di completezza sul recupero del bollettino skill (WebFetch puo' restituire un riassunto in prosa invece del JSON: verificare di avere JSON, contare gli elementi, dichiarare il recupero parziale invece di presentarlo come completo). Nessun altro contenuto dell'opera a monte e' stato alterato. La licenza AGPL-3.0-only resta invariata e si applica anche a questa modifica.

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

IDENTITÀ: beccaria-catalogo v4.3.1-dlg.1 — codice 8C5C37 — gate 2026-12-07
