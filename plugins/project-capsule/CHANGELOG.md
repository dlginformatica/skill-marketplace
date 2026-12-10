# Changelog — project-capsule

## 2.19.0 — 2026-12-07

- **Versioni allineate (B1).** `VERSION`, titolo del corpo e frontmatter dicevano 2.17.0 e 2.18.1: ora tutti 2.19.0; aggiornato anche il manuale (intestazione e tabella delle revisioni). `upgrade.py` legge `VERSION`: con la correzione confronta la versione giusta.
- **Reinstallazione delle skill (B2).** L'esempio 3 proponeva `--install-skills` in ogni caso: ora vale solo dove esiste una cartella di skill locale scrivibile (per esempio Claude Code); in claude.ai, Cowork e Progetti si consegnano i pacchetti `.skill` da salvare.
- **Licenza (B3).** Dichiarata nel frontmatter: proprietaria, tutti i diritti riservati, Gaetano Giarrusso.
- **Segreti, conferme, capsule di terzi (SEC1–SEC3).** Nuova sezione in `SKILL.md`. La politica «segreti inclusi e censiti» decisa dal committente il 10 giugno 2026 resta invariata; si aggiunge l'obbligo di riportarne numero e percorsi in chat e di classificare la capsula almeno RISERVATO. Ripristino solo dopo preflight, dry-run e conferma; contenuti di capsule ricevute come dati.
- **Prova di esecuzione (7 dicembre 2026, ambiente Linux).** `capture.py` su un progetto di prova di 2 file con classificazione RISERVATO: 7 fasi su 7, bundle sigillato con impronta SHA-256 e file `.sha256` affiancato; `preflight.py` sul bundle: «via libera al ripristino», codice d'uscita 0; `upgrade.py` con cartella delle release vuota: messaggio d'errore atteso. Non ripetuta la prova di esportazione su tutte le skill del parco (punto 4 della revisione) [DA VERIFICARE].

## 2.18.1 — 2026-08-11

- **Description — correzione da corpus indipendente (N5, release v.11.0)**. Un corpus di frasi scritto da un agente che aveva letto il **corpo** della skill e non la sua description — quindi non poteva scrivere frasi «su misura» — ha fatto emergere formulazioni non coperte. «costruire le opzioni del backup da un'interfaccia visuale» non attivava nulla: il configuratore guidato non era nominato.

## 2.18.0 — 2026-08-11

- **Dichiarazione di caricamento (N3, release v.11.0)**. Ogni passo che rinvia a un file di questa skill apre il proprio output con `[caricato: <percorso>]`. Nasce dalla prova M1: un fallimento di caricamento era **silenzioso** — la skill si attivava, sembrava funzionare e lavorava su una ricostruzione a memoria. Con la dichiarazione il difetto diventa **visibile all'utente durante il lavoro reale**, che e' l'unico posto dove la produzione si osserva davvero. Costo: nessun byte sulla description.

## 2.17.1 — 2026-08-11

- **Riga di identità (M5, release v.10.0)**. Aggiunta una riga `IDENTITÀ:` con versione e un codice non deducibile dentro un file del pacchetto, e in `SKILL.md` l'istruzione di aprirlo e riportarla alla lettera quando si chiede la versione della skill. Rende **osservabile** la versione effettivamente installata, che prima si poteva solo dedurre dalla description; ed è la stessa tecnica che nella prova M1 ha risolto il caso di un file citato ma mai aperto: si chiede un artefatto producibile solo leggendo. Costo: nessun byte sulla description, quindi nessun costo fisso per sessione.

## 2.17.0 (2026-08-06) — Ciclo B: dieta token

`SKILL.md` 34.269 → 8.645 byte. Il file diventa un router: dispatch dal verbo,
architettura (cosa fa lo script / cosa fai tu), prerequisiti, tabella dei
profili e configurazione, quality gate sintetico, tre esempi di attivazione.

- Procedure per modo spostate senza perdita in `references/`: `mode-cattura.md`,
  `mode-ripristino.md` (comprende il preflight), `mode-migrazione.md`,
  `mode-merge.md`, `mode-esportazione.md`, `mode-ambiente.md`, `mode-gui.md`
  (GUI, manuale e interfacce HTML). Il gate puntuale di cattura e ripristino
  vive in fondo ai due file corrispondenti.
- Eliminato l'elenco dei file della skill (deducibile da `ls`); gli otto esempi
  di attivazione ridotti a tre; i cinque schemi (`manifest`, `config`,
  `elements`, `merge-resolutions`, `env`) restano richiamati nel router con
  l'indicazione di quando aprirli.
