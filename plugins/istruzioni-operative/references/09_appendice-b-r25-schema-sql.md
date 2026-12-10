<!-- Titolo: Appendice B — sistema editoriale R25 e schema SQL canonico. Versione: 8.5.2. Data: 10 dicembre 2026. Autori: utente (testo delle regole), assistente Claude (divisione in moduli). Hash: vedi MANIFEST.md della release. Classificazione: PUBBLICO, per pubblicazione disposta dall'utente il 4 dicembre 2026. Origine: corpus esteso v.6.4 (SHA-256 6f9019b35365400fe5d92df310602f6bfba701408de067ea71dc89232057bf13), testo riprodotto senza modifiche. -->

# APPENDICE B — SISTEMA EDITORIALE R25: COMPONENTI E SCHEMA SQL CANONICO

## R25 — SISTEMA EDITORIALE STRUTTURATO GIT + SQLITE A GRANULARITÀ DI PARAGRAFO

Il sistema editoriale strutturato è il toolkit operativo che consente di trattare ogni componente di una pubblicazione complessa come entità identificabile in modo univoco, versionata, interrogabile e intervenibile in modo puntuale. L'attivazione del sistema è dichiarata esplicitamente in pre-flight (D-PF-13) ed è disattivata per default.

### R25.1 — Componenti del sistema

1. **Repository Git** inizializzato in radice della cartella del progetto, con `.gitignore` curato per escludere lo scratch space, i file temporanei, i dati personali identificabili eventualmente presenti.
2. **Database SQLite** collocato in `db/editoriale.sqlite` della cartella di progetto.
3. **Ancore di entità nei file Markdown master**: ogni entità tracciata nel database riceve un'ancora inline nel sorgente Markdown nella forma `<!-- uuid:<UUID> tipo:<tipo> -->` posta immediatamente prima dell'entità.
4. **Commit hook e script di mantenimento** nella cartella `tools/editoriale/` del progetto.

### R25.2 — Granularità delle entità

Sono trattate come entità con UUID univoco: capitolo, sezione_h2, sezione_h3, paragrafo (ogni blocco testuale separato da righe vuote), asset (immagine, tabella, diagramma, listato di codice, con campo `embed_status` ∈ {pending, embedded, exempt} per R27), citazione, decisione, round_qa, output_skill.

### R25.3 — Schema canonico del database

Lo schema SQLite è composto dalle tabelle seguenti, ciascuna con chiave primaria UUID v4. Lo schema è creato in `v.0.0/` insieme al `BRIEF.md` ed è immutabile per la durata della release.

