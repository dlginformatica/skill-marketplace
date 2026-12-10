#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_registro.py — Skill ricerca-internet v1.0.0 (script unificato).

Fonde build_bibliografia.py (skill ricerca-informazioni-internet 1.0.1) e
build_lista_materiale.py (skill ricerca-materiale-acquistabile 1.0.1) in un
unico builder parametrico. La modalità seleziona registro di input, filtri,
formato di output e tabelle di destinazione:

  --modalita fonti      registro YAML con chiave 'fonti' -> bibliografia
                        Markdown raggruppata per classe di piattaforma;
                        tabelle sessioni_ricerca + fonti_registrate.
  --modalita materiale  registro YAML con chiave 'voci' -> lista materiali
                        Markdown raggruppata per categoria merceologica;
                        tabelle versioni_lista_materiale +
                        links_acquisto_versionati.

In entrambe le modalità: calcolo dello SHA-256 del file di registro YAML
(NON delle pagine web: è il timbro del registro, non del contenuto remoto),
scrittura di una copia di lavoro e di uno snapshot versionato immutabile,
registrazione della versione nel grafo con parentela.

Pattern operativo build_in_tmp_copy_to_mount: il database viene aperto in
/tmp/ con suffisso di processo e copiato al mount finale a chiusura, per
evitare problemi WAL su mount FUSE Windows.

Uso:
    python build_registro.py --modalita fonti \\
        --registro fonti/registro-fonti.yaml \\
        --output fonti/bibliografia.md \\
        --db 03_DATABASE/editorial.sqlite \\
        --versione r.2.0 --parent r.1.0 \\
        --titolo "Allargamento copertura forum europei" \\
        --progetto MioProgetto --filter affidabilita_min=3

    python build_registro.py --modalita materiale \\
        --versione l.2.0 --parent l.1.0 \\
        --titolo "Aggiornamento prezzi Q2 2026" \\
        --progetto MioProgetto --budget 5000 \\
        --filter tier_max=europa --filter fattura_min=altra_fattura

    python build_registro.py --selftest
"""
import argparse
import hashlib
import os
import shutil
import sqlite3
import sys
import tempfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Errore: pyyaml non installato. Usare: pip install 'pyyaml>=6,<7'", file=sys.stderr)
    sys.exit(1)

# Schema condiviso con init_db.py: un solo punto di verità per le tabelle
# (CHECK, indici, view). Evita la divergenza fra builder e init che le due
# skill gemelle avevano corretto in modo diverso.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from init_db import applica_schema  # noqa: E402

# --- Modalità fonti ---------------------------------------------------------
LABELS_PIATTAFORMA = {
    "normativa": "Fonti normative",
    "manuale_ufficiale": "Manuali ufficiali del produttore",
    "manuale_terze_parti": "Manuali di terze parti",
    "sito_specializzato": "Siti specializzati e riviste tecniche",
    "sito_generalista": "Siti generalisti",
    "forum": "Forum e community",
    "reddit": "Reddit",
    "youtube": "Video YouTube",
    "facebook": "Facebook",
    "instagram": "Instagram",
    "newsgroup": "Newsgroup",
    "altro": "Altre fonti",
}
ORDER_PIATTAFORMA = list(LABELS_PIATTAFORMA.keys())

# --- Modalità materiale -----------------------------------------------------
LABELS_CATEGORIA = {
    "audio_car": "Audio car",
    "dashcam": "Dashcam",
    "cablaggio": "Cablaggi",
    "cdc": "Connettori e distribuzione",
    "consumabili": "Consumabili",
    "accessori": "Accessori",
    "elettronica": "Elettronica",
    "meccanica": "Meccanica",
    "software": "Software",
    "licenze": "Licenze",
    "altro": "Altro",
}
ORDER_CATEGORIA = list(LABELS_CATEGORIA.keys())
TIER_RANK = {"italia": 1, "europa": 2, "mondo": 3, "sconosciuto": 99}
FATTURA_RANK = {"elettronica_it": 3, "altra_fattura": 2, "nessuna": 1, "verifica": 0}

DEFAULTS = {
    "fonti": {
        "registro": "fonti/registro-fonti.yaml",
        "output": "fonti/bibliografia.md",
        "chiave_voci": "fonti",
        "prefisso_snapshot": "bibliografia_",
        "titolo_default": "Generazione bibliografia",
    },
    "materiale": {
        "registro": "lista_materiale/lista-materiale.yaml",
        "output": "lista_materiale/lista.md",
        "chiave_voci": "voci",
        "prefisso_snapshot": "lista_",
        "titolo_default": "Generazione lista materiali",
    },
}


def sha256_file(path):
    """SHA-256 del file di registro YAML (timbro del registro, non delle pagine)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- filtri ----
