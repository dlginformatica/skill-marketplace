# Patch locali su `beccaria` — cosa riapplicare e come capirlo

Riferimento delle **Fasi 4 e 5**. Origine: `LOCAL-PATCHES.md` della copia
patchata (Ciclo A, 2026-08-06) e i sette `ATTRIBUZIONE.md`.

Queste correzioni **non arrivano da monte**: vivono solo nei bundle locali. A
ogni ricostruzione vanno riapplicate, **una per una**, a meno che l'upstream non
le abbia nel frattempo assorbite. Stabilire quale dei due casi vale è il lavoro
di maggior valore di tutta la skill, e va fatto **file per file**, non a colpo
d'occhio: una patch riapplicata sopra una correzione già fatta a monte produce
un doppione o un conflitto silenzioso.

## Come si legge una voce

- **Sonda** — la verifica meccanica: una regex su un file raw a monte.
  `scripts/controlla_upstream.py` le esegue tutte e restituisce
  `DA_RIAPPLICARE` / `ASSORBITA_A_MONTE` / `NON_VERIFICABILE`.
- La sonda è un **indizio forte, non una sentenza**. `ASSORBITA_A_MONTE`
  significa che il marcatore del difetto non c'è più: prima di ritirare la patch
  leggi il punto a monte e verifica che la correzione sia *quella* e non un
  rimaneggiamento che sposta il problema.
- `NON_VERIFICABILE` (file non recuperato, nessuna sonda) **non è "assorbita"**.
  In dubbio si riapplica: una correzione ridondante si vede subito, una
  correzione persa no.

Quando una patch risulta assorbita a monte: **ritirala** dalla ricetta, segnala
nel registro `"stato": "assorbita"` con la versione upstream in cui è sparita, e
dichiaralo nel blocco nuovo di `ATTRIBUZIONE.md`. Non cancellare la voce: la
storia serve al giro successivo.

---

## P1 — `skills/catalogo/SKILL.md`: contraddizione doctrine 3.3.0 vs 4.x