```sql
CREATE TABLE entities (
    uuid            TEXT PRIMARY KEY,
    tipo            TEXT NOT NULL,
    titolo          TEXT,
    file_path       TEXT NOT NULL,
    sezione_path    TEXT,
    ordinatore      INTEGER,
    hash_contenuto  TEXT NOT NULL,
    stato           TEXT DEFAULT 'attiva',
    classificazione TEXT DEFAULT 'USO INTERNO',
    creato_il       TEXT NOT NULL,
    aggiornato_il   TEXT NOT NULL
);

CREATE TABLE revisions (
    uuid_revisione TEXT PRIMARY KEY,
    uuid_entita    TEXT NOT NULL REFERENCES entities(uuid),
    versione       INTEGER NOT NULL,
    timestamp      TEXT NOT NULL,
    autore         TEXT NOT NULL,
    hash_prima     TEXT,
    hash_dopo      TEXT NOT NULL,
    diff_sintesi   TEXT,
    commit_git     TEXT
);

CREATE TABLE assets (
    uuid          TEXT PRIMARY KEY,
    tipo          TEXT NOT NULL,
    file_path     TEXT NOT NULL,
    hash_file     TEXT NOT NULL,
    larghezza_px  INTEGER,
    altezza_px    INTEGER,
    didascalia    TEXT,
    attribuzione  TEXT,
    parametri_gen TEXT,
    embed_status  TEXT DEFAULT 'pending'
);

CREATE TABLE citations (
    uuid                 TEXT PRIMARY KEY,
    fonte_canonica       TEXT NOT NULL,
    riferimento_puntuale TEXT NOT NULL,
    hash                 TEXT,
    stato_verifica       TEXT DEFAULT 'da_verificare',
    url                  TEXT,
    note                 TEXT
);

CREATE TABLE decisions (
    uuid             TEXT PRIMARY KEY,
    qnn              TEXT NOT NULL UNIQUE,
    data             TEXT NOT NULL,
    motivazione      TEXT,
    regola_integrata TEXT,
    regola_derogata  TEXT,
    file_decisioni   TEXT NOT NULL
);

CREATE TABLE qa_rounds (
    uuid              TEXT PRIMARY KEY,
    metodologia       TEXT NOT NULL,
    giro              INTEGER NOT NULL,
    dimensione        TEXT,
    errori_rilevati   INTEGER DEFAULT 0,
    errori_critici    INTEGER DEFAULT 0,
    errori_importanti INTEGER DEFAULT 0,
    errori_minori     INTEGER DEFAULT 0,
    errori_residui    INTEGER DEFAULT 0,
    timestamp         TEXT NOT NULL
);

CREATE TABLE qa_findings (
    uuid        TEXT PRIMARY KEY,
    uuid_round  TEXT NOT NULL REFERENCES qa_rounds(uuid),
    uuid_entita TEXT REFERENCES entities(uuid),
    severita    TEXT NOT NULL,
    descrizione TEXT NOT NULL,
    correzione  TEXT,
    stato       TEXT DEFAULT 'aperto'
);

CREATE INDEX idx_entities_tipo ON entities(tipo);
CREATE INDEX idx_entities_file ON entities(file_path);
CREATE INDEX idx_revisions_entita ON revisions(uuid_entita);
CREATE INDEX idx_qa_findings_round ON qa_findings(uuid_round);
CREATE INDEX idx_qa_findings_entita ON qa_findings(uuid_entita);

-- ---- Entità epistemiche (R32-R34), v.6.2 ----

CREATE TABLE assumptions (              -- R32 assunzioni operative
    uuid        TEXT PRIMARY KEY,
    uuid_entita TEXT REFERENCES entities(uuid),
    classe      TEXT NOT NULL CHECK(classe IN ('innocua','reversibile','sostanziale','vietata')),
    descrizione TEXT NOT NULL,
    base        TEXT,                    -- fonte, conferma utente, marcatura [DA VERIFICARE]
    stato       TEXT DEFAULT 'aperta' CHECK(stato IN ('aperta','confermata','risolta','superata')),
    risolta_da  TEXT,                    -- uuid di fonte o di decisione che la scioglie
    creato_il   TEXT NOT NULL
);

CREATE TABLE epistemic_states (         -- R33 stato epistemico delle conclusioni
    uuid        TEXT PRIMARY KEY,
    uuid_entita TEXT NOT NULL REFERENCES entities(uuid),
    stato       TEXT NOT NULL CHECK(stato IN ('certo','probabile','controverso','non_verificato','dipende_da_fatto','dipende_da_interpretazione','ipotesi')),
    dominio     TEXT,                    -- P2, P3 o generale
    cosa_serve  TEXT,                    -- ciò che scioglie l'incertezza (R33.5)
    note        TEXT
);

CREATE TABLE sources (                  -- R34 fonti con gerarchia per dominio
    uuid           TEXT PRIMARY KEY,
    dominio        TEXT NOT NULL,        -- normativa_it, ue, giurisprudenza, tecnica, interna
    tipo           TEXT NOT NULL CHECK(tipo IN ('primaria','secondaria')),
    rango          INTEGER,              -- posizione nella gerarchia R34 (1 = più alta)
    riferimento    TEXT NOT NULL,
    url            TEXT,
    accessibile    INTEGER DEFAULT 1,
    stato_verifica TEXT DEFAULT 'da_verificare',
    note           TEXT
);

CREATE TABLE entity_sources (           -- legame entità <-> fonte
    uuid_entita TEXT NOT NULL REFERENCES entities(uuid),
    uuid_fonte  TEXT NOT NULL REFERENCES sources(uuid),
    ruolo       TEXT CHECK(ruolo IN ('a_supporto','base_unica','contrastante')),
    PRIMARY KEY (uuid_entita, uuid_fonte)
);

CREATE INDEX idx_assumptions_stato ON assumptions(stato);
CREATE INDEX idx_epistemic_entita ON epistemic_states(uuid_entita);
CREATE INDEX idx_sources_dominio ON sources(dominio);

-- ---- Viste del quality gate R25.8 (v.6.3) ----
CREATE VIEW v_assunzioni_sostanziali_aperte AS
    SELECT uuid, uuid_entita, descrizione, base
    FROM assumptions WHERE classe='sostanziale' AND stato='aperta';

CREATE VIEW v_entita_senza_fonte_primaria AS
    SELECT es.uuid_entita
    FROM entity_sources es JOIN sources s ON es.uuid_fonte = s.uuid
    GROUP BY es.uuid_entita
    HAVING SUM(CASE WHEN s.tipo='primaria' THEN 1 ELSE 0 END) = 0;

CREATE VIEW v_conflitti_fonte AS
    SELECT uuid_entita, uuid_fonte FROM entity_sources WHERE ruolo='contrastante';

CREATE VIEW v_conclusioni_incerte AS
    SELECT uuid_entita, stato, cosa_serve FROM epistemic_states WHERE stato <> 'certo';
```

