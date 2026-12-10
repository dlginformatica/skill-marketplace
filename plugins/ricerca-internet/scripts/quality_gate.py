#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""quality_gate.py — Skill ricerca-internet v1.0.0 (script unificato).

Fonde i due quality_gate.py delle skill gemelle 1.0.1. Entrambe le regole di
gate sono conservate integralmente e si selezionano con --modalita.

modalità fonti (ex ricerca-informazioni-internet):
  1. Esistenza del piano di sessione
  2. Completezza dei 15 campi obbligatori di ogni voce del registro
  3. contenuto_chiave non vuoto (implicito nel punto 2)
  4. File di archiviazione locale esistente (warning se assente)
  5. Sessione registrata in DB con sha256_snapshot_yaml valido
  6. Esistenza dello snapshot bibliografia_r.x.y.md
  Stato: VERDE se 0 errori; ROSSO oltre 5 errori; GIALLO altrimenti.
  I warning non concorrono al conteggio degli errori.

modalità materiale (ex ricerca-materiale-acquistabile):
  1. Esistenza del piano di approvvigionamento
  2. Completezza dei 16 campi obbligatori di ogni voce
  3. Punteggio acquistabilità >= 3 per ogni voce primaria. Fa eccezione la
     voce con `esito_verifica: da_verificare_manualmente` (o
     `flag_verifica_manuale: true`) prodotta da verifica_link.py quando la
     pagina risponde ma la verifica automatica è impedita da protezione
     anti-bot: lì il punteggio non è probante, quindi declassa a warning
     (stato GIALLO) invece di bloccare. `esito_verifica: scartato` resta
     errore: la voce va sostituita.
  4. Data verifica link entro N giorni (default 30) — warning
  5. Almeno 1 alternativa per ogni voce primaria non monopolista — warning
  6. Versione registrata in DB con SHA-256 valido e budget non sforato
  7. Esistenza dello snapshot lista_l.x.y.md
  Stato: VERDE se 0 errori e 0 warning; GIALLO se 0 errori con warning o
  fino a 3 errori; ROSSO oltre 3 errori.

Codici di uscita unificati: 0 = VERDE, 1 = GIALLO, 2 = ROSSO.

Uso:
    python quality_gate.py --modalita fonti --versione r.2.0
    python quality_gate.py --modalita materiale --versione l.2.0 --giorni-validita 30
    python quality_gate.py --selftest
