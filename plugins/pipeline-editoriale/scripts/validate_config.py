#!/usr/bin/env python3
"""validate_config.py — valida pipeline.config.yaml contro lo schema e i vincoli di coerenza.

Uso:
    python scripts/validate_config.py <config.yaml> [--schema assets/pipeline.config.schema.yaml] [--json]

Esce con 0 se valido, 1 se invalido, 2 per errori d'uso. Le violazioni di schema e di coerenza
sono elencate una per riga con il percorso del campo. La coerenza copre ciò che lo schema
non può esprimere: riferimenti incrociati fra sezioni, somme di dosaggio, quote dei pillar.
"""
import argparse
import json
import sys

# Console Windows (cp1252) e caratteri non ASCII nei report: forza UTF-8 su stdout/stderr (equivale a PYTHONUTF8=1)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("Manca PyYAML: pip install pyyaml", file=sys.stderr)
    sys.exit(2)

try:
    from jsonschema import Draft202012Validator
except ImportError:  # pragma: no cover
    Draft202012Validator = None


def load_yaml(path: Path):
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def schema_errors(config, schema):
    if Draft202012Validator is None:
        return ["jsonschema non installato (pip install jsonschema): validazione di schema saltata"]
    validator = Draft202012Validator(schema)
    out = []
    for err in sorted(validator.iter_errors(config), key=lambda e: list(e.absolute_path)):
        path = "/".join(str(p) for p in err.absolute_path) or "<root>"
        out.append(f"[schema] {path}: {err.message}")
    return out


def _path_exists(cfg, dotted):
    """Verifica un percorso a punti con notazione [] per gli elenchi (es. channels[].limits)."""
    node = cfg
    for part in dotted.split("."):
        is_list = part.endswith("[]")
        key = part[:-2] if is_list else part
        if not isinstance(node, dict) or key not in node:
            return False
        node = node[key]
        if is_list:
            if not isinstance(node, list) or not node:
                return False
            node = node[0]
    return True