- **Punto:** § «Cosa fa questa skill» punto 1; § «Errori da NON commettere» #1 e #2.
- **Che cosa correggeva:** il testo prescriveva il pattern *pointer-pure*
  («Punto all'avvocato l'URL… Non lo apri tu»), residuo della doctrine 3.3.0, in
  contraddizione frontale con la description e con il «Passo 1 — Fetch
  autonomous del bollettino». La patch lo riallinea alla doctrine 4.0.0: fetch
  autonomo dopo trigger esplicito, pointer-pure solo come fallback (allowlist
  non modificabile o rifiuto dell'avvocato). Gli errori #1 e #2 sono stati
  riscritti di conseguenza.
- **Sonda:** cerca `Non lo apri tu` in `catalogo/SKILL.md` a monte.
  Presente ⇒ **da riapplicare**.
- **Come capire che è assorbita:** il punto 1 descrive il fetch autonomo e gli
  errori #1/#2 non vietano più il fetch. Attenzione al falso positivo: se la
  frase sparisce perché la sezione è stata riscritta *altrimenti*, va riletta
  tutta la sezione, non solo la riga.

## P2 — `skills/catalogo/SKILL.md`: schema dati del Passo 2

- **Punto:** Passo 2 e Pannello B; blocco stelle Qualità/Tendenza; contatore di
  stato.
- **Che cosa correggeva:** tre disallineamenti fra il testo e lo schema del
  bollettino servito dal VPS RegIA:
  1. si iterava l'array `entries` (schema del vecchio bollettino locale) invece
     dell'array `skills` dichiarato al Passo 1;
  2. stelle di qualità e tendenza usavano campi
     `reputation.stars` / `contributors` / `release_tags` **non presenti** nello
     schema minimale: resi opzionali — se i campi mancano nella voce, la colonna
     si **omette**, non si calcola né si inventa;
  3. `last_verifica_skipped: true` → `last_verifica_skipped_turns_remaining: 3`
     (decremento per turno), come dichiarato in fondo al file.
- **Sonda:** cerca `\bentries\b` nel Passo 2 e `last_verifica_skipped:\s*true`.
  Presenti ⇒ **da riapplicare**.
- **Nota:** la sezione «Schema esteso della voce di bollettino (riferimento)»
  cita `entries` **legittimamente** (è documentazione dello schema esteso). La
  sonda va letta con questa avvertenza: conta l'occorrenza nel *Passo 2*.
- **Come capire che è assorbita:** il Passo 2 itera `skills`, le colonne di
  reputazione sono dichiarate opzionali, il contatore è quello a turni.

## P3 — `skills/verifica-fonti/SKILL.md`: nomi dei tool Chrome MCP

- **Punto:** frontmatter, `allowed-tools` (7 voci).
- **Che cosa correggeva:** `mcp__Claude_in_Chrome__*` → `mcp__claude-in-chrome__*`
  (minuscole e trattini). Con i nomi errati l'allowlist dei tool Chrome MCP non
  matcha: la skill dichiara strumenti che non esistono con quel nome.
- **Sonda:** `mcp__Claude_in_Chrome__` nel raw di `verifica-fonti/SKILL.md`.
  Presente ⇒ **da riapplicare**.
- **Stato accertato il 2026-08-06:** nella **4.3.0** il marcatore è **ancora
  presente**, tutte e 7 le voci. La patch **resta necessaria**. È anche la prova
  concreta che le patch locali non vanno date per assorbite senza verifica.

## P4 — Path residui `iuris-it` (vecchio nome del plugin)

Quattro file, stesso difetto: riferimenti al nome precedente del plugin
(la catena dei nomi è beccaria ← iuris-it ← mhc-l) e un path non risolvibile.

- `skills/skill-installer/references/allowlist.md` —
  `~/.claude/plugins/config/iuris-it/` → `.../beccaria/`, nel commento di
  fork-provenance e nel path di `allowlist.yaml` (il commento conserva la storia
  dei nomi).
- `skills/catalogo/adaptation_prompt.md` — nome del plugin corretto **e**
  soprattutto il **ruolo** del file: è usato dalla skill `adattamento-italiano`
  come secondo passo esplicito, non dalla skill `catalogo` all'installazione;
  corretti anche `adattato_da: beccaria meta-skill` e le occorrenze di
  «meta-skill iuris-it».
- `skills/skill-installer/SKILL.md` — il path assoluto
  `~/.claude/plugins/marketplace/beccaria/skills/adattamento-italiano/SKILL.md`
  → path relativo interno al plugin.
- **Sonda:** `iuris-it` su `skill-installer/references/allowlist.md` e su
  `catalogo/adaptation_prompt.md`. Presente ⇒ **da riapplicare**.
- **Attenzione nella ricostruzione:** nei bundle autonomi il path relativo di
  `skill-installer/SKILL.md` va comunque riscritto come rinvio **per nome** a
  `beccaria-adattamento-italiano` (ricetta § 3): la patch P4 corregge l'upstream,
  la conversione fa un passo in più.

## P5 — File dead-weight auto-dichiarati superseded

- **Punto:** `beccaria/bollettino.json` e `beccaria/community_validations.json`,
  eliminati dalla copia locale (non entrano in nessun bundle).
- **Che cosa correggeva:** `bollettino.json` si auto-dichiarava «SUPERSEDED IN
  BECCARIA v4.0.0», tenuto solo per compatibilità con utenti su iuris-it 3.3.1;
  `community_validations.json` era `0.0.0-empty` con `validations: []`. Verifica
  grep preventiva: nessuna skill li legge come file locali obbligatori (le
  occorrenze descrivono il *formato*, non aprono il file).
- **Sonda:** `SUPERSEDED` su `bollettino.json` a monte. Presente ⇒ **da
  riapplicare** (cioè: continuare a non includere i due file). Qui un
  `NON_VERIFICABILE` per **HTTP 404** ha un significato preciso e va letto al
  contrario del solito: il file non esiste più a monte, la patch è assorbita.
  Conferma guardando l'elenco dei file della Fase F2.
- **Stato accertato il 2026-08-06:** entrambi **ancora presenti** nell'albero
  della 4.3.0.
- **Se a monte comparisse un richiamo reale a uno dei due**, la patch decade e
  il file va reintrodotto: prima di ricostruire, controlla che nessuna skill
  legga quei file (non basta che li nomini).

---

## Nota di igiene

Queste patch sono state **segnalate all'autore upstream** perché vengano
incorporate a monte. Se una ricostruzione le trova assorbite, è il risultato
atteso di quella segnalazione, non un'anomalia: si ritira la patch e si
ringrazia nel blocco di `ATTRIBUZIONE.md`.
