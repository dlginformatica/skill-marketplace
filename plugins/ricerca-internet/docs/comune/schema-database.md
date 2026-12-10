---
titolo: Schema del database della skill ricerca-internet
skill: ricerca-internet (nucleo comune)
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Schema del database (modalità fonti e modalità materiale)

## Premessa

La skill scrive in una base dati SQLite. Se il progetto chiamante ha già un database editoriale in `03_DATABASE/editorial.sqlite`, la skill aggiunge le proprie tabelle a quel database; altrimenti crea un database autonomo (`03_DATABASE/sessioni_ricerca.sqlite` per la modalità `fonti`, `03_DATABASE/lista_materiale.sqlite` per la modalità `materiale`) con la stessa struttura.

Lo schema è creato da `scripts/init_db.py`, unico punto di verità, con `--modalita fonti|materiale|entrambe` (default `entrambe`). Lo script è idempotente e `scripts/build_registro.py` applica il medesimo schema prima di scrivere: builder e init non possono divergere.

```bash
python scripts/init_db.py --db 03_DATABASE/editorial.sqlite
python scripts/init_db.py --db 03_DATABASE/sessioni_ricerca.sqlite --modalita fonti
python scripts/init_db.py --selftest
```

## Parte A — Modalità `fonti`

### Tabella sessioni_ricerca

Una riga per sessione di ricerca chiusa. Il campo `versione` è il codice `r.x.y`; `progetto` permette l'uso multi-progetto dello stesso database.

```sql
CREATE TABLE IF NOT EXISTS sessioni_ricerca (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    versione TEXT NOT NULL UNIQUE,
    titolo_sessione TEXT NOT NULL,
    descrizione TEXT,
    data_apertura TEXT NOT NULL,
    data_chiusura TEXT NOT NULL,
    operatore TEXT NOT NULL,
    n_fonti_aggiunte INTEGER NOT NULL DEFAULT 0,
    sha256_snapshot_yaml TEXT NOT NULL,
    parent_versione TEXT,
    note TEXT,
    progetto TEXT
);
```

Indici: `idx_sessioni_ricerca_versione`, `idx_sessioni_ricerca_parent`.

### Tabella fonti_registrate

Una riga per fonte, aggiornata in `UPDATE` dalle sessioni successive che la modificano. `fonte_codice` è il codice univoco progettuale (`forum-001`, `youtube-007`) con unicità enforced. Il campo `archivio_pubblico_url` (introdotto nella 1.0.0) ospita l'URL dell'istantanea Wayback Machine o archive.today quando esiste.

```sql
CREATE TABLE IF NOT EXISTS fonti_registrate (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fonte_codice TEXT NOT NULL UNIQUE,
    url TEXT,
    piattaforma TEXT NOT NULL,
    dominio TEXT,
    titolo TEXT,
    autore TEXT,
    data_pubblicazione TEXT,
    data_accesso TEXT,
    lingua TEXT,
    sistema_correlato TEXT,
    affidabilita INTEGER CHECK (affidabilita BETWEEN 1 AND 5),
    tipo_contenuto TEXT,
    contenuto_chiave TEXT,
    archiviato_in TEXT,
    archivio_pubblico_url TEXT,
    sessione_ricerca_id INTEGER,
    sessione_versione TEXT,
    progetto TEXT
);
```

Indici: `idx_fonti_registrate_codice`, `idx_fonti_registrate_piattaforma`, `idx_fonti_registrate_sessione`.

### Tabella fonti_citazioni_capitoli

Relazione molti-a-molti fra fonti e capitoli del deliverable chiamante.

```sql
CREATE TABLE IF NOT EXISTS fonti_citazioni_capitoli (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fonte_codice TEXT NOT NULL,
    capitolo_codice TEXT NOT NULL,
    paragrafo TEXT,
    note TEXT,
    progetto TEXT,
    UNIQUE (fonte_codice, capitolo_codice, paragrafo)
);
```

Indici: `idx_citazioni_fonte`, `idx_citazioni_capitolo`.

### View v_bibliografia_versione

Presenta lo stato delle fonti come era alla chiusura di una specifica sessione: campi della fonte più `sessione_versione`, `titolo_sessione`, `data_sessione`, `sha256_snapshot_yaml` (LEFT JOIN su `sessioni_ricerca`).

## Parte B — Modalità `materiale`

### Tabella versioni_lista_materiale

Una riga per versione di lista chiusa. `versione` è il codice `l.x.y`; `budget_complessivo` e `budget_consumato` permettono il monitoraggio finanziario e sono controllati dal quality gate.

```sql
CREATE TABLE IF NOT EXISTS versioni_lista_materiale (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    versione TEXT NOT NULL UNIQUE,
    titolo_versione TEXT NOT NULL,
    descrizione TEXT,
    data_apertura TEXT NOT NULL,
    data_chiusura TEXT NOT NULL,
    operatore TEXT NOT NULL,
    n_voci_aggiunte INTEGER NOT NULL DEFAULT 0,
    sha256_snapshot_yaml TEXT NOT NULL,
    parent_versione TEXT,
    note TEXT,
    progetto TEXT,
    budget_complessivo REAL,
    budget_consumato REAL
);
```

