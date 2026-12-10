#!/usr/bin/env python3
"""run_gate.py — esegue in un solo comando tutti i controlli deterministici di un contenuto.

Uso:
    python scripts/run_gate.py <config.yaml> <cartella_contenuto> [--stage contract|master|full]
                               [--denylist file] [--fix-typography] [--json]

Convenzioni della cartella contenuto (contents/<content_id>/):
    contract.yaml                       contratto editoriale (stazione 02)
    master.md                           master (stazione 03/04)
    renderings/<channel_id>.md          un rendering per canale (stazione 05)
    renderings/<channel_id>.comment.md  primo commento, se cta_position=first_comment
    renderings/<channel_id>.pdf|.docx   rendering documentale, accanto al .md canonico
    lateral/*.md                        insight della sorgente laterale usati da questo contenuto,
                                        già anonimizzati (stazione 09)

--stage contract  : solo config + contratto (gate della stazione 02, il master non esiste ancora)
--stage master    : config + contratto + master contro il canale master (prima del gate 04)
--stage full      : tutto (default; prerequisito della revisione finale 07)

Il contratto è verificato nella struttura (campi obbligatori non vuoti e non segnaposto) e nei
riferimenti al config (voce, pillar, tipo di ingresso, principio di hook, tipo di conseguenza,
canale master e rendering, destinazione CTA, test di contestabilità compilato). Il master è
controllato contro i limiti del canale master. I rendering previsti dal contratto devono esistere
tutti; i canali documentali con formato pdf o docx devono avere il file, verificato (PDF: OCR;
DOCX: testo + conversione in PDF + OCR). Il contratto è validato anche contro
assets/contratto.schema.yaml.
Un controllo non eseguibile (strumento assente, denylist assente) è un FAIL, non un PASS:
il revisore umano non deve mai vedere un fallimento meccanico né un controllo saltato in silenzio.
Esce 0 solo se ogni passo è PASS.
"""
import argparse
import json
import re
import subprocess
import sys

# Console Windows (cp1252) e caratteri non ASCII nei report: forza UTF-8 su stdout/stderr (equivale a PYTHONUTF8=1)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PLACEHOLDER_RE = re.compile(r"\[(?:FONTE DA VERIFICARE|TODO|TBD|XXX)\]|\{\{.*?\}\}|lorem ipsum|da definire", re.I)


