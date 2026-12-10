#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""init_db.py — Skill ricerca-internet v1.0.0 (script unificato a due modalità).

Inizializza lo schema SQLite della skill in un database nuovo o esistente.
Idempotente. Fonde i due init_db.py delle skill gemelle 1.0.1
(ricerca-informazioni-internet e ricerca-materiale-acquistabile): gli schemi
sono conservati integralmente e si selezionano con --modalita.

  --modalita fonti     -> sessioni_ricerca, fonti_registrate,
                          fonti_citazioni_capitoli, v_bibliografia_versione
  --modalita materiale -> versioni_lista_materiale, links_acquisto_versionati,
                          bom_capitoli, verifiche_link_storico,
                          v_lista_materiale_versione
  --modalita entrambe  -> tutto (default: un progetto può usare le due modalità
                          sullo stesso database editoriale)

Uso:
    python init_db.py --db 03_DATABASE/editorial.sqlite
    python init_db.py --db 03_DATABASE/sessioni_ricerca.sqlite --modalita fonti
    python init_db.py --db 03_DATABASE/lista_materiale.sqlite --modalita materiale
    python init_db.py --selftest
"""
import argparse
import sqlite3
import sys
from pathlib import Path

SCHEMA_FONTI = """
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

CREATE TABLE IF NOT EXISTS fonti_citazioni_capitoli (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fonte_codice TEXT NOT NULL,
    capitolo_codice TEXT NOT NULL,
    paragrafo TEXT,
    note TEXT,
    progetto TEXT,
    UNIQUE (fonte_codice, capitolo_codice, paragrafo)
);

CREATE INDEX IF NOT EXISTS idx_sessioni_ricerca_versione
    ON sessioni_ricerca(versione);
CREATE INDEX IF NOT EXISTS idx_sessioni_ricerca_parent
    ON sessioni_ricerca(parent_versione);
CREATE INDEX IF NOT EXISTS idx_fonti_registrate_codice
    ON fonti_registrate(fonte_codice);
CREATE INDEX IF NOT EXISTS idx_fonti_registrate_piattaforma
    ON fonti_registrate(piattaforma);
CREATE INDEX IF NOT EXISTS idx_fonti_registrate_sessione
    ON fonti_registrate(sessione_versione);
CREATE INDEX IF NOT EXISTS idx_citazioni_fonte
    ON fonti_citazioni_capitoli(fonte_codice);
CREATE INDEX IF NOT EXISTS idx_citazioni_capitolo
    ON fonti_citazioni_capitoli(capitolo_codice);

CREATE VIEW IF NOT EXISTS v_bibliografia_versione AS
SELECT
    f.fonte_codice,
    f.url,
    f.piattaforma,
    f.dominio,
    f.titolo,
    f.autore,
    f.data_pubblicazione,
    f.data_accesso,
    f.lingua,
    f.affidabilita,
    f.tipo_contenuto,
    f.contenuto_chiave,
    f.archiviato_in,
    f.archivio_pubblico_url,
    s.versione AS sessione_versione,
    s.titolo_sessione,
    s.data_chiusura AS data_sessione,
    s.sha256_snapshot_yaml
FROM fonti_registrate f
LEFT JOIN sessioni_ricerca s ON f.sessione_versione = s.versione;
"""

SCHEMA_MATERIALE = """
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

CREATE INDEX IF NOT EXISTS idx_versioni_lista_versione
    ON versioni_lista_materiale(versione);
CREATE INDEX IF NOT EXISTS idx_versioni_lista_parent
    ON versioni_lista_materiale(parent_versione);
CREATE INDEX IF NOT EXISTS idx_links_acquisto_versione
    ON links_acquisto_versionati(versione_lista);
CREATE INDEX IF NOT EXISTS idx_links_acquisto_codice
    ON links_acquisto_versionati(voce_codice);
CREATE INDEX IF NOT EXISTS idx_links_acquisto_categoria
    ON links_acquisto_versionati(categoria_merceologica);
CREATE INDEX IF NOT EXISTS idx_links_acquisto_tier
    ON links_acquisto_versionati(tier_piattaforma);
CREATE INDEX IF NOT EXISTS idx_bom_capitoli_voce
    ON bom_capitoli(voce_codice);
CREATE INDEX IF NOT EXISTS idx_bom_capitoli_capitolo
    ON bom_capitoli(capitolo_codice);