def applica_filtri(modalita, voci, filtri):
    for filt in filtri:
        if "=" not in filt:
            continue
        k, v = filt.split("=", 1)
        if modalita == "fonti":
            if k == "affidabilita_min":
                voci = [f for f in voci if int(f.get("affidabilita", 0) or 0) >= int(v)]
            elif k == "lingua":
                voci = [f for f in voci if f.get("lingua", "") == v]
            elif k == "piattaforma":
                voci = [f for f in voci if f.get("piattaforma", "") == v]
            else:
                voci = [f for f in voci if f.get(k) == v]
        else:
            if k == "tier_max":
                soglia = TIER_RANK.get(v, 99)
                voci = [x for x in voci
                        if TIER_RANK.get(x.get("tier_piattaforma", "sconosciuto"), 99) <= soglia]
            elif k == "fattura_min":
                soglia = FATTURA_RANK.get(v, 0)
                voci = [x for x in voci
                        if FATTURA_RANK.get(x.get("fattura_disponibile", "verifica"), 0) >= soglia]
            elif k == "prezzo_max":
                voci = [x for x in voci
                        if x.get("prezzo_corrente") and float(x["prezzo_corrente"]) <= float(v)]
            elif k == "punteggio_min":
                voci = [x for x in voci
                        if int(x.get("punteggio_acquistabilita", 0) or 0) >= int(v)]
            elif k == "categoria":
                voci = [x for x in voci if x.get("categoria_merceologica", "") == v]
            else:
                voci = [x for x in voci if x.get(k) == v]
    return voci


