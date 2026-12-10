# ATTRIBUZIONE — beccaria-adattamento-italiano

## Opera originale

- **Autore originale:** Michele Loi
- **Opera di provenienza:** plugin Claude **beccaria** (BeccarIA — skill per
  l'avvocato italiano), skill `adattamento-italiano`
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

- `adaptation_prompt.md` (allora in `skills/catalogo/`): corretti il nome del
  plugin (iuris-it → beccaria) e soprattutto il **ruolo** del file — è usato da
  questa skill come secondo passo esplicito, non dalla skill `catalogo` in fase
  di installazione; corretti `adattato_da: beccaria meta-skill` e le altre
  occorrenze di "meta-skill iuris-it".

---

## Modifiche della conversione in skill autonoma (2026-08-11)

Versione derivata: **4.2.1-dlg.1** (versionamento locale: non si spaccia per
una release upstream).

- Cartella e campo `name` rinominati in `beccaria-adattamento-italiano` (slug valido, provenienza
  conservata nel prefisso).
- Frontmatter conforme al quality gate: solo chiavi
  `{name, description, license, allowed-tools, compatibility, metadata}`;
  aggiunti `license: AGPL-3.0-only`, `metadata.version: 4.2.1-dlg.1`,
  `metadata.updated: 2026-08-06`,
  `metadata.upstream: beccaria 4.2.1 (Michele Loi, AGPL-3.0-only)`.
- `description` riscritta e compressa: **715 → 222 byte** (changelog,
  branding e giustificazioni storiche rimossi; conservati i soli trigger reali).
- Aggiunta in testa al corpo la nota di provenienza che rinvia a questo file.
- Aggiunto in coda il rigo di attribuzione all'autore upstream.
- **`adaptation_prompt.md` viaggia dentro questo bundle**, accanto a
  `SKILL.md`: è la skill che lo usa davvero. Lo Step 2 non legge più
  `skills/catalogo/adaptation_prompt.md` (path relativo al plugin, non più
  risolvibile) ma il file locale.
- **`argument-hint` spostata dentro `metadata`.**
- **Rinvii incrociati riscritti per nome:** lo Step 4 non invoca più una
  "sub-skill" `verifica-fonti` ma chiede di attivare
  `beccaria-verifica-fonti`, **con degradazione dichiarata**: se non è
  installata, il pre-flight salta, la proposta si mostra comunque e il
  controllo delle citazioni resta interamente a carico dell'avvocato; i rinvii
  a `skill-installer` e `catalogo` sono per nome.
- **Archeologia rimossa:** "Riferimento decisione: MHC-Work
  `_org/decision_log.md` 2026-05-18"; l'intera sezione "### Rationale (per
  l'agent che legge)" con la cronologia Step 6.5 → REV2 → REV2.1 e il test
  empirico del 2026-05-18. **Resta la regola**: mai attivazione automatica,
  attivazione automatica ≠ risposta a richiesta esplicita, install e
  adattamento sono decisioni distinte.
- **Conservati integralmente:** Step 1-6 (risoluzione della skill, prompt
  operativo, proposta, pre-flight, presentazione del diff, gestione della
  risposta), vincolo "mai sovrascrivere senza un `approva` esplicito", caso
  della skill non adattabile, sezione "Cosa NON fai", tono; in
  `adaptation_prompt.md` restano intatte la mappa dei riferimenti normativi
  US → IT/UE, le regole `[VERIFICA]`, le sezioni da preservare e da
  aggiungere, l'esempio di output.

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
- **Questa skill è stata ricostruita davvero**, ripartendo dal testo 4.3.0.
  A monte è cambiata **solo la `description`** (+6 righe): l'input atteso è un
  riferimento a una skill terza **già installata**, e vanno **declinate** le
  richieste di traduzione o riformulazione di **testo libero** («traduci questo
  paragrafo», «rendi italiano questo prompt»), anche quando menzionano
  «italiano». Il corpo della skill a monte è identico alla 4.2.1.
- **`description` ricompressa entro il tetto locale di 240 byte: 1.102 → 237
  byte** (era 222 byte nel giro 4.2.1-dlg.1). Il nuovo confine di scope è
  esattamente il tipo di confine che la ricetta impone di tenere, quindi è
  stato tenuto per esteso. Testo esatto:

  > Adatta al diritto italiano una skill già installata: traduce, mappa le
  > norme agli equivalenti IT/UE, marca [VERIFICA], mostra il diff. Solo su
  > «adatta X in italiano»: non traduce né riformula testo libero, anche se
  > dice «italiano».

- **Patch locale P4 ancora necessaria e conservata:** `adaptation_prompt.md` è
  identico a monte nella 4.3.0 (nome del plugin e ruolo del file non corretti
  upstream), quindi la versione patchata e spostata dentro questo bundle resta
  quella buona.
- **Controlli anti-regressione:** 0 occorrenze di `mcp__Claude_in_Chrome__`,
  0 occorrenze di `iuris-it`, rinvii alle skill sorelle per nome `beccaria-*`.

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
  **MIT (elencata espressamente fra i file MIT)**. Le due fonti non coincidono e non si armonizzano qui: la copia
  resta sotto AGPL-3.0-only, che è compatibile con l'una e l'altra lettura
  (il testo MIT consente la ridistribuzione sotto altra licenza).
- **Mandato del titolare.** Tolti da questo file denominazione societaria e
  indirizzo email (mandato dell'11 giugno 2026).
- Le altre modifiche di questa versione sono elencate nel CHANGELOG della
  skill nel catalogo e nel corpo della skill dove indicato.

---

IDENTITÀ: beccaria-adattamento-italiano v4.3.1-dlg.1 — codice 71A40B — gate 2026-12-07