CREATE INDEX IF NOT EXISTS idx_bom_capitoli_versione
    ON bom_capitoli(versione_lista);
CREATE INDEX IF NOT EXISTS idx_verifiche_voce
    ON verifiche_link_storico(voce_codice);
CREATE INDEX IF NOT EXISTS idx_verifiche_data
    ON verifiche_link_storico(data_verifica);

CREATE VIEW IF NOT EXISTS v_lista_materiale_versione AS
SELECT
    l.voce_codice,
    l.descrizione,
    l.marca,
    l.modello,
    l.codice_produttore,
    l.categoria_merceologica,
    l.quantita,
    l.unita_misura,
    l.link_acquisto,
    l.tier_piattaforma,
    l.piattaforma_nome,
    l.prezzo_corrente,
    l.valuta,
    l.data_verifica_link,
    l.fattura_disponibile,
    l.garanzia_mesi,
    l.punteggio_acquistabilita,
    l.alternativa_di,
    l.monopolista,
    v.versione AS versione_lista,
    v.titolo_versione,
    v.data_chiusura AS data_versione,
    v.sha256_snapshot_yaml
FROM links_acquisto_versionati l
JOIN versioni_lista_materiale v ON l.versione_lista = v.versione;
"""

MODALITA = ("fonti", "materiale", "entrambe")


def schema_per_modalita(modalita):
    """Restituisce lo script SQL della modalità richiesta."""
    if modalita == "fonti":
        return SCHEMA_FONTI
    if modalita == "materiale":
        return SCHEMA_MATERIALE
    return SCHEMA_FONTI + "\n" + SCHEMA_MATERIALE


def applica_schema(conn, modalita):
    conn.executescript(schema_per_modalita(modalita))
    conn.commit()


def selftest():
    """Self-test offline: crea i tre schemi in database in memoria e verifica
    che tabelle, indici e view attesi esistano. Nessun accesso a disco o rete.
    """
    attesi = {
        "fonti": ({"sessioni_ricerca", "fonti_registrate", "fonti_citazioni_capitoli"},
                  {"v_bibliografia_versione"}),
        "materiale": ({"versioni_lista_materiale", "links_acquisto_versionati",
                       "bom_capitoli", "verifiche_link_storico"},
                      {"v_lista_materiale_versione"}),
    }
    attesi["entrambe"] = (attesi["fonti"][0] | attesi["materiale"][0],
                          attesi["fonti"][1] | attesi["materiale"][1])
    casi = []
    for modalita in MODALITA:
        conn = sqlite3.connect(":memory:")
        applica_schema(conn, modalita)
        applica_schema(conn, modalita)  # idempotenza
        tab = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        vw = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='view'")}
        idx = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'")}
        conn.close()
        t_att, v_att = attesi[modalita]
        casi.append((f"modalita {modalita}: tabelle attese", t_att <= tab))
        casi.append((f"modalita {modalita}: view attese", v_att <= vw))
        casi.append((f"modalita {modalita}: indici creati", len(idx) > 0))
    falliti = [n for n, ok in casi if not ok]
    for n, ok in casi:
        print(f"[{'OK' if ok else 'FAIL'}] {n}")
    print(f"Self-test init_db: {'SUPERATO' if not falliti else 'FALLITO'} "
          f"({len(casi) - len(falliti)}/{len(casi)})")
    return 0 if not falliti else 1


def main():
    ap = argparse.ArgumentParser(description="Inizializza lo schema DB della skill ricerca-internet.")
    ap.add_argument("--db", help="Path del database SQLite")
    ap.add_argument("--modalita", choices=MODALITA, default="entrambe",
                    help="Schema da creare (default: entrambe)")
    ap.add_argument("--progetto", help="Nome progetto annotato nelle righe inserite a posteriori")
    ap.add_argument("--selftest", action="store_true",
                    help="Esegue il self-test offline (DB in memoria) ed esce")
    args = ap.parse_args()

    if args.selftest:
        return selftest()
    if not args.db:
        ap.error("--db è obbligatorio (salvo --selftest)")

    db_path = Path(args.db)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    applica_schema(conn, args.modalita)
    conn.close()
    print(f"Schema '{args.modalita}' inizializzato in {db_path}.")
    if args.progetto:
        print(f"Progetto annotato nello script chiamante: {args.progetto}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