"""
import argparse
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Errore: pyyaml non installato.", file=sys.stderr)
    sys.exit(1)

CAMPI_FONTI = [
    "id", "url", "piattaforma", "dominio", "titolo", "autore",
    "data_pubblicazione", "data_accesso", "lingua", "sistema_correlato",
    "affidabilita", "tipo_contenuto", "contenuto_chiave",
    "archiviato_in", "citazione_per",
]

CAMPI_MATERIALE = [
    "id", "descrizione", "marca", "modello", "codice_produttore",
    "categoria_merceologica", "quantita", "unita_misura",
    "link_acquisto", "tier_piattaforma", "piattaforma_nome",
    "prezzo_corrente", "data_verifica_link", "fattura_disponibile",
    "garanzia_mesi", "note_acquistabilita",
]

DEFAULTS = {
    "fonti": {
        "registro": "fonti/registro-fonti.yaml",
        "chiave_voci": "fonti",
        "cartella": "fonti",
        "prefisso_snapshot": "bibliografia_",
        "etichetta_voce": "Fonte",
        "titolo_rapporto": "Quality gate sessione di ricerca",
    },
    "materiale": {
        "registro": "lista_materiale/lista-materiale.yaml",
        "chiave_voci": "voci",
        "cartella": "lista_materiale",
        "prefisso_snapshot": "lista_",
        "etichetta_voce": "Voce",
        "titolo_rapporto": "Quality gate versione lista materiali",
    },
}


def check_piano(path):
    p = Path(path)
    return p.exists() and p.stat().st_size > 0


def check_registro_fonti(path):
    errori, warning = [], []
    if not Path(path).exists():
        return [f"Registro YAML non trovato: {path}"], []
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    fonti = data.get("fonti", []) or []
    if not fonti:
        return ["Registro YAML vuoto."], []
    for i, fonte in enumerate(fonti, 1):
        cod = fonte.get("id", f"(senza id, indice {i})")
        for campo in CAMPI_FONTI:
            val = fonte.get(campo)
            if val is None or (isinstance(val, str) and not val.strip()):
                errori.append(f"Fonte {cod}: campo obbligatorio '{campo}' mancante o vuoto.")
            if campo == "affidabilita" and val is not None:
                try:
                    n = int(val)
                    if not 1 <= n <= 5:
                        errori.append(f"Fonte {cod}: affidabilita fuori scala 1-5 (valore={n}).")
                except (TypeError, ValueError):
                    errori.append(f"Fonte {cod}: affidabilita non intero.")
        archiviato = fonte.get("archiviato_in", "")
        if archiviato and not Path(archiviato).exists():
            warning.append(f"Fonte {cod}: file archiviato non trovato a path '{archiviato}'.")
        if fonte.get("da_rivedere"):
            warning.append(f"Fonte {cod}: marcata 'da_rivedere' e non ancora confermata "
                           f"(regime batch).")
    return errori, warning


def check_registro_materiale(path, giorni_validita):
    errori, warning = [], []
    if not Path(path).exists():
        return [f"Registro YAML non trovato: {path}"], []
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    voci = data.get("voci", []) or []
    if not voci:
        return ["Registro YAML vuoto."], []
    soglia_data = datetime.now().date() - timedelta(days=giorni_validita)
    primarie = [v for v in voci if not v.get("alternativa_di")]
    alt_map = {}
    for a in [v for v in voci if v.get("alternativa_di")]:
        alt_map.setdefault(a.get("alternativa_di"), []).append(a)
    for v in voci:
        cod = v.get("id", "(senza id)")
        for campo in CAMPI_MATERIALE:
            val = v.get(campo)
            if val is None or (isinstance(val, str) and not val.strip()):
                errori.append(f"Voce {cod}: campo obbligatorio '{campo}' mancante o vuoto.")
        # Stato intermedio di verifica_link.py: la pagina risponde ma la
        # verifica automatica è impedita (anti-bot o contenuto non
        # analizzabile). La voce non è scartata: resta nel registro con
        # verifica manuale pendente, e il punteggio basso declassa a warning
        # invece di bloccare (il gate materiale porta comunque a GIALLO).
        esito = str(v.get("esito_verifica", "") or "").strip()
        da_verificare = (esito == "da_verificare_manualmente"
                         or bool(v.get("flag_verifica_manuale")))
        if esito == "scartato":
            errori.append(f"Voce {cod}: esito_verifica 'scartato' — la voce non può "
                          f"restare nel registro, sostituirla con un'alternativa.")
        elif esito and esito not in ("accettato", "accettato_con_riserva",
                                     "da_verificare_manualmente"):
            errori.append(f"Voce {cod}: esito_verifica '{esito}' non riconosciuto "
                          f"(attesi: accettato, accettato_con_riserva, "
                          f"da_verificare_manualmente, scartato).")
        if da_verificare:
            warning.append(f"Voce {cod}: verifica automatica impedita "
                           f"({v.get('motivo_verifica') or 'anti-bot o contenuto non analizzabile'}): "
                           f"verifica manuale pendente.")
        if not v.get("alternativa_di"):
            try:
                p = int(v.get("punteggio_acquistabilita", 0))
                if p < 3:
                    msg = f"Voce {cod}: punteggio acquistabilità {p} < 3 (richiesto)."
                    if da_verificare:
                        warning.append(msg + " Punteggio non probante: la verifica "
                                             "automatica è stata impedita, vale la "
                                             "verifica manuale.")
                    else:
                        errori.append(msg)
            except (TypeError, ValueError):
                errori.append(f"Voce {cod}: punteggio acquistabilità non intero.")
        dv = v.get("data_verifica_link", "")
        if dv:
            try:
                d = datetime.fromisoformat(str(dv)).date() if "-" in str(dv) else None
                if d and d < soglia_data:
                    warning.append(f"Voce {cod}: data verifica {dv} oltre {giorni_validita} giorni.")
            except ValueError:
                warning.append(f"Voce {cod}: data verifica '{dv}' non parsabile come ISO.")
        if v.get("da_rivedere"):
            warning.append(f"Voce {cod}: marcata 'da_rivedere' e non ancora confermata "
                           f"(regime batch).")
    for p in primarie:
        cod = p.get("id", "(senza id)")
        if p.get("monopolista"):
            continue
        if not alt_map.get(cod):
            warning.append(f"Voce {cod} non monopolista senza alternativa registrata.")
    return errori, warning


def check_db_fonti(db_path, versione):
    if not Path(db_path).exists():
        return [f"Database non trovato: {db_path}"]
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute("""
            SELECT versione, sha256_snapshot_yaml, n_fonti_aggiunte, parent_versione
            FROM sessioni_ricerca WHERE versione = ?
        """, (versione,)).fetchone()
    except sqlite3.OperationalError:
        return [f"Tabella sessioni_ricerca assente nel DB {db_path}."]
    finally:
        conn.close()
    if not row:
        return [f"Sessione {versione} non registrata in {db_path}."]
    v, sha, _n, _parent = row
    if not sha or len(sha) != 64:
        return [f"SHA-256 della sessione {v} mancante o malformato."]
    return []


def check_db_materiale(db_path, versione):
    if not Path(db_path).exists():
        return [f"Database non trovato: {db_path}"]
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute("""
            SELECT versione, sha256_snapshot_yaml, n_voci_aggiunte, parent_versione,
                   budget_complessivo, budget_consumato
            FROM versioni_lista_materiale WHERE versione = ?
        """, (versione,)).fetchone()
    except sqlite3.OperationalError:
        return [f"Tabella versioni_lista_materiale assente in {db_path}."]
    finally:
        conn.close()
    if not row:
        return [f"Versione {versione} non registrata in {db_path}."]
    v, sha, _n, _parent, b_comp, b_cons = row
    out = []
    if not sha or len(sha) != 64:
        out.append(f"SHA-256 della versione {v} mancante o malformato.")
    if b_comp is not None and b_cons is not None and b_cons > b_comp:
        out.append(f"Budget consumato (€{b_cons:.2f}) supera budget complessivo (€{b_comp:.2f}).")
    return out


def check_snapshot(path):
    if not Path(path).exists():
        return [f"Snapshot versionato non trovato: {path}"]
    return []


def stato_fonti(errori, warning):
    """Regola di gate della modalità fonti: i warning non fanno stato."""
    if errori == 0:
        return "VERDE"
    return "ROSSO" if errori > 5 else "GIALLO"


def stato_materiale(errori, warning):
    """Regola di gate della modalità materiale: i warning declassano a GIALLO."""
    if errori == 0 and warning == 0:
        return "VERDE"
    if errori == 0 or errori <= 3:
        return "GIALLO"
    return "ROSSO"


def scrivi_rapporto(output_path, modalita, versione, esiti, regime_conferma):
    cfg = DEFAULTS[modalita]
    ts = datetime.now().isoformat(timespec="seconds")
    totale_errori = sum(len(v) for k, v in esiti.items()
                        if isinstance(v, list) and "warning" not in k)
    totale_warning = sum(len(v) for k, v in esiti.items()
                         if isinstance(v, list) and "warning" in k)
    stato = (stato_fonti if modalita == "fonti" else stato_materiale)(totale_errori, totale_warning)
    righe = [
        "---",
        f"titolo: {cfg['titolo_rapporto']} {versione}",
        f"modalita: {modalita}",
        f"versione: {versione}",
        f"data_quality_gate: {ts}",
        f"stato: {stato}",
        f"regime_conferma: {regime_conferma}",
        "classificazione: USO INTERNO",
        "skill: ricerca-internet (v1.0.0)",
        "---",
        "",
        f"# {cfg['titolo_rapporto']} {versione}",
        "",
        f"Stato complessivo: **{stato}**.",
        f"Errori bloccanti: {totale_errori}.",
        f"Warning non bloccanti: {totale_warning}.",
        f"Regime di conferma dichiarato in piano: {regime_conferma}.",
        "",
    ]
    sezioni = [
        ("Piano di sessione", "piano"),
        ("Completezza registro (errori)", "registro"),
        ("Completezza registro (warning)", "registro_warning"),
        ("Versione registrata in database", "db"),
        ("Snapshot versionato", "snapshot"),
    ]
    for titolo, key in sezioni:
        lista = esiti.get(key, [])
        righe.append(f"## {titolo}")
        righe.append("")
        if not lista:
            righe.append("Nessun rilievo.")
        else:
            for v in lista:
                righe.append(f"- {v}")
        righe.append("")
    righe.append("---")
    righe.append("Fine rapporto quality gate.")
    contenuto = "\r\n".join(righe) + "\r\n"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_bytes(contenuto.encode("utf-8"))
    return stato, totale_errori, totale_warning


def esegui(modalita, versione, registro, db, piano, snapshot, output,
           giorni_validita, regime_conferma):
    cfg = DEFAULTS[modalita]
    piano = piano or f"{cfg['cartella']}/piano_{versione}.md"
    snapshot = snapshot or f"{cfg['cartella']}/{cfg['prefisso_snapshot']}{versione}.md"
    output = output or f"{cfg['cartella']}/quality_gate_{versione}.md"
    registro = registro or cfg["registro"]
    if modalita == "fonti":
        errori_reg, warn_reg = check_registro_fonti(registro)
        errori_db = check_db_fonti(db, versione)
    else:
        errori_reg, warn_reg = check_registro_materiale(registro, giorni_validita)
        errori_db = check_db_materiale(db, versione)
    esiti = {
        "piano": [] if check_piano(piano) else [f"Piano mancante o vuoto: {piano}"],
        "registro": errori_reg,
        "registro_warning": warn_reg,
        "db": errori_db,
        "snapshot": check_snapshot(snapshot),
    }
    return scrivi_rapporto(output, modalita, versione, esiti, regime_conferma) + (output,)


def _voce_finta(cod, **extra):
    """Voce di registro materiale completa (16 campi) per il self-test."""
    v = {
        "id": cod, "descrizione": "Articolo di prova", "marca": "Marca",
        "modello": "Modello", "codice_produttore": "CP-1",
        "categoria_merceologica": "cablaggio", "quantita": 1,
        "unita_misura": "pz", "link_acquisto": "https://esempio.it/p/1",
        "tier_piattaforma": "italia", "piattaforma_nome": "Esempio",
        "prezzo_corrente": 10.0,
        "data_verifica_link": datetime.now().date().isoformat(),
        "fattura_disponibile": "elettronica_it", "garanzia_mesi": 24,
        "note_acquistabilita": "Verificata.", "punteggio_acquistabilita": 4,
        "monopolista": True,
    }
    v.update(extra)
    return v


def _selftest_esito_verifica():
    """Casi sullo stato intermedio 'da_verificare_manualmente' nel registro."""
    import tempfile
    casi = []
    def gate(voci):
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False,
                                         encoding="utf-8") as f:
            yaml.safe_dump({"voci": voci}, f, allow_unicode=True)
            path = f.name
        try:
            return check_registro_materiale(path, 30)
        finally:
            Path(path).unlink(missing_ok=True)

    e, w = gate([_voce_finta("mat-001")])
    casi.append(("registro: voce accettata 4/4 -> 0 errori 0 warning",
                 len(e) == 0 and len(w) == 0))

    e, w = gate([_voce_finta("mat-002", punteggio_acquistabilita=2)])
    casi.append(("registro: punteggio 2 senza flag -> errore bloccante",
                 len(e) == 1 and "punteggio" in e[0]))

    e, w = gate([_voce_finta("mat-003", punteggio_acquistabilita=2,
                             esito_verifica="da_verificare_manualmente",
                             motivo_verifica="bot_block")])
    casi.append(("registro: punteggio 2 con esito da_verificare_manualmente "
                 "-> nessun errore, warning", len(e) == 0 and len(w) >= 2))
    casi.append(("registro: lo stato intermedio declassa a GIALLO, non a ROSSO",
                 stato_materiale(len(e), len(w)) == "GIALLO"))

    e, w = gate([_voce_finta("mat-004", punteggio_acquistabilita=2,
                             flag_verifica_manuale=True)])
    casi.append(("registro: flag_verifica_manuale equivale allo stato intermedio",
                 len(e) == 0 and len(w) >= 2))

    e, w = gate([_voce_finta("mat-005", esito_verifica="scartato")])
    casi.append(("registro: esito_verifica 'scartato' -> errore bloccante",
                 len(e) == 1 and "scartato" in e[0]))

    e, w = gate([_voce_finta("mat-006", esito_verifica="pippo")])
    casi.append(("registro: esito_verifica sconosciuto -> errore bloccante",
                 len(e) == 1 and "non riconosciuto" in e[0]))
    return casi


def selftest():
    """Self-test offline delle due regole di gate (nessun accesso di rete)."""
    casi = [
        ("fonti: 0 errori -> VERDE", stato_fonti(0, 3) == "VERDE"),
        ("fonti: warning non declassano", stato_fonti(0, 9) == "VERDE"),
        ("fonti: 5 errori -> GIALLO", stato_fonti(5, 0) == "GIALLO"),
        ("fonti: 6 errori -> ROSSO", stato_fonti(6, 0) == "ROSSO"),
        ("materiale: 0 errori 0 warning -> VERDE", stato_materiale(0, 0) == "VERDE"),
        ("materiale: 0 errori con warning -> GIALLO", stato_materiale(0, 1) == "GIALLO"),
        ("materiale: 3 errori -> GIALLO", stato_materiale(3, 0) == "GIALLO"),
        ("materiale: 4 errori -> ROSSO", stato_materiale(4, 0) == "ROSSO"),
        ("campi obbligatori fonti = 15", len(CAMPI_FONTI) == 15),
        ("campi obbligatori materiale = 16", len(CAMPI_MATERIALE) == 16),
    ]
    casi += _selftest_esito_verifica()
    falliti = [n for n, ok in casi if not ok]
    for n, ok in casi:
        print(f"[{'OK' if ok else 'FAIL'}] {n}")
    print(f"Self-test quality_gate: {'SUPERATO' if not falliti else 'FALLITO'} "
          f"({len(casi) - len(falliti)}/{len(casi)})")
    return 0 if not falliti else 1


def main():
    ap = argparse.ArgumentParser(description="Quality gate della skill ricerca-internet.")
    ap.add_argument("--modalita", choices=("fonti", "materiale"),
                    help="Modalità della sessione (obbligatoria salvo --selftest)")
    ap.add_argument("--versione", help="Codice versione (r.x.y o l.x.y)")
    ap.add_argument("--registro", help="Path del registro YAML")
    ap.add_argument("--db", default="03_DATABASE/editorial.sqlite")
    ap.add_argument("--piano", help="Path del piano (default: <cartella>/piano_<vers>.md)")
    ap.add_argument("--snapshot", help="Path dello snapshot versionato")
    ap.add_argument("--output", help="Path del rapporto")
    ap.add_argument("--giorni-validita", type=int, default=30,
                    help="Giorni entro cui la verifica link è fresca (modalità materiale)")
    ap.add_argument("--regime-conferma", choices=("puntuale", "batch"), default="puntuale",
                    help="Regime di conferma dichiarato nel piano di sessione")
    ap.add_argument("--selftest", action="store_true",
                    help="Esegue il self-test offline delle regole di gate ed esce")
    args = ap.parse_args()

    if args.selftest:
        return selftest()
    if not args.modalita:
        ap.error("--modalita è obbligatoria (fonti|materiale), salvo --selftest")
    if not args.versione:
        ap.error("--versione è obbligatoria (salvo --selftest)")

    stato, errori, warning, output = esegui(
        args.modalita, args.versione, args.registro, args.db, args.piano,
        args.snapshot, args.output, args.giorni_validita, args.regime_conferma)
    print(f"Quality gate {args.modalita} {args.versione}: stato={stato}, "
          f"errori={errori}, warning={warning}, rapporto={output}")
    return {"VERDE": 0, "GIALLO": 1, "ROSSO": 2}[stato]


if __name__ == "__main__":
    sys.exit(main())