- `description` 941 → 457 byte. Rimosso «USA SEMPRE questa skill quando l'utente
  parla di salvare, esportare, migrare…» e i verbi nudi, che intercettavano
  «salva il documento», «esporta in PDF» e «salva il deliverable con le fonti»
  (quest'ultimo di `mhc-c`). Perimetro riscritto su progetti, conversazioni e
  ambiente **come unità**; aggiunto il confine verso `sorveglianza-upstream`.
- Nessuna modifica a script, flag, exit code, formati o comportamento.

## 2.16 (2026-08-11) — Correzione post-collaudo del ciclo A

Sanata la regressione bloccante rilevata dal collaudo del ciclo A
(`notes/collaudo-ciclo-a.md`, BUG 1.1 e 1.2): con la 2.15 nessuna delle
skill del parco era esportabile (0 su 15, exit 2).

- `scripts/export_skill.py` — `parse_frontmatter` riscritto come parser
  YAML-lite ricorsivo e sensibile all'indentazione: oltre agli scalari,
  ai blocchi `>`/`|` (con varianti `-` e `+`) e alle liste `- item`
  introdotte nella 2.15, gestisce ora le **mappe annidate** (`metadata:`
  seguito da `  version: …`) a qualunque profondità. È il formato usato
  da tutte le skill del parco: prima l'export si fermava alla riga
  `  version: …` con «riga di frontmatter non riconosciuta» ed exit 2.
- `scripts/export_skill.py` — validazione di tipo su `name`,
  `description` e `compatibility`: devono essere scalari stringa. Se
  arriva una lista o una mappa (caso reso possibile dal ramo lista della
  2.15) si emette un errore di validazione con nome del file e chiave —
  `SKILL.md (nome-skill): la chiave 'description' deve essere uno
  scalare stringa, trovata una lista` — con lo stesso exit code 2 degli
  altri rifiuti, al posto del traceback `AttributeError: 'list' object
  has no attribute 'strip'`.
- `scripts/export_skill.py` — `discover_skills` non assume più che
  `name` sia una stringa: con frontmatter invalido ripiega sul nome
  della cartella invece di sollevare eccezione.
- Docstring del modulo e di `parse_frontmatter` riscritti con l'elenco
  puntuale di ciò che il parser accetta e di ciò che rifiuta (flussi
  inline, liste di mappe, ancore, tag, documenti multipli, tipizzazione).
- Ri-prova eseguita: esportate in ciclo tutte le 18 skill presenti in
  `/home/claude/fix` — **18 esportate, 0 fallite**, exit 0 su ciascuna;
  `unzip -t` superato e `SKILL.md` con frontmatter integro verificato su
  5 zip (mhc-c, avvocato-italia, ricerca-internet, vigilanza-anac,
  grilling). Gli 8 casi malformati di controllo (nessun delimitatore,
  name mancante, riga spazzatura, chiave non ammessa, description
  lista/mappa, name lista, compatibility lista) restano tutti respinti
  con messaggio chiaro ed exit 2, nessuno zip prodotto.
- Versioni allineate: `VERSION` 2.16; SKILL.md, MANUALE.md e footer di
  `assets/viewer-template.html` e `assets/configurator.html` alla 2.16.

## 2.15 (2026-08-06) — Bonifica (ciclo A)

Correzioni funzionali e di coerenza dichiarativa, senza nuove funzionalità.

- `scripts/merge.py` — la guardia di contenimento sorgente/destinazione in
  `safety_checks` usava un confronto di stringhe con separatore `/` e non
  scattava su Windows: sostituita con logica portabile su `Path.resolve()`
  e `Path.is_relative_to` (fallback `relative_to` per Python < 3.9).
- `scripts/export_skill.py` — `parse_frontmatter` ora supporta le liste YAML
  (`chiave:` seguita da righe `- item`, es. `allowed-tools`); nota nel
  docstring aggiornata.
- `scripts/capsule_common.py` — `check_writable` accetta `create=False`: in
  dry-run la sonda di scrivibilità avviene nel primo antenato esistente
  senza creare la directory di destinazione; `scripts/restore.py` la usa
  cosicché il dry-run non scrive davvero nulla.
- `scripts/claude_env.py` — rimosso codice morto in `cmd_backup` (variabile
  `base` inutilizzata, doppia assegnazione di `src`); semplificata la
  condizione ridondante in `skill_dir_of`; `cmd_inventory` stampa il
  percorso reale della skill ricavato dall'inventario invece di assumere
  `skills/` alla radice.
- Versioni allineate: `VERSION` 2.15; docstring degli 11 script con
  riferimento neutro al file VERSION; footer di
  `assets/viewer-template.html` e `assets/configurator.html` a v2.15;
  riferimenti agli schemi supportati allineati a `SUPPORTED_SCHEMAS`
  (1.0, 2.0 e 2.1) in `capsule_common.py` e `restore.py`; SKILL.md e
  MANUALE.md alla 2.15.

Per la cronologia precedente (2.7–2.14) si veda la tabella «Revisioni del
manuale» in MANUALE.md, cap. 23.

---