def run(script, *args):
    cmd = [sys.executable, str(HERE / script), *map(str, args), "--json"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError:
        data = {"items": [{"status": "FAIL", "check": "script terminato con errore", "detail": (r.stderr or r.stdout).strip()[-300:]}]}
    return r.returncode, data


def items(fails, warns=()):
    return {"items": [{"status": "FAIL", "check": f, "detail": ""} for f in fails] + [{"status": "WARN", "check": w, "detail": ""} for w in warns]}


def schema_check(contract):
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        return ["jsonschema non installato: schema del contratto non verificato"]
    schema = yaml.safe_load((HERE.parent / "assets" / "contratto.schema.yaml").read_text(encoding="utf-8"))
    return [f"schema {'/'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}" for e in Draft202012Validator(schema).iter_errors(contract)]


HEADER_FIELDS = ("Titolo", "Versione", "Data", "Autori", "Hash", "Classificazione")


def header_check(text, classification):
    """Header obbligatorio dei rendering documentali: tabella con i sei campi e classificazione coerente col canale."""
    head = text[:2500]
    fails = [f"header: manca la riga '| {f} |'" for f in HEADER_FIELDS if not re.search(rf"^\|\s*{f}\s*\|", head, flags=re.M | re.I)]
    m = re.search(r"^\|\s*Classificazione\s*\|\s*([^|]+?)\s*\|", head, flags=re.M | re.I)
    if m and classification and m.group(1).strip().upper() != classification.upper():
        fails.append(f"header: classificazione '{m.group(1).strip()}' diversa da quella del canale/progetto '{classification}'")
    return fails


def check_contract(cfg, contract):
    fails, warns = [], []
    fails += schema_check(contract)
    fields = contract.get("fields", {}) or {}
    for f in cfg.get("contract", {}).get("required_fields", []):
        v = fields.get(f)
        flat = json.dumps(v, ensure_ascii=False) if v is not None else ""
        if not v or (isinstance(v, str) and not v.strip()):
            fails.append(f"campo '{f}' mancante o vuoto")
        elif PLACEHOLDER_RE.search(flat):
            warns.append(f"campo '{f}' contiene un segnaposto: ammesso in 02, bloccante in 07")
    ids = lambda sec, key=None: {x["id"] for x in (cfg.get(sec, {}).get(key, []) if key else cfg.get(sec, [])) or []}
    if contract.get("voice") and contract["voice"] not in ids("voices"):
        fails.append(f"voice '{contract['voice']}' non definita nel config")
    if contract.get("pillar") and contract["pillar"] not in ids("memory", "pillars"):
        fails.append(f"pillar '{contract['pillar']}' non definito nel config")
    if contract.get("intake_type") not in ids("intake", "types"):
        fails.append(f"intake_type '{contract.get('intake_type')}' non definito nel config")
    if fields.get("hook_type") and fields["hook_type"] not in cfg.get("contract", {}).get("hook_principles", []):
        fails.append(f"hook_type '{fields['hook_type']}' non è fra contract.hook_principles")
    cons = fields.get("consequence") or {}
    ctype = cons.get("type") if isinstance(cons, dict) else None
    if ctype and ctype not in cfg.get("contract", {}).get("consequence_types", []):
        fails.append(f"consequence.type '{ctype}' non è fra contract.consequence_types")
    fc = fields.get("format_channel") or {}
    channels = ids("channels")
    if isinstance(fc, dict):
        if fc.get("master") not in channels:
            fails.append(f"format_channel.master '{fc.get('master')}' non è un canale definito")
        for r in fc.get("renderings", []) or []:
            if r not in channels:
                fails.append(f"format_channel.renderings: canale '{r}' non definito")
    if cfg.get("intake", {}).get("why_now_required", True) and not (contract.get("why_now") or "").strip():
        fails.append("why_now vuoto con intake.why_now_required attivo")
    if not ((contract.get("contestability") or {}).get("who_disagrees") or "").strip():
        fails.append("contestability.who_disagrees vuoto: il test di contestabilità non è stato fatto")
    cta = contract.get("cta") or {}
    if cta.get("decision") and cta["decision"] != "none":
        if cta.get("destination") not in ids("routing", "destinations"):
            fails.append(f"cta.destination '{cta.get('destination')}' non è fra routing.destinations")
        if not (cta.get("justification") or "").strip():
            fails.append("cta.justification vuota con una CTA decisa")
    return fails, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("content_dir", type=Path)
    ap.add_argument("--stage", choices=["contract", "master", "full"], default="full")
    ap.add_argument("--denylist", type=Path, help="denylist per check_anonymization (default: lateral_source.anonymization.denylist_file relativo al config)")
    ap.add_argument("--fix-typography", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cfg = yaml.safe_load(a.config.read_text(encoding="utf-8"))
    channels = {c["id"]: c for c in cfg.get("channels", [])}
    typ = cfg.get("typography", {}) or {}
    results = []

    def record(name, code, data):
        results.append({"step": name, "ok": code == 0, "detail": data})
        if not a.json:
            print(f"[{'PASS' if code == 0 else 'FAIL'}] {name}")
            for it in data.get("items", []):
                if it["status"] != "PASS":
                    print(f"        {it['status']}: {it['check']}{(' — ' + it['detail']) if it.get('detail') else ''}")

    code, data = run("validate_config.py", a.config)
    record("config valido", code, items(data.get("errors", [])))

    contract_path = a.content_dir / "contract.yaml"
    contract = {}
    if contract_path.exists():
        contract = yaml.safe_load(contract_path.read_text(encoding="utf-8")) or {}
        fails, warns = check_contract(cfg, contract)
        if a.stage == "full":
            ph_c = PLACEHOLDER_RE.findall(json.dumps(contract.get("fields", {}), ensure_ascii=False) + (contract.get("source_ref") or ""))
            fails += [f"segnaposto residuo nel contratto (bloccante in 07): {p}" for p in ph_c[:5]]
            warns = [w for w in warns if "segnaposto" not in w]
        record("contratto completo e coerente col config", 0 if not fails else 1, items(fails, warns))
    else:
        record("contratto presente", 1, items(["contract.yaml assente: nessuna generazione senza contratto"]))
    if a.stage == "contract":
        return finish(results, a)

    fc = (contract.get("fields") or {}).get("format_channel") or {}
    master_channel = fc.get("master") if isinstance(fc, dict) else None
    master = a.content_dir / "master.md"
    if master.exists():
        text = master.read_text(encoding="utf-8")
        ph = PLACEHOLDER_RE.findall(text)
        if a.stage == "full":
            record("master senza segnaposto", 0 if not ph else 1, items([f"segnaposto residuo: {p}" for p in ph[:5]]))
        elif ph:
            record("master: segnaposto presenti (ammessi fino a 07)", 0, items([], [f"da risolvere prima della revisione finale: {p}" for p in ph[:5]]))
        code, data = run("check_symmetry.py", a.config, master)
        record("master: segnali AI", code, data)
        if master_channel in channels:
            flags = ["--allow-placeholders"] + (["--skip-cta"] if a.stage == "master" else [])  # i segnaposto li giudica il passo dedicato
            code, data = run("check_rendering.py", a.config, master_channel, master, *flags)
            record(f"master: limiti del canale master ({master_channel})", code, data)
            mch = channels[master_channel]
            if typ.get("enabled") and (mch.get("kind") == "document" or mch.get("render")) and "md" in (typ.get("targets") or ["md"]):
                code, data = run("check_typography.py", a.config, master)
                record("master: tipografia (canale documentale)", code, data)
        else:
            record("master: canale master noto", 1, items(["format_channel.master non definito: impossibile verificare i limiti"]))
    else:
        record("master presente", 1, items(["master.md assente"]))
    if a.stage == "master":
        return finish(results, a)

    rdir = a.content_dir / "renderings"
    expected = list(fc.get("renderings", []) or []) if isinstance(fc, dict) else []
    existing = {p.stem for p in rdir.glob("*.md") if not p.name.endswith(".comment.md")} if rdir.exists() else set()
    missing = [r for r in expected if r not in existing]
    record("rendering previsti dal contratto tutti presenti", 0 if not missing else 1, items([f"manca renderings/{m}.md" for m in missing]))

    for md in sorted(rdir.glob("*.md")) if rdir.exists() else []:
        if md.name.endswith(".comment.md"):
            continue
        cid = md.stem
        if cid not in channels:
            record(f"rendering {cid}", 1, items([f"canale '{cid}' non definito nel config"]))
            continue
        ch = channels[cid]
        text = md.read_text(encoding="utf-8")
        ph = PLACEHOLDER_RE.findall(text)
        record(f"rendering {cid}: senza segnaposto", 0 if not ph else 1, items([f"segnaposto residuo: {p}" for p in ph[:5]]))
        if cfg.get("traceability", {}).get("header_required") and (ch.get("kind") == "document" or ch.get("render")):
            hdr_fails = header_check(text, ch.get("classification") or cfg["project"].get("classification"))
            record(f"rendering {cid}: header documentale", 0 if not hdr_fails else 1, items(hdr_fails))
        extra = []
        comment = rdir / f"{cid}.comment.md"
        if comment.exists():
            extra = ["--cta-comment", comment]
        code, data = run("check_rendering.py", a.config, cid, md, *extra)
        record(f"rendering {cid}: limiti di canale", code, data)
        code, data = run("check_symmetry.py", a.config, md)
        record(f"rendering {cid}: segnali AI", code, data)
        rnd = ch.get("render") or {}
        fmts = list(rnd.get("formats") or ([rnd["format"]] if rnd.get("format") else []))
        documentale = ch.get("kind") == "document" or bool(rnd)
        if typ.get("enabled") and documentale and "md" in (typ.get("targets") or ["md"]):
            fix = ["--fix"] if a.fix_typography else []
            code, data = run("check_typography.py", a.config, md, *fix)
            record(f"rendering {cid}: tipografia", code, data)
        if typ.get("enabled") and "pdf" in fmts and "pdf" in (typ.get("targets") or []):
            pdf = rdir / f"{cid}.pdf"
            if pdf.exists():
                code, data = run("verify_pdf_ocr.py", a.config, md, pdf)
                record(f"rendering {cid}: PDF ↔ canonico (OCR)", code, data)
            else:
                record(f"rendering {cid}: PDF presente", 1, items([f"renderings/{cid}.pdf assente: il canale richiede il rendering PDF verificato"]))
        if typ.get("enabled") and "docx" in fmts and "docx" in (typ.get("targets") or []):
            docx = rdir / f"{cid}.docx"
            if docx.exists():
                code, data = run("verify_docx.py", a.config, md, docx)
                record(f"rendering {cid}: DOCX ↔ canonico (testo + resa a video)", code, data)
            else:
                record(f"rendering {cid}: DOCX presente", 1, items([f"renderings/{cid}.docx assente: il canale richiede il rendering DOCX verificato"]))

    ldir = a.content_dir / "lateral"
    itype = next((t for t in cfg["intake"]["types"] if t["id"] == contract.get("intake_type")), {})
    lateral_files = sorted(ldir.glob("*.md")) if ldir.exists() else []
    if itype.get("requires_anonymization"):
        record("materiale laterale presente (tipo di ingresso con anonimizzazione obbligatoria)", 0 if lateral_files else 1,
               items([] if lateral_files else [f"intake_type '{itype['id']}' richiede lateral/<insight>.md verificato: cartella vuota o assente"]))
    deny = ["--denylist", a.denylist] if a.denylist else []
    for src in sorted(ldir.glob("*.md")) if ldir.exists() else []:
        code, data = run("check_anonymization.py", a.config, src, *deny)
        record(f"sorgente laterale {src.name}: anonimizzazione", code, data)

    return finish(results, a)


def finish(results, a):
    ok = all(r["ok"] for r in results)
    warns = sum(len([i for i in r["detail"].get("items", []) if i["status"] == "WARN"]) for r in results)
    if a.json:
        print(json.dumps({"content_dir": str(a.content_dir), "stage": a.stage, "ok": ok, "warnings": warns, "results": results}, ensure_ascii=False, indent=2))
    else:
        print(f"\nGATE DETERMINISTICO ({a.stage}): {'PASS' if ok else 'FAIL'} — {sum(not r['ok'] for r in results)} passi falliti su {len(results)}, {warns} avvisi da registrare nel ledger")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