Le tabelle epistemiche estendono lo schema alle entità che R25 elenca nel core (assunzione R32, stato epistemico R33, fonte R34). Disciplina d'uso: `assumptions` registra ogni assunzione operativa con la sua classe e il suo stato, e si chiude quando una fonte o una decisione la scioglie; `epistemic_states` qualifica le conclusioni sostanziali ai sensi di R33, indicando per le non certe che cosa serve a scioglierle; `sources` materializza la gerarchia R34 per dominio con il rango e lo stato di verifica, ed `entity_sources` lega le entità alle fonti distinguendo il ruolo (a supporto, base unica, contrastante) per rendere interrogabili i conflitti R40 e le citazioni prive di fonte primaria. Le tre tabelle sono soggette al quality gate R25.8 (integrità referenziale, ancore orfane) e alla minimizzazione R7/R48. Il quality gate R25.8 interroga le quattro viste canoniche `v_assunzioni_sostanziali_aperte`, `v_entita_senza_fonte_primaria`, `v_conflitti_fonte` e `v_conclusioni_incerte`, che materializzano i controlli sostanziali su assunzioni R32, fonti R34, conflitti R40 e stati epistemici R33. Nota operativa: SQLite non applica le foreign key per default; ogni connessione deve eseguire `PRAGMA foreign_keys=ON`. Lo schema completo è stato eseguito e verificato su un database reale (progetto `r25-test-progetto/`).


### R25.4 — Generazione e attribuzione degli UUID

Gli UUID sono di tipo v4 generati con sorgente di entropia di sistema. Capitoli, sezioni, paragrafi ricevono UUID al primo commit dell'entità nel database; l'UUID persiste invariato per tutta la vita dell'entità anche in presenza di modifiche al contenuto (le modifiche generano nuove righe in `revisions` ma non nuovo UUID). Asset ricevono UUID al momento dell'inserimento; sostituzione produce nuova riga in `revisions`. Citazioni ricevono UUID per istanza di citazione. Decisioni, round QA, output skill ricevono UUID al momento della registrazione. La discrepanza ancora ↔ DB genera errore in `pre-commit` hook ed è trattata come blocker R19.

### R25.5 — Intervento puntuale su singola entità

L'intervento su una singola entità segue il workflow: (1) identificazione dell'entità mediante UUID, riferimento `file:linea`, o query SQL; (2) modifica del contenuto nel sorgente Markdown master, preservando l'ancora; (3) esecuzione di `tools/editoriale/entity-update --uuid <UUID>` che ricalcola `hash_contenuto`, aggiorna `aggiornato_il`, scrive nuova riga in `revisions`; (4) commit Git con messaggio strutturato `<tipo>(<scope>): <descrizione> [entity: <UUID>]`; (5) eventuale rigenerazione del rendering interessato e aggiornamento di `MANIFEST.md`.

### R25.6 — Sincronia con il versioning R3

Le release `v.x.y/` sono ancorate al sistema Git mediante tag annotati: la `v.x.y/` corrisponde al tag Git `vx.y.0`. Eventuali patch successive interne alla release producono tag `vx.y.k` con `k` incrementale, registrati in `CHANGELOG.md` ma non producono nuova `v.x.(y+1)/`. La transizione a release major o minor produce nuovo tag e snapshot del database in `db/snapshots/editoriale-vx.y.sqlite`.

### R25.7 — Tooling operativo

La cartella `tools/editoriale/` del progetto contiene, quando R25 è attivo:

- `entity-add <file:linea> --tipo <tipo>`: aggiunge una nuova entità al database e inserisce l'ancora nel file.
- `entity-update --uuid <UUID>`: aggiorna l'entità dopo modifica al contenuto, scrive nuova riga in `revisions`.
- `entity-remove --uuid <UUID> --motivo <motivo>`: rimuove l'entità (stato `archiviata`, mai eliminata fisicamente).
- `entity-query <SQL>`: esegue query contro il database.
- `entity-report --release <vx.y> --formato <md|csv|json>`: produce report dell'andamento delle entità.
- `sync-validate`: verifica la sincronia file Markdown ↔ database.
- `pre-commit-hook` e `post-commit-hook` da installare in `.git/hooks/`.
- `embed-assets` (R27.7): converte Markdown con riferimenti esterni in self-contained.
- `ocr-verify` (R28.9): orchestratore del loop OCR.

