# ATTRIBUZIONE — beccaria-verifica-fonti

## Opera originale

- **Autore originale:** Michele Loi
- **Opera di provenienza:** plugin Claude **beccaria** (BeccarIA — skill per
  l'avvocato italiano), skill `verifica-fonti`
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

- `allowed-tools`: corretti i nomi dei tool Chrome MCP da
  `mcp__Claude_in_Chrome__*` a `mcp__claude-in-chrome__*` (7 voci). Con i nomi
  errati l'allowlist dei tool non matchava.

---

## Modifiche della conversione in skill autonoma (2026-08-11)

Versione derivata: **4.2.1-dlg.1** (versionamento locale: non si spaccia per
una release upstream).

- Cartella e campo `name` rinominati in `beccaria-verifica-fonti` (slug valido, provenienza
  conservata nel prefisso).
- Frontmatter conforme al quality gate: solo chiavi
  `{name, description, license, allowed-tools, compatibility, metadata}`;
  aggiunti `license: AGPL-3.0-only`, `metadata.version: 4.2.1-dlg.1`,
  `metadata.updated: 2026-08-06`,
  `metadata.upstream: beccaria 4.2.1 (Michele Loi, AGPL-3.0-only)`.
- `description` riscritta e compressa: **461 → 234 byte** (changelog,
  branding e giustificazioni storiche rimossi; conservati i soli trigger reali).
- Aggiunta in testa al corpo la nota di provenienza che rinvia a questo file.
- Aggiunto in coda il rigo di attribuzione all'autore upstream.
- **Confine di competenza reso esplicito** (collisione misurata nel parco
  skill del committente): questa skill è l'**audit** delle citazioni di un
  testo già esistente. La redazione di atti e pareri con verifica interna
  delle fonti è di `avvocato-italia`: dichiarato nella description e in una
  nota nel corpo (§ Quick-start).
- **Rinvii incrociati riscritti per nome:** il rinvio a `catalogo` per la
  politica di stato è stato sostituito dalla politica a 3 livelli scritta per
  esteso qui (duplicazione voluta: la skill deve funzionare da sola); il
  riferimento al file `state.json` resta, descritto come stato condiviso con
  le altre skill BeccarIA *eventualmente* installate; il disclaimer del
  catalogo è citato come `beccaria-catalogo`, "se installata".
- **Archeologia rimossa** (nessun flusso operativo toccato):
  - identificativo di ratifica `founder MHC-Work SID-20260524-051552 PM very
    late` accanto al nudge (il vincolo "verbatim, non parafrasare" resta);
  - il *rationale* "LDH è third-party evolving…" (la regola session-scoped
    resta, con una motivazione in una riga);
  - il paragrafo "Decisione di posizionamento (founder ratifica 2026-05-18) …
    Overhead visuale accettato" (la regola "marker a OGNI turno" resta).
- **Conservati integralmente:** tabelle dei registri normativi IT/UE, formato
  del rapporto di verifica, cascata BuddaLaw → registri web con provenance,
  semantica dei flag 🟢/🟡/🔴 e divieto di `[VERIFICATO 🟢]` senza
  consultazione live, tabella delle domande miste, sezione "Cosa NON fai",
  tono.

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
- **Questa skill è stata ricostruita davvero**, ripartendo dal testo 4.3.0 e
  riportandoci sopra la conversione. Novità upstream recepite integralmente:
  - **Simpliciter MCP** come secondo connettore di banca dati giuridica di
    terzi accanto a BuddaLaw (connettore remoto, endpoint
    `https://simpliciter.ai/mcp`, autenticazione OAuth nel browser, abbonamento
    attivo richiesto, strumenti di sola lettura su normativa e giurisprudenza
    italiana, risposte con link verificabili, `401` senza autenticazione come
    comportamento atteso);
  - generalizzazione di tutte le formule «BuddaLaw» in «connettore di banca
    dati autorizzato», con la scelta del primario fra i due quando entrambi
    sono autorizzati;
  - cascata Step 1–4 e righe di esito estese ai due connettori (nuova riga
    `[VERIFICATO 🟢 — fonte: Simpliciter MCP, …]`; `🔴` riformulato su
    «connettore di banca dati»);
  - blocco di commenti nel frontmatter con i nomi-tool dei due connettori come
    **placeholder** e la regola esplicita «NON inventare nomi di tool»;
  - nuovo anti-pattern «non inventare i nomi dei tool MCP di Simpliciter».
- **Patch locale P3 riapplicata** (l'upstream 4.3.0 **non** l'ha assorbita:
  tutte e 7 le voci portano ancora `mcp__Claude_in_Chrome__*`). I nomi dei tool
  Chrome MCP sono di nuovo `mcp__claude-in-chrome__*` (minuscole e trattini),
  7 voci su 7. Le righe nuove del frontmatter 4.3.0 **non** toccano i nomi
  Chrome — usano i placeholder `mcp__buddalaw__*` e `mcp__simpliciter__*` — e
  sono state conservate verbatim: la regola anti-invenzione introdotta a monte
  riguarda i tool di Simpliciter, non corregge il difetto sui tool Chrome.
- **Conversione riportata sul testo nuovo, senza perdere né le novità né la
  conversione:** rinomina di cartella e `name`, titolo e nota di provenienza,
  `license`/`metadata`, confine di competenza verso `avvocato-italia`,
  politica di stato a 3 livelli scritta per esteso, rinvii alle sorelle per
  nome (`beccaria-catalogo`, «se installata»), archeologia di processo rimossa,
  rigo di attribuzione finale.
- **`description`: invariata rispetto al giro precedente (234 byte)** — a monte
  la description di `verifica-fonti` non è cambiata nella 4.3.0; i due confini
  richiesti dalla ricetta (audit ≠ redazione, rinvio ad `avvocato-italia`) sono
  stati riverificati e ci sono.
- **Controlli anti-regressione:** 0 occorrenze di `mcp__Claude_in_Chrome__`,
  7 di `mcp__claude-in-chrome__`, 0 occorrenze di `iuris-it`, 0 rinvii per path
  a skill sorelle.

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

IDENTITÀ: beccaria-verifica-fonti v4.3.1-dlg.1 — codice E5712E — gate 2026-12-07