Indici: `idx_versioni_lista_versione`, `idx_versioni_lista_parent`.

### Tabella links_acquisto_versionati

Una riga per voce **e per versione**: la stessa voce presente in versioni successive produce più righe, così si ricostruisce come è cambiata nel tempo. `alternativa_di` punta al `voce_codice` della voce primaria.

```sql
CREATE TABLE IF NOT EXISTS links_acquisto_versionati (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voce_codice TEXT NOT NULL,
    versione_lista TEXT NOT NULL,
    descrizione TEXT,
    marca TEXT,
    modello TEXT,
    codice_produttore TEXT,
    categoria_merceologica TEXT NOT NULL,
    sottocategoria_progetto TEXT,
    sistema_correlato TEXT,
    quantita REAL NOT NULL,
    unita_misura TEXT NOT NULL,
    link_acquisto TEXT NOT NULL,
    tier_piattaforma TEXT NOT NULL CHECK (tier_piattaforma IN ('italia','europa','mondo','sconosciuto')),
    piattaforma_nome TEXT NOT NULL,
    prezzo_corrente REAL,
    valuta TEXT DEFAULT 'EUR',
    data_verifica_link TEXT NOT NULL,
    fattura_disponibile TEXT NOT NULL CHECK (fattura_disponibile IN ('elettronica_it','altra_fattura','nessuna','verifica')),
    garanzia_mesi INTEGER,
    note_acquistabilita TEXT,
    punteggio_acquistabilita INTEGER CHECK (punteggio_acquistabilita BETWEEN 0 AND 4),
    alternativa_di TEXT,
    monopolista INTEGER DEFAULT 0,
    flag_verifica_manuale INTEGER DEFAULT 0,
    flag_verifica_iva_manuale INTEGER DEFAULT 0,
    nota_dazi INTEGER DEFAULT 0,
    progetto TEXT,
    UNIQUE (voce_codice, versione_lista)
);
```

Indici: `idx_links_acquisto_versione`, `idx_links_acquisto_codice`, `idx_links_acquisto_categoria`, `idx_links_acquisto_tier`.

I valori `sconosciuto` (tier) e `verifica` (fattura) sono ammessi dai CHECK per registrare voci in attesa di verifica manuale senza violare lo schema.

### Tabella bom_capitoli

Lega le voci ai capitoli del deliverable chiamante, con quantità per capitolo.

```sql
CREATE TABLE IF NOT EXISTS bom_capitoli (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voce_codice TEXT NOT NULL,
    capitolo_codice TEXT NOT NULL,
    versione_lista TEXT NOT NULL,
    quantita_capitolo REAL,
    note TEXT,
    progetto TEXT,
    UNIQUE (voce_codice, capitolo_codice, versione_lista)
);
```

Indici: `idx_bom_capitoli_voce`, `idx_bom_capitoli_capitolo`, `idx_bom_capitoli_versione`.

### Tabella verifiche_link_storico

Una riga per ogni esecuzione del protocollo di verifica acquistabilità, anche su versioni passate: esiti dei quattro passaggi, punteggio totale, note.

```sql
CREATE TABLE IF NOT EXISTS verifiche_link_storico (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voce_codice TEXT NOT NULL,
    data_verifica TEXT NOT NULL,
    url_verificato TEXT NOT NULL,
    esito_passaggio_1_pagina INTEGER,
    esito_passaggio_2_spedizione INTEGER,
    esito_passaggio_3_fattura INTEGER,
    esito_passaggio_4_garanzia INTEGER,
    punteggio_totale INTEGER,
    note_verifica TEXT,
    progetto TEXT
);
```

Indici: `idx_verifiche_voce`, `idx_verifiche_data`.

### View v_lista_materiale_versione

Presenta lo stato delle voci alla chiusura di una specifica versione di lista, unendo `links_acquisto_versionati` e `versioni_lista_materiale` (JOIN su `versione_lista`).

## Considerazioni operative su SQLite

Lo schema usa SQLite per portabilità e zero configurazione. SQLite con `journal_mode = WAL` non funziona stabilmente sui mount FUSE Windows usati dal sandbox: la regola operativa è lavorare con il database in `/tmp/` e copiarlo al mount finale a fine sessione. È il pattern `build_in_tmp_copy_to_mount` implementato in `build_registro.py`, che usa un file temporaneo con suffisso di processo (`ricerca_internet_build_<modalita>_<pid>.sqlite`) e lo rimuove dopo la copia, così due esecuzioni concorrenti non si sovrascrivono.

In ambiente Windows nativo il problema non si pone e il database viene scritto direttamente sul mount.

Fine schema del database, versione 1.0.0.