# --------------------------------------------------------------- markdown ---
def genera_bibliografia(fonti, versione, progetto):
    out = ["---"]
    out.append(f"titolo: Bibliografia {progetto or '(progetto non specificato)'}")
    out.append(f"versione_bibliografia: {versione or '(non versionata)'}")
    out.append(f"data_generazione: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    out.append("classificazione: USO INTERNO")
    out.append("skill: ricerca-internet, modalita fonti (v1.0.0)")
    out.append("---")
    out.append("")
    out.append("# Bibliografia")
    out.append("")
    if versione:
        out.append(f"Versione bibliografia: `{versione}`.")
        out.append("")
    out.append(f"Totale voci registrate: **{len(fonti)}**.")
    out.append("")
    bucket = defaultdict(list)
    for f in fonti:
        bucket[f.get("piattaforma", "altro")].append(f)
    for piatt in ORDER_PIATTAFORMA:
        voci = bucket.get(piatt, [])
        if not voci:
            continue
        out.append(f"## {LABELS_PIATTAFORMA.get(piatt, piatt)}")
        out.append("")
        voci.sort(key=lambda x: (-int(x.get("affidabilita", 0) or 0),
                                 x.get("titolo", "")))
        for v in voci:
            t = v.get("titolo", "(senza titolo)")
            a = v.get("autore", "(senza autore)")
            dp = v.get("data_pubblicazione", "(senza data)")
            u = v.get("url", "")
            da = v.get("data_accesso", "")
            af = v.get("affidabilita", "—")
            cc = v.get("contenuto_chiave", "")
            rc = v.get("citazione_per", [])
            arch = v.get("archivio_pubblico_url", "")
            riga = f"- **{t}**, {a}, {dp}."
            if u:
                riga += f" URL: {u}."
            riga += (f" (Acceduta {da}, affidabilità {af}/5.)" if da
                     else f" (Affidabilità {af}/5.)")
            if arch:
                riga += f" Archivio pubblico: {arch}."
            if rc:
                riga += f" Citata in: {', '.join(rc)}."
            out.append(riga)
            if cc:
                out.append(f"  {' '.join(str(cc).split())}")
            out.append("")
        out.append("")
    out.append("---")
    out.append("Fine bibliografia.")
    return "\r\n".join(out) + "\r\n"


def genera_lista_materiale(voci, versione, progetto, budget, budget_consumato):
    out = ["---"]
    out.append(f"titolo: Lista materiali {progetto or '(progetto)'}")
    out.append(f"versione_lista: {versione or '(non versionata)'}")
    out.append(f"data_generazione: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    out.append("classificazione: USO INTERNO")
    out.append("skill: ricerca-internet, modalita materiale (v1.0.0)")
    out.append("---")
    out.append("")
    out.append("# Lista materiali")
    out.append("")
    if versione:
        out.append(f"Versione lista: `{versione}`.")
        out.append("")
    out.append(f"Totale voci registrate: **{len(voci)}**.")
    if budget:
        out.append(f"Budget complessivo: **€ {budget:,.2f}** "
                   f"(consumato in questa versione: € {budget_consumato:,.2f}).")
    out.append("")
    bucket = defaultdict(list)
    for v in voci:
        bucket[v.get("categoria_merceologica", "altro")].append(v)
    for cat in ORDER_CATEGORIA:
        items = bucket.get(cat, [])
        if not items:
            continue
        out.append(f"## {LABELS_CATEGORIA.get(cat, cat)}")
        out.append("")
        items.sort(key=lambda x: (
            TIER_RANK.get(x.get("tier_piattaforma", "sconosciuto"), 99),
            float(x.get("prezzo_corrente") or 0),
            x.get("marca", ""),
            x.get("modello", ""),
        ))
        for v in items:
            cod = v.get("id", "(senza id)")
            qta = v.get("quantita", 1)
            um = v.get("unita_misura", "pz")
            prezzo = v.get("prezzo_corrente")
            prezzo_str = f"€ {prezzo:.2f}" if prezzo else "(prezzo da verificare)"
            riga = f"- `{cod}` **{v.get('marca', '')} {v.get('modello', '')}** ({v.get('codice_produttore', '')})"
            if qta != 1 or um != "pz":
                riga += f" — {qta} {um}"
            riga += f". Piattaforma: {v.get('piattaforma_nome', '')} (tier `{v.get('tier_piattaforma', '')}`). "
            riga += f"Prezzo: {prezzo_str} verificato al {v.get('data_verifica_link', '')}. "
            riga += (f"Fattura: `{v.get('fattura_disponibile', '')}`. "
                     f"Garanzia: {v.get('garanzia_mesi', '')} mesi. "
                     f"Punteggio: {v.get('punteggio_acquistabilita', '')}/4.")
            if v.get("alternativa_di"):
                riga += f" Alternativa di: `{v['alternativa_di']}`."
            if v.get("monopolista"):
                riga += " **Prodotto monopolista.**"
            if v.get("link_acquisto"):
                riga += f"  \n  Link: {v['link_acquisto']}"
            note = v.get("note_acquistabilita", "")
            if note:
                riga += f"  \n  Note: {' '.join(str(note).split())}"
            out.append(riga)
            out.append("")
        out.append("")
    out.append("---")
    out.append("Fine lista materiali.")
    return "\r\n".join(out) + "\r\n"


def calcola_budget_consumato(voci):
    tot = 0.0
    for v in voci:
        prezzo = v.get("prezzo_corrente")
        if prezzo:
            tot += float(prezzo) * float(v.get("quantita", 1) or 1)
    return tot


# -------------------------------------------------------------- database ----
def _apri_db_tmp(db_mount, modalita):
    db_tmp = Path(tempfile.gettempdir()) / f"ricerca_internet_build_{modalita}_{os.getpid()}.sqlite"
    if db_tmp.exists():
        db_tmp.unlink()
    if Path(db_mount).exists():
        shutil.copy2(str(db_mount), str(db_tmp))
    conn = sqlite3.connect(str(db_tmp))
    applica_schema(conn, modalita)
    return conn, db_tmp


def _chiudi_e_copia(conn, db_tmp, db_mount):
    conn.close()
    Path(db_mount).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(str(db_tmp), str(db_mount))
    db_tmp.unlink(missing_ok=True)


def registra_sessione_fonti(db_mount, versione, titolo, descrizione, sha, parent,
                            fonti, operatore, progetto):
    conn, db_tmp = _apri_db_tmp(db_mount, "fonti")
    now = datetime.now().isoformat(timespec="seconds")
    try:
        conn.execute("""
            INSERT INTO sessioni_ricerca
              (versione, titolo_sessione, descrizione, data_apertura, data_chiusura,
               operatore, n_fonti_aggiunte, sha256_snapshot_yaml, parent_versione, note, progetto)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (versione, titolo, descrizione, now, now, operatore, len(fonti), sha,
              parent, "build_registro.py v1.0.0 (modalita fonti)", progetto))
        sid = conn.execute("SELECT id FROM sessioni_ricerca WHERE versione=?",
                           (versione,)).fetchone()[0]
        n_ins = n_upd = 0
        for f in fonti:
            cod = str(f.get("id", "")).strip()
            if not cod:
                continue
            params = (
                f.get("url", ""), f.get("piattaforma", ""), f.get("dominio", ""),
                f.get("titolo", ""), f.get("autore", ""),
                str(f.get("data_pubblicazione", "")),
                str(f.get("data_accesso", "")),
                f.get("lingua", ""),
                f.get("sistema_correlato", ""),
                int(f.get("affidabilita", 0)) if f.get("affidabilita") else None,
                f.get("tipo_contenuto", ""),
                f.get("contenuto_chiave", ""),
                f.get("archiviato_in", ""),
                f.get("archivio_pubblico_url", ""),
                sid, versione, progetto,
            )
            esiste = conn.execute("SELECT id FROM fonti_registrate WHERE fonte_codice=?",
                                  (cod,)).fetchone()
            if esiste:
                conn.execute("""
                    UPDATE fonti_registrate SET
                      url=?, piattaforma=?, dominio=?, titolo=?, autore=?,
                      data_pubblicazione=?, data_accesso=?, lingua=?,
                      sistema_correlato=?, affidabilita=?, tipo_contenuto=?,
                      contenuto_chiave=?, archiviato_in=?, archivio_pubblico_url=?,
                      sessione_ricerca_id=?, sessione_versione=?, progetto=?
                    WHERE fonte_codice=?
                """, params + (cod,))
                n_upd += 1
            else:
                conn.execute("""
                    INSERT INTO fonti_registrate
                      (fonte_codice, url, piattaforma, dominio, titolo, autore,
                       data_pubblicazione, data_accesso, lingua, sistema_correlato,
                       affidabilita, tipo_contenuto, contenuto_chiave, archiviato_in,
                       archivio_pubblico_url, sessione_ricerca_id, sessione_versione, progetto)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """, (cod,) + params)
                n_ins += 1
        conn.commit()
        print(f"Sessione {versione} registrata (parent={parent or 'NULL'}). "
              f"+{n_ins} fonti nuove, {n_upd} fonti aggiornate.")
    except sqlite3.IntegrityError as e:
        print(f"Errore IntegrityError SQLite: {e}", file=sys.stderr)
        conn.rollback()
        conn.close()
        db_tmp.unlink(missing_ok=True)
        return False
    _chiudi_e_copia(conn, db_tmp, db_mount)
    return True


def registra_versione_materiale(db_mount, versione, titolo, descrizione, sha, parent,
                                voci, operatore, progetto, budget, budget_consumato):
    conn, db_tmp = _apri_db_tmp(db_mount, "materiale")
    now = datetime.now().isoformat(timespec="seconds")
    try:
        conn.execute("""
            INSERT INTO versioni_lista_materiale
              (versione, titolo_versione, descrizione, data_apertura, data_chiusura,
               operatore, n_voci_aggiunte, sha256_snapshot_yaml, parent_versione, note,
               progetto, budget_complessivo, budget_consumato)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (versione, titolo, descrizione, now, now, operatore, len(voci), sha,
              parent, "build_registro.py v1.0.0 (modalita materiale)", progetto,
              budget, budget_consumato))
        for v in voci:
            params = (
                v.get("id", ""), versione,
                v.get("descrizione", ""), v.get("marca", ""), v.get("modello", ""),
                v.get("codice_produttore", ""), v.get("categoria_merceologica", "altro"),
                v.get("sottocategoria_progetto", ""), v.get("sistema_correlato", ""),
                float(v.get("quantita", 1) or 1), v.get("unita_misura", "pz"),
                v.get("link_acquisto", ""), v.get("tier_piattaforma", "sconosciuto"),
                v.get("piattaforma_nome", ""),
                float(v.get("prezzo_corrente", 0)) if v.get("prezzo_corrente") else None,
                v.get("valuta", "EUR"), v.get("data_verifica_link", ""),
                v.get("fattura_disponibile", "verifica"),
                int(v.get("garanzia_mesi", 0)) if v.get("garanzia_mesi") else None,
                v.get("note_acquistabilita", ""),
                int(v.get("punteggio_acquistabilita", 0)) if v.get("punteggio_acquistabilita") is not None else None,
                v.get("alternativa_di"),
                1 if v.get("monopolista") else 0,
                1 if v.get("flag_verifica_manuale") else 0,
                1 if v.get("flag_verifica_iva_manuale") else 0,
                1 if v.get("nota_dazi") else 0,
                progetto,
            )
            conn.execute("""
                INSERT OR REPLACE INTO links_acquisto_versionati
                  (voce_codice, versione_lista, descrizione, marca, modello,
                   codice_produttore, categoria_merceologica, sottocategoria_progetto,
                   sistema_correlato, quantita, unita_misura, link_acquisto,
                   tier_piattaforma, piattaforma_nome, prezzo_corrente, valuta,
                   data_verifica_link, fattura_disponibile, garanzia_mesi,
                   note_acquistabilita, punteggio_acquistabilita, alternativa_di,
                   monopolista, flag_verifica_manuale, flag_verifica_iva_manuale,
                   nota_dazi, progetto)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, params)
        conn.commit()
        print(f"Versione {versione} registrata (parent={parent or 'NULL'}). "
              f"{len(voci)} voci registrate.")
    except sqlite3.IntegrityError as e:
        print(f"Errore IntegrityError SQLite: {e}", file=sys.stderr)
        conn.rollback()
        conn.close()
        db_tmp.unlink(missing_ok=True)
        return False
    _chiudi_e_copia(conn, db_tmp, db_mount)
    return True


# -------------------------------------------------------------- selftest ----
def selftest():
    """Self-test offline: genera i due Markdown da dati finti e registra due
    versioni in database temporanei, verificando SHA-256, snapshot e righe DB.
    Nessun accesso di rete.
    """
    import tempfile as _tf
    casi = []
    with _tf.TemporaryDirectory() as td:
        td = Path(td)
        # --- modalità fonti
        reg_f = td / "registro-fonti.yaml"
        reg_f.write_text(
            "fonti:\n"
            "  - id: forum-001\n    url: https://example.org/t/1\n    piattaforma: forum\n"
            "    dominio: example.org\n    titolo: Thread di prova\n    autore: Tizio\n"
            "    data_pubblicazione: '2026-01-02'\n    data_accesso: '2026-08-06'\n"
            "    lingua: it\n    sistema_correlato: prova\n    affidabilita: 3\n"
            "    tipo_contenuto: thread\n    contenuto_chiave: Sintesi di prova.\n"
            "    archiviato_in: snapshots/forum-001.md\n"
            "    archivio_pubblico_url: https://web.archive.org/web/2026/https://example.org/t/1\n"
            "    citazione_per: [cap-01]\n", encoding="utf-8")
        md = genera_bibliografia(yaml.safe_load(reg_f.read_text(encoding="utf-8"))["fonti"],
                                 "r.1.0", "Prova")
        casi.append(("fonti: markdown contiene la voce", "Thread di prova" in md))
        casi.append(("fonti: markdown cita l'archivio pubblico", "web.archive.org" in md))
        db_f = td / "db_fonti.sqlite"
        ok = registra_sessione_fonti(str(db_f), "r.1.0", "Sessione di prova", "",
                                     sha256_file(reg_f), None,
                                     yaml.safe_load(reg_f.read_text(encoding="utf-8"))["fonti"],
                                     "selftest", "Prova")
        casi.append(("fonti: registrazione DB riuscita", ok))
        conn = sqlite3.connect(str(db_f))
        sha_db = conn.execute("SELECT sha256_snapshot_yaml FROM sessioni_ricerca").fetchone()[0]
        n_f = conn.execute("SELECT COUNT(*) FROM fonti_registrate").fetchone()[0]
        conn.close()
        casi.append(("fonti: SHA-256 del registro coerente", sha_db == sha256_file(reg_f)))
        casi.append(("fonti: una riga in fonti_registrate", n_f == 1))

        # --- modalità materiale
        reg_m = td / "lista-materiale.yaml"
        reg_m.write_text(
            "voci:\n"
            "  - id: mat-001\n    descrizione: Prodotto di prova\n    marca: Marca\n"
            "    modello: Mod1\n    codice_produttore: CP1\n"
            "    categoria_merceologica: elettronica\n    quantita: 2\n    unita_misura: pz\n"
            "    link_acquisto: https://store.example.it/p/1\n    tier_piattaforma: italia\n"
            "    piattaforma_nome: store.example.it\n    prezzo_corrente: 100.0\n"
            "    data_verifica_link: '2026-08-06'\n    fattura_disponibile: elettronica_it\n"
            "    garanzia_mesi: 24\n    note_acquistabilita: Nessuna.\n"
            "    punteggio_acquistabilita: 4\n", encoding="utf-8")
        voci = yaml.safe_load(reg_m.read_text(encoding="utf-8"))["voci"]
        consumato = calcola_budget_consumato(voci)
        md2 = genera_lista_materiale(voci, "l.1.0", "Prova", 1000.0, consumato)
        casi.append(("materiale: markdown contiene la voce", "mat-001" in md2))
        casi.append(("materiale: budget consumato = 200", abs(consumato - 200.0) < 1e-9))
        casi.append(("materiale: filtro tier_max=italia conserva la voce",
                     len(applica_filtri("materiale", voci, ["tier_max=italia"])) == 1))
        casi.append(("materiale: filtro prezzo_max=50 scarta la voce",
                     len(applica_filtri("materiale", voci, ["prezzo_max=50"])) == 0))
        db_m = td / "db_materiale.sqlite"
        ok2 = registra_versione_materiale(str(db_m), "l.1.0", "Versione di prova", "",
                                          sha256_file(reg_m), None, voci, "selftest",
                                          "Prova", 1000.0, consumato)
        casi.append(("materiale: registrazione DB riuscita", ok2))
        conn = sqlite3.connect(str(db_m))
        n_v = conn.execute("SELECT COUNT(*) FROM links_acquisto_versionati").fetchone()[0]
        conn.close()
        casi.append(("materiale: una riga in links_acquisto_versionati", n_v == 1))

    falliti = [n for n, ok in casi if not ok]
    for n, ok in casi:
        print(f"[{'OK' if ok else 'FAIL'}] {n}")
    print(f"Self-test build_registro: {'SUPERATO' if not falliti else 'FALLITO'} "
          f"({len(casi) - len(falliti)}/{len(casi)})")
    return 0 if not falliti else 1


def main():
    ap = argparse.ArgumentParser(
        description="Genera bibliografia o lista materiali versionata (skill ricerca-internet).")
    ap.add_argument("--modalita", choices=("fonti", "materiale"),
                    help="Modalità della sessione (obbligatoria salvo --selftest)")
    ap.add_argument("--registro", help="Path del registro YAML di input")
    ap.add_argument("--output", help="Path del file di lavoro generato")
    ap.add_argument("--db", default="03_DATABASE/editorial.sqlite",
                    help="Path del database editoriale")
    ap.add_argument("--versione", help="Codice versione (r.x.y per fonti, l.x.y per materiale)")
    ap.add_argument("--parent", help="Versione padre nel grafo")
    ap.add_argument("--titolo", help="Titolo della sessione o della versione")
    ap.add_argument("--titolo-sessione", dest="titolo_compat_fonti",
                    help="Alias storico di --titolo (modalità fonti)")
    ap.add_argument("--titolo-versione", dest="titolo_compat_materiale",
                    help="Alias storico di --titolo (modalità materiale)")
    ap.add_argument("--descrizione", default="")
    ap.add_argument("--operatore", default="Claude/Cowork")
    ap.add_argument("--progetto", default="(progetto non specificato)")
    ap.add_argument("--budget", type=float, help="Budget complessivo (solo modalità materiale)")
    ap.add_argument("--filter", action="append", default=[],
                    help="Filtri ripetibili. fonti: affidabilita_min=3, lingua=it, "
                         "piattaforma=forum. materiale: tier_max=europa, "
                         "fattura_min=altra_fattura, prezzo_max=200, punteggio_min=3, "
                         "categoria=audio_car")
    ap.add_argument("--selftest", action="store_true",
                    help="Esegue il self-test offline (senza rete) ed esce")
    args = ap.parse_args()

    if args.selftest:
        return selftest()
    if not args.modalita:
        ap.error("--modalita è obbligatoria (fonti|materiale), salvo --selftest")

    cfg = DEFAULTS[args.modalita]
    registro = Path(args.registro or cfg["registro"])
    output = Path(args.output or cfg["output"])
    titolo = (args.titolo or args.titolo_compat_fonti
              or args.titolo_compat_materiale or cfg["titolo_default"])

    if not registro.exists():
        print(f"Errore: registro YAML non trovato: {registro}", file=sys.stderr)
        return 2
    with open(registro, "r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    voci = data.get(cfg["chiave_voci"], []) or []
    voci = applica_filtri(args.modalita, voci, args.filter)

    if args.modalita == "fonti":
        contenuto = genera_bibliografia(voci, args.versione, args.progetto)
        budget_consumato = None
    else:
        budget_consumato = calcola_budget_consumato(voci)
        contenuto = genera_lista_materiale(voci, args.versione, args.progetto,
                                           args.budget, budget_consumato)

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(contenuto.encode("utf-8"))
    coda = (f", budget consumato € {budget_consumato:,.2f}"
            if budget_consumato is not None else "")
    print(f"File di lavoro: {output} ({len(contenuto):,} byte, {len(voci)} voci{coda})")

    if args.versione:
        sha = sha256_file(registro)
        vp = output.parent / f"{cfg['prefisso_snapshot']}{args.versione}.md"
        vp.write_bytes(contenuto.encode("utf-8"))
        print(f"Snapshot versionato: {vp}")
        print(f"SHA-256 del registro YAML: {sha}")
        if args.modalita == "fonti":
            ok = registra_sessione_fonti(args.db, args.versione, titolo, args.descrizione,
                                         sha, args.parent, voci, args.operatore, args.progetto)
        else:
            ok = registra_versione_materiale(args.db, args.versione, titolo, args.descrizione,
                                             sha, args.parent, voci, args.operatore,
                                             args.progetto, args.budget, budget_consumato)
        if not ok:
            return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