### R25.8 — Quality gate specifico del sistema editoriale

In aggiunta al quality gate R5, quando R25 è attivo il quality gate verifica: (a) ogni file Markdown master ha ancore UUID per ogni entità tracciata; (b) ogni ancora UUID nei file ha riga corrispondente in `entities` con hash sincronizzato; (c) nessun UUID orfano nel database; (d) coerenza fra tag Git e versioning di release; (e) integrità del database (`PRAGMA integrity_check;` restituisce `ok`); (f) backup del database in `db/snapshots/` per ogni tag Git annotato; (g) stato di embedding degli asset coerente con R27.

### R25.9 — Vantaggi operativi attesi

- **Intervento puntuale** su un singolo paragrafo identificato per UUID.
- **Report di copertura** delle entità rivisitate.
- **Query di compliance**: tutte le citazioni `da_verificare` per chiudere il debito R17.3.
- **Audit trail completo** per ogni entità.
- **Esportazione modulare**: produzione di sub-deliverable per `sezione_path`, `tipo`, `classificazione`.
- **Recupero di versione storica** della singola entità a un dato tag Git.

### R25.10 — Costi operativi consapevoli

L'attivazione di R25 comporta costi che l'utente deve valutare in pre-flight: setup iniziale di 30–60 minuti per progetto di media estensione; disciplina di commit con riferimento UUID; mantenimento di sincronia file ↔ database; curva di apprendimento dei tool. L'attivazione è opportuna su progetti oltre 15 000 parole, oltre 20 asset, oltre 30 file, durata oltre 30 giorni, o attivazione concomitante di R14, R15 o pacchetti complessi.

### R25.11 — Archiviazione ordinata e teardown

Quando il progetto si rivela di estensione contenuta dopo l'attivazione iniziale, l'utente può richiedere il teardown ordinato. Procedura in sette passi: (1) tag Git di chiusura `teardown-r25-YYYYMMDD`; (2) snapshot del database in `db/snapshots/editoriale-pre-teardown-YYYYMMDD.sqlite`; (3) generazione di `SUMMARY-R25-DISATTIVAZIONE.md` contenente data di teardown, conteggio entità per tipo, elenco UUID con riferimenti, round QA con esito, decisioni Q-NN, cross-reference a `DEBITO-FACT-CHECK.md`, `REVIEW.md`, `CHANGELOG.md`; (4) rimozione delle ancore UUID inline dai file Markdown master; (5) disattivazione degli hook Git e archiviazione di `tools/editoriale/` in `tools/editoriale.archived/`; (6) annotazione del teardown in `DECISIONI.md` come Q-NN con motivazione e in `CHANGELOG.md`; (7) `BRIEF.md` non modificato (R1.3 vieta la modifica), la decisione Q-NN documenta il cambio di stato del campo D-PF-13. La procedura è reversibile mediante ripristino dello snapshot.

### R25.12 — Auto-generazione di UUID per paragrafi privi di ancora

Quando R25 è attivo e un autore inserisce un nuovo paragrafo nel sorgente Markdown senza generare manualmente l'UUID: (1) `entity-update` e l'hook `pre-commit` rilevano paragrafi privi di ancora UUID confrontando il sorgente contro il database; (2) per ciascun paragrafo privo di ancora viene generato un UUID v4 nuovo e inserito inline; (3) la nuova entità è registrata in `entities` con tipo `paragrafo`, `sezione_path` calcolata risalendo all'header H2 o H3 più vicino, `ordinatore` progressivo, `hash_contenuto`, classificazione ereditata dal documento; (4) l'assistente emette un avviso esplicito in conversazione con riferimento `file:linea` ed elenco degli UUID generati, e l'avviso è anche scritto in coda alla sezione `STATUS.md`; (5) l'utente può confermare in blocco la generazione, oppure intervenire puntualmente per eliminare un'entità auto-generata per accidente di parsing, rinominare il `tipo` se diverso da `paragrafo`, integrare metadati aggiuntivi; (6) la regola bilancia automatismo (zero attriti di scrittura) e trasparenza (nessuna scrittura nascosta). La regola si applica esclusivamente ai paragrafi.

---
