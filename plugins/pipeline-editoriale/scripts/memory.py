#!/usr/bin/env python3
"""memory.py — memoria editoriale su file JSONL (stazione 08): registra, misura, suggerisce.

Uso (il config risolve memory.store rispetto alla propria cartella):
    python scripts/memory.py <config.yaml> register <content_dir> <channel_id> --final <file> [--published YYYY-MM-DD]
    python scripts/memory.py <config.yaml> publish  <content_id> <channel_id> <YYYY-MM-DD>
    python scripts/memory.py <config.yaml> perf     <content_id> <channel_id> <valore> [--date YYYY-MM-DD]
    python scripts/memory.py <config.yaml> due      [--today YYYY-MM-DD]      rilevazioni di performance scadute
    python scripts/memory.py <config.yaml> gap      [--today YYYY-MM-DD]      copertura dei pillar vs target_share
    python scripts/memory.py <config.yaml> suggest  [--today YYYY-MM-DD]      riproponibili + pillar scoperti
    python scripts/memory.py <config.yaml> lookup   <parola...>               contenuti già trattati sul tema
    python scripts/memory.py <config.yaml> weights  [--today YYYY-MM-DD]      pesi proposti per fonti e hook (per il meta-loop)
    l'output è sempre JSON.

Registra solo versioni firmate (il file finale passato con --final): la bozza non entra mai.
Le fasce di performance sono calcolate dalle soglie del config, mai a occhio. I pesi proposti
sono variazioni entro parameters_loop.max_change_per_round e restano proposte: il config
cambia solo per approvazione umana (stazione 10). Nessun dato personale entra qui.
"""
import argparse
import datetime as dt
import hashlib
import json
import sys

# Console Windows (cp1252) e caratteri non ASCII nei report: forza UTF-8 su stdout/stderr (equivale a PYTHONUTF8=1)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

from collections import Counter, defaultdict
from pathlib import Path

import yaml


def load(cfg_path):
    cfg = yaml.safe_load(Path(cfg_path).read_text(encoding="utf-8"))
    store = (Path(cfg_path).parent / cfg["memory"]["store"]).resolve()
    store.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return cfg, store, rows


def save(store, rows):
    store.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def d(s):
    return dt.date.fromisoformat(s)


def find(rows, cid, ch):
    for r in rows:
        if r["content_id"] == cid and r["channel"] == ch:
            return r
    return None


def band(cfg, value, channel=None):
    ch = next((c for c in cfg["channels"] if c["id"] == channel), {}) if channel else {}
    t = ch.get("performance_thresholds") or cfg["memory"]["performance"]["thresholds"]
    return "high" if value >= t["high"] else "medium" if value >= t["medium"] else "low"


def cmd_register(cfg, store, rows, a):
    cdir = Path(a.content_dir)
    contract = yaml.safe_load((cdir / "contract.yaml").read_text(encoding="utf-8"))
    final = Path(a.final)
    text = final.read_text(encoding="utf-8")
    fields = contract.get("fields", {})
    tally_rounds = sorted(cdir.glob("pantheon/round-*/tally.json"))
    verdicts = [json.loads(t.read_text(encoding="utf-8")).get("verdict") for t in tally_rounds]
    row = {
        "content_id": contract["content_id"], "channel": a.channel_id, "pillar": contract.get("pillar"),
        "thesis": fields.get("thesis"), "hook_type": fields.get("hook_type"), "voice": contract.get("voice"),
        "cta": f"{contract.get('cta', {}).get('decision', 'none')}:{contract.get('cta', {}).get('destination', '')}".rstrip(":"),
        "source_ref": contract.get("source_ref"), "source_ids": contract.get("source_ids") or [], "intake_type": contract.get("intake_type"),
        "approved_at": dt.date.today().isoformat(), "published_at": a.published,
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "final_text_path": str(final),
        "words": len(text.split()), "performance": None, "frames_used": contract.get("frames_used") or [],
        "gate_rounds": len(tally_rounds), "verdict_history": verdicts,
    }
    if a.published:
        row["republishable_after"] = (d(a.published) + dt.timedelta(days=cfg["memory"]["republish_after_days"])).isoformat()
        row["performance_due"] = (d(a.published) + dt.timedelta(days=cfg["memory"]["performance"]["check_after_days"])).isoformat()
    old = find(rows, row["content_id"], a.channel_id)
    if old:
        rows[rows.index(old)] = row
    else:
        rows.append(row)
    save(store, rows)
    return {"registered": row}


def cmd_publish(cfg, store, rows, a):
    r = find(rows, a.content_id, a.channel_id)
    if not r:
        return {"error": "contenuto non registrato: prima `register` con il file firmato"}
    r["published_at"] = a.date
    r["republishable_after"] = (d(a.date) + dt.timedelta(days=cfg["memory"]["republish_after_days"])).isoformat()
    r["performance_due"] = (d(a.date) + dt.timedelta(days=cfg["memory"]["performance"]["check_after_days"])).isoformat()
    save(store, rows)
    return {"updated": r}


def cmd_perf(cfg, store, rows, a):
    r = find(rows, a.content_id, a.channel_id)
    if not r:
        return {"error": "contenuto non registrato"}
    ch = next((c for c in cfg["channels"] if c["id"] == a.channel_id), {})
    r["performance"] = {"checked_at": a.date or dt.date.today().isoformat(), "metric": ch.get("performance_metric") or cfg["memory"]["performance"]["metric"], "value": a.value, "band": band(cfg, a.value, a.channel_id), "thresholds": (ch.get("performance_thresholds") or cfg["memory"]["performance"]["thresholds"])}
    save(store, rows)
    return {"updated": r["performance"], "content_id": a.content_id, "channel": a.channel_id}