def coherence_errors(cfg):
    errs = []
    ids = lambda section, key="id": {x[key] for x in cfg.get(section, []) if isinstance(x, dict)}
    voice_ids = ids("voices")
    channel_ids = ids("channels")
    intake_ids = {t["id"] for t in cfg.get("intake", {}).get("types", [])}
    criteria_ids = {c["id"] for c in cfg.get("review", {}).get("criteria", [])}

    for section in ("voices", "channels"):
        seen = [x["id"] for x in cfg.get(section, [])]
        dup = sorted({x for x in seen if seen.count(x) > 1})
        if dup:
            errs.append(f"[coerenza] {section}: id duplicati {dup}")
    for section, key in (("intake", "types"), ("intake", "sources"), ("memory", "pillars"), ("routing", "destinations"), ("review", "criteria")):
        seen = [x["id"] for x in cfg.get(section, {}).get(key, []) or []]
        dup = sorted({x for x in seen if seen.count(x) > 1})
        if dup:
            errs.append(f"[coerenza] {section}/{key}: id duplicati {dup}")

    defaults = [v for v in cfg.get("voices", []) if v.get("default")]
    if len(defaults) != 1:
        errs.append(f"[coerenza] voices: serve esattamente una voce con default: true (trovate {len(defaults)})")

    for ch in cfg.get("channels", []):
        v = ch.get("voice")
        if v and v not in voice_ids:
            errs.append(f"[coerenza] channels/{ch['id']}/voice: '{v}' non è una voce definita")
        lim = ch.get("limits", {})
        for lo, hi in (("words_min", "words_max"), ("slides_min", "slides_max"), ("seconds_min", "seconds_max")):
            if lo in lim and hi in lim and lim[lo] > lim[hi]:
                errs.append(f"[coerenza] channels/{ch['id']}/limits: {lo} > {hi}")
        if ch.get("cta_position") == "link_is_cta" and ch.get("link_allowed") is False:
            errs.append(f"[coerenza] channels/{ch['id']}: cta_position=link_is_cta ma link_allowed=false")
        if ch.get("kind") == "document" and not ch.get("render"):
            errs.append(f"[coerenza] channels/{ch['id']}: kind=document richiede la sezione render")

    d = cfg.get("routing", {}).get("dosage", {})
    if d and d.get("pure", 0) + d.get("tool_cta", 0) + d.get("call_cta", 0) != d.get("total", -1):
        errs.append("[coerenza] routing/dosage: pure + tool_cta + call_cta deve essere uguale a total")
    for cid in d.get("applies_to_channels", []) or []:
        if cid not in channel_ids:
            errs.append(f"[coerenza] routing/dosage/applies_to_channels: '{cid}' non è un canale definito")

    for slot in cfg.get("calendar", {}).get("slots", []) or []:
        if slot.get("channel") not in channel_ids:
            errs.append(f"[coerenza] calendar/slots: canale '{slot.get('channel')}' non definito")
        if not slot.get("weekday") and not slot.get("day_of_month"):
            errs.append(f"[coerenza] calendar/slots ({slot.get('channel')}): serve weekday oppure day_of_month")
    for ch in cfg.get("channels", []):
        rnd = ch.get("render") or {}
        if rnd.get("format") and rnd.get("formats") and rnd["format"] not in rnd["formats"]:
            errs.append(f"[coerenza] channels/{ch['id']}/render: format deve comparire in formats")
        typ = cfg.get("typography", {})
        fmts = set(rnd.get("formats") or ([rnd["format"]] if rnd.get("format") else []))
        for f in fmts & {"pdf", "docx"}:
            if typ.get("enabled") and f not in (typ.get("targets") or []):
                errs.append(f"[coerenza] channels/{ch['id']}/render: formato {f} consegnato ma typography.targets non lo include: la verifica sarebbe saltata")
        langs = cfg.get("project", {}).get("languages") or []
        if ch.get("language") and langs and ch["language"] not in langs:
            errs.append(f"[coerenza] channels/{ch['id']}/language: '{ch['language']}' non è fra project.languages")
    for slot in cfg.get("calendar", {}).get("slots", []) or []:
        if slot.get("weekday") and slot.get("day_of_month"):
            errs.append(f"[coerenza] calendar/slots ({slot.get('channel')}): weekday e day_of_month insieme sono ambigui: uno solo")
    TESS = {"it": "ita", "en": "eng", "fr": "fra", "de": "deu", "es": "spa", "pt": "por", "nl": "nld"}
    plangs = cfg.get("project", {}).get("languages") or [cfg.get("project", {}).get("language")]
    ocr_l = set(cfg.get("typography", {}).get("ocr", {}).get("languages") or [])
    if cfg.get("typography", {}).get("enabled") and cfg["typography"].get("ocr", {}).get("enabled"):
        for l in plangs:
            code = TESS.get((l or "")[:2].lower())
            if code and code not in ocr_l:
                errs.append(f"[coerenza] typography/ocr/languages: manca '{code}' per la lingua di consegna '{l}' (project.languages)")

    ls = cfg.get("lateral_source", {})
    if ls.get("enabled") and ls.get("feeds_intake_type") not in intake_ids:
        errs.append("[coerenza] lateral_source/feeds_intake_type: deve essere un tipo di ingresso definito")
    if ls.get("enabled"):
        target = next((t for t in cfg["intake"]["types"] if t["id"] == ls.get("feeds_intake_type")), None)
        if target and not target.get("requires_anonymization"):
            errs.append("[coerenza] lateral_source: il tipo di ingresso alimentato deve avere requires_anonymization: true")

    for ex in cfg.get("gate_master", {}).get("pantheon", {}).get("experts", []):
        for c in ex.get("criteria", []) or []:
            if c not in criteria_ids:
                errs.append(f"[coerenza] gate_master/pantheon/experts/{ex['id']}: criterio '{c}' non definito in review.criteria")

    core = [c for c in cfg.get("review", {}).get("criteria", []) if c.get("core")]
    if not core:
        errs.append("[coerenza] review/criteria: almeno un criterio deve essere core: true")
    verdict_ids = {v["id"] for v in cfg.get("review", {}).get("verdicts", [])}
    for needed in ("approve_ready", "rewrite_partial"):
        if needed not in verdict_ids:
            errs.append(f"[coerenza] review/verdicts: manca il verdetto obbligatorio '{needed}'")
    approve = next((v for v in cfg.get("review", {}).get("verdicts", []) if v["id"] == "approve_ready"), None)
    if approve and approve.get("route_to") != "human_gate":
        errs.append("[coerenza] review/verdicts/approve_ready: deve instradare a human_gate (nessuna pubblicazione automatica)")

    pillars = cfg.get("memory", {}).get("pillars", [])
    shares = [p.get("target_share") for p in pillars if p.get("target_share") is not None]
    if shares and len(shares) != len(pillars):
        errs.append("[coerenza] memory/pillars: target_share va indicata per tutti i pillar o per nessuno")
    if shares and abs(sum(shares) - 1.0) > 0.02:
        errs.append(f"[coerenza] memory/pillars: le target_share sommano a {sum(shares):.2f}, attese 1.00 (±0.02)")
    perf = cfg.get("memory", {}).get("performance", {}).get("thresholds", {})
    if perf and perf.get("high", 0) <= perf.get("medium", 0):
        errs.append("[coerenza] memory/performance/thresholds: high deve essere > medium")

    if cfg.get("calendar", {}).get("auto_publish") is not False:
        errs.append("[coerenza] calendar/auto_publish: deve essere false")

    typ = cfg.get("typography", {})
    if typ.get("enabled") and "pdf" in (typ.get("targets") or []) and not typ.get("ocr", {}).get("enabled"):
        errs.append("[coerenza] typography: target pdf richiede ocr.enabled: true (verifica del rendering)")
    for ch in cfg.get("channels", []):
        fmt = (ch.get("render") or {}).get("format")
        if typ.get("enabled") and fmt in ("pdf", "docx") and fmt not in (typ.get("targets") or []):
            errs.append(f"[coerenza] channels/{ch['id']}: render.format={fmt} ma typography.targets non lo include")

    thr_v = cfg.get("review", {}).get("thresholds", {}).get("missing_core_min_verdict")
    if thr_v and thr_v not in verdict_ids:
        errs.append(f"[coerenza] review/thresholds/missing_core_min_verdict: '{thr_v}' non è fra i verdetti definiti")

    anon = cfg.get("lateral_source", {}).get("anonymization", {}) or {}
    if ls.get("enabled") and not anon.get("entities"):
        errs.append("[coerenza] lateral_source/anonymization/entities: vuoto con sorgente attiva")
    if ls.get("enabled") and not anon.get("denylist_file"):
        errs.append("[coerenza] lateral_source/anonymization/denylist_file: obbligatorio con sorgente attiva (anche un file vuoto)")

    for path in cfg.get("parameters_loop", {}).get("tunable", []) or []:
        if not _path_exists(cfg, path):
            errs.append(f"[coerenza] parameters_loop/tunable: percorso '{path}' non presente nel config")

    return errs