def cmd_due(cfg, store, rows, a):
    today = d(a.today) if a.today else dt.date.today()
    due = [{"content_id": r["content_id"], "channel": r["channel"], "due": r["performance_due"]} for r in rows if r.get("performance_due") and not r.get("performance") and d(r["performance_due"]) <= today]
    return {"today": today.isoformat(), "performance_due": due}


def cmd_gap(cfg, store, rows, a):
    today = d(a.today) if a.today else dt.date.today()
    win = cfg["memory"].get("gap_analysis_window_days", 90)
    recent = [r for r in rows if r.get("published_at") and today - d(r["published_at"]) <= dt.timedelta(days=win)]
    counts = Counter()
    for pillar, cid in {(r["pillar"], r["content_id"]) for r in recent}:  # un contenuto conta una volta, non una per rendering
        counts[pillar] += 1
    total = sum(counts.values())
    out = []
    for p in cfg["memory"]["pillars"]:
        share = counts[p["id"]] / total if total else 0.0
        target = p.get("target_share")
        out.append({"pillar": p["id"], "published": counts[p["id"]], "share": round(share, 3), "target": target, "gap": round((target - share), 3) if target is not None else None})
    uncovered = sorted([o for o in out if o["gap"] is not None and o["gap"] > 0], key=lambda o: -o["gap"])
    return {"window_days": win, "total_published": total, "pillars": out, "uncovered_by_priority": [o["pillar"] for o in uncovered]}


def cmd_suggest(cfg, store, rows, a):
    today = d(a.today) if a.today else dt.date.today()
    repub = []
    for r in rows:
        if r.get("republishable_after") and d(r["republishable_after"]) <= today:
            perf = (r.get("performance") or {}).get("band")
            repub.append({"content_id": r["content_id"], "channel": r["channel"], "pillar": r["pillar"], "thesis": r["thesis"], "band": perf, "frames_available": cfg["memory"]["frames"], "condition": "solo con sviluppo verificato entro intake.freshness_days.reactivation (scheda 01)"})
    repub.sort(key=lambda x: {"high": 0, "medium": 1, "low": 2, None: 3}[x["band"]])
    gap = cmd_gap(cfg, store, rows, a)
    return {"republishable": repub, "uncovered_pillars": gap["uncovered_by_priority"]}


def cmd_lookup(cfg, store, rows, a):
    words = [w.lower() for w in a.words]
    hits = [r for r in rows if any(w in (r.get("thesis") or "").lower() or w in r["content_id"].lower() for w in words)]
    return {"query": words, "hits": [{"content_id": r["content_id"], "channel": r["channel"], "published_at": r.get("published_at"), "thesis": r["thesis"], "band": (r.get("performance") or {}).get("band")} for r in hits]}


def cmd_weights(cfg, store, rows, a):
    """Pesi proposti: media della fascia (high=1, medium=0.5, low=0) per fonte e per hook, mossi verso il config entro il tetto."""
    step = cfg["parameters_loop"].get("max_change_per_round", 0.2)
    min_n = cfg["parameters_loop"].get("min_sample", 5)
    score = {"high": 1.0, "medium": 0.5, "low": 0.0}
    by_hook, by_src = defaultdict(list), defaultdict(list)
    for r in rows:
        b = (r.get("performance") or {}).get("band")
        if not b:
            continue
        by_hook[r.get("hook_type")].append(score[b])
        for sid in r.get("source_ids") or []:  # attribuzione solo per id dichiarato nel contratto, mai per sottostringa
            by_src[sid].append(score[b])
    proposals = []
    for s in cfg["intake"]["sources"]:
        vals = by_src.get(s["id"], [])
        if len(vals) < min_n:
            proposals.append({"path": f"intake.sources[{s['id']}].weight", "current": s.get("weight", 0.5), "proposed": None, "n": len(vals), "note": f"campione insufficiente (< {min_n})"})
            continue
        target = sum(vals) / len(vals)
        cur = s.get("weight", 0.5)
        delta = max(-step * cur, min(step * cur, target - cur)) if cur else (target * step)
        proposals.append({"path": f"intake.sources[{s['id']}].weight", "current": cur, "proposed": round(cur + delta, 3), "n": len(vals), "mean_band_score": round(target, 2)})
    hooks = {h: {"n": len(v), "mean_band_score": round(sum(v) / len(v), 2)} for h, v in by_hook.items()}
    rated = sum(1 for r in rows if r.get("performance"))
    return {"sample": {"rated": rated, "unrated_excluded": len(rows) - rated}, "sources": proposals, "hooks": hooks, "rule": "proposte per il meta-loop (stazione 10): entrano nel config solo dopo validate_config e approvazione umana"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("register"); p.add_argument("content_dir"); p.add_argument("channel_id"); p.add_argument("--final", required=True); p.add_argument("--published")
    p = sub.add_parser("publish"); p.add_argument("content_id"); p.add_argument("channel_id"); p.add_argument("date")
    p = sub.add_parser("perf"); p.add_argument("content_id"); p.add_argument("channel_id"); p.add_argument("value", type=float); p.add_argument("--date")
    for name in ("due", "gap", "suggest", "weights"):
        p = sub.add_parser(name); p.add_argument("--today")
    p = sub.add_parser("lookup"); p.add_argument("words", nargs="+")
    a = ap.parse_args()
    cfg, store, rows = load(a.config)
    out = globals()["cmd_" + a.cmd](cfg, store, rows, a)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 1 if "error" in out else 0


if __name__ == "__main__":
    sys.exit(main())