def coherence_warnings(cfg):
    warns = []
    for d in cfg.get("routing", {}).get("destinations", []) or []:
        if d.get("kind") not in (None, "none") and not d.get("url"):
            warns.append(f"routing/destinations/{d['id']}: senza url i rendering useranno un link segnaposto (segnalato dal gate)")
    for v in cfg.get("voices", []):
        if not v.get("sample_refs"):
            warns.append(f"voices/{v['id']}: nessun testo campione (sample_refs): la voce sarà inferita dalla descrizione")
    return warns


def path_warnings(cfg, base):
    warns = []
    for v in cfg.get("voices", []):
        for ref in v.get("sample_refs") or []:
            if not (base / ref).exists():
                warns.append(f"voices/{v['id']}/sample_refs: '{ref}' non esiste rispetto alla cartella del config")
    dl = (cfg.get("lateral_source", {}).get("anonymization") or {}).get("denylist_file")
    if cfg.get("lateral_source", {}).get("enabled") and dl and not (base / dl).exists():
        warns.append(f"lateral_source/anonymization/denylist_file: '{dl}' non esiste: check_anonymization fallirà finché non viene creata (anche vuota)")
    if not (cfg.get("project", {}).get("languages")) and cfg.get("typography", {}).get("ocr", {}).get("languages", []).__len__() > 1:
        warns.append("project/languages non dichiarato ma l'OCR è multilingue: dichiarare le lingue di consegna")
    return warns


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("--schema", type=Path, default=Path(__file__).resolve().parent.parent / "assets" / "pipeline.config.schema.yaml")
    ap.add_argument("--json", action="store_true", help="output in JSON")
    ap.add_argument("--archive", metavar="MOTIVO", help="copia il config in config-history/<data>-<motivo>.yaml prima di modificarlo")
    args = ap.parse_args()

    if not args.config.exists():
        print(f"File non trovato: {args.config}", file=sys.stderr)
        return 2
    cfg = load_yaml(args.config)
    schema = load_yaml(args.schema)
    errors = schema_errors(cfg, schema)
    if not any(e.startswith("[schema]") for e in errors):
        errors += coherence_errors(cfg)
    warnings = (coherence_warnings(cfg) + path_warnings(cfg, args.config.parent)) if not errors else []
    result = {"file": str(args.config), "valid": not errors, "errors": errors, "warnings": warnings}
    if args.archive and not errors:
        import datetime as _dt, shutil as _sh
        hist = args.config.parent / "config-history"
        hist.mkdir(exist_ok=True)
        dest = hist / f"{_dt.datetime.now().strftime('%Y-%m-%d-%H%M%S')}-{args.archive.replace(' ', '_')[:40]}.yaml"
        _sh.copy(args.config, dest)
        result["archived_to"] = str(dest)
    elif args.archive:
        result["archived_to"] = None  # un config non valido non si archivia: prima si corregge
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{'VALIDO' if result['valid'] else 'NON VALIDO'}: {args.config}")
        for e in errors:
            print("  -", e)
        for w in warnings:
            print("  avviso:", w)
        if args.archive:
            print("Archiviato in", result["archived_to"] or "— non archiviato: config non valido")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
