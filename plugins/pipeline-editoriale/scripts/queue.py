#!/usr/bin/env python3
"""queue.py — coda di pubblicazione, dosaggio, SLA della firma (stazione 12). Non pubblica mai.

Uso (il config risolve calendar.queue_file rispetto alla propria cartella):
    python scripts/queue.py <config.yaml> enqueue  <content_dir> <channel_id> [--now ISO]     contenuto «pronto» → awaiting_signature + slot proposto
    python scripts/queue.py <config.yaml> sign     <content_id> <channel_id> [--now ISO]      firmato → approved
    python scripts/queue.py <config.yaml> schedule <content_id> <channel_id> <ISO>            slot confermato dal firmatario → scheduled
    python scripts/queue.py <config.yaml> publish  <content_id> <channel_id> <YYYY-MM-DD>     pubblicato (atto umano) → published
    python scripts/queue.py <config.yaml> return   <content_id> <channel_id> <verdetto>       rimandato → returned
    python scripts/queue.py <config.yaml> drop     <content_id> <channel_id>                  scartato → dropped
    python scripts/queue.py <config.yaml> status   [--now ISO]                                SLA, agganci scaduti, coda
    python scripts/queue.py <config.yaml> week     [--now ISO]                                vista della finestra corrente e dosaggio
    python scripts/queue.py <config.yaml> dosage   <channel_id> <cta_kind> [--now ISO]        la CTA proposta rientra nella quota? (exit 1 se no)

Quote di dosaggio per kind della destinazione: none/subscribe/community → pure; tool/diagnostic/page → tool_cta; call → call_cta.
Il file della coda è JSONL; ogni riga un rendering. calendar.auto_publish è false per costruzione: questo script
non conosce alcuna piattaforma.
"""
import argparse
import datetime as dt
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

import yaml

WD = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
QUOTA = {"none": "pure", "subscribe": "pure", "community": "pure", "tool": "tool_cta", "diagnostic": "tool_cta", "page": "tool_cta", "call": "call_cta"}


def load(cfg_path):
    cfg = yaml.safe_load(Path(cfg_path).read_text(encoding="utf-8"))
    qf = (Path(cfg_path).parent / cfg["calendar"]["queue_file"]).resolve()
    qf.parent.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in qf.read_text(encoding="utf-8").splitlines() if l.strip()] if qf.exists() else []
    return cfg, qf, rows


def save(qf, rows):
    qf.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def now_of(a):
    return dt.datetime.fromisoformat(a.now) if getattr(a, "now", None) else dt.datetime.now()


def find(rows, cid, ch):
    return next((r for r in rows if r["content_id"] == cid and r["channel"] == ch), None)


def window_key(cfg, when):
    """Chiave della finestra di dosaggio: settimana ISO se window_days=7, mese di calendario se 28–31, altrimenti blocchi di N giorni dal 2024-01-01."""
    w = cfg["routing"]["dosage"]["window_days"]
    day = when.date() if isinstance(when, dt.datetime) else when
    if w == 7:
        y, wk, _ = day.isocalendar()
        return f"{y}-W{wk:02d}"
    if 28 <= w <= 31:
        return day.strftime("%Y-%m")
    return f"B{w}-{(day - dt.date(2024, 1, 1)).days // w}"


TRANSITIONS = {
    "awaiting_signature": {"approved", "returned", "dropped"},
    "approved": {"scheduled", "returned", "dropped"},
    "scheduled": {"published", "returned", "dropped"},
    "published": set(), "returned": set(), "dropped": set(),
}


def used_in_window(cfg, rows, channel, when):
    """Uso della finestra che contiene `when` sui canali soggetti a dosaggio; un canale fuori da applies_to_channels non è dosato."""
    key = window_key(cfg, when)
    d = cfg["routing"]["dosage"]
    chans = d.get("applies_to_channels") or [channel]
    used = {"pure": 0, "tool_cta": 0, "call_cta": 0}
    if channel not in chans:
        return key, used, False
    for r in rows:
        if r["channel"] in chans and r.get("dosage_window") == key and r["state"] not in ("returned", "dropped"):
            used[QUOTA.get(r.get("cta_kind", "none"), "pure")] += 1
    return key, used, True


def next_slot(cfg, rows, channel, after):
    slots = [s for s in cfg["calendar"].get("slots", []) if s["channel"] == channel]
    taken = {r.get("proposed_slot") for r in rows if r["state"] in ("awaiting_signature", "approved", "scheduled")}
    if not slots:
        return None
    for day in range(0, 62):
        date = (after + dt.timedelta(days=day)).date()
        for s in sorted(slots, key=lambda s: s["time"]):
            match = (s.get("weekday") and WD[s["weekday"]] == date.weekday()) or (s.get("day_of_month") and s["day_of_month"] == date.day)
            if match:
                cand = dt.datetime.combine(date, dt.time.fromisoformat(s["time"]))
                if cand > after and cand.isoformat(timespec="minutes") not in taken:
                    return cand.isoformat(timespec="minutes")
    return None


def sla_for(cfg, channel):
    ch = next((c for c in cfg["channels"] if c["id"] == channel), {})
    return ch.get("signature_sla_hours") or cfg["calendar"]["human_signature_sla_hours"]


def set_contract_status(qf, row, state):
    cd = Path(row.get("content_dir", ""))
    if not cd.is_absolute():
        cd = qf.parent.parent / cd  # relativo alla cartella di progetto (quella del config)
    p = cd / "contract.yaml"
    if p.exists():
        txt = p.read_text(encoding="utf-8")
        import re as _re
        txt = _re.sub(r"(?m)^status:.*$", f"status: {state}", txt)
        p.write_text(txt, encoding="utf-8")


def cmd_enqueue(cfg, qf, rows, a):
    now = now_of(a)
    contract = yaml.safe_load((Path(a.content_dir) / "contract.yaml").read_text(encoding="utf-8"))
    cta_kind = (contract.get("cta") or {}).get("decision", "none")
    old = find(rows, contract["content_id"], a.channel_id)
    if old and old["state"] not in ("returned", "dropped"):
        return {"error": f"rendering già in coda nello stato '{old['state']}': non si rimette in coda ciò che è in attesa, approvato o pubblicato"}
    warn = []
    slot = next_slot(cfg, rows, a.channel_id, now)  # primo slot libero dopo «pronto»
    sla_h = sla_for(cfg, a.channel_id)
    if slot is None:
        warn.append(f"nessuno slot in calendar.slots per il canale {a.channel_id}: lo slot va concordato con il firmatario")
    elif dt.datetime.fromisoformat(slot) < now + dt.timedelta(hours=sla_h):
        warn.append(f"lo slot proposto {slot} cade entro lo SLA della firma ({sla_h} h): la firma va data prima dello slot, altrimenti si passa al successivo")
    when = dt.datetime.fromisoformat(slot) if slot else now  # il dosaggio si conta nella finestra in cui il contenuto ESCE
    key, used, dosed = used_in_window(cfg, rows, a.channel_id, when)
    quota = QUOTA.get(cta_kind, "pure")
    if dosed:
        if used[quota] >= cfg["routing"]["dosage"][quota]:
            warn.append(f"quota {quota} esaurita nella finestra {key} ({used[quota]}/{cfg['routing']['dosage'][quota]}): rivedere la CTA (stazione 06) o slittare")
        if sum(used.values()) >= cfg["routing"]["dosage"]["total"]:
            warn.append(f"tetto totale {cfg['routing']['dosage']['total']} raggiunto nella finestra {key}: il contenuto slitta")
    itype = next((t for t in cfg["intake"]["types"] if t["id"] == contract.get("intake_type")), {})
    try:
        rel_dir = str(Path(a.content_dir).resolve().relative_to(qf.parent.parent))
    except ValueError:
        rel_dir = str(Path(a.content_dir).resolve())
    row = {"content_id": contract["content_id"], "channel": a.channel_id, "state": "awaiting_signature", "ready_at": now.isoformat(timespec="minutes"),
           "signed_at": None, "proposed_slot": slot, "cta_kind": cta_kind, "pillar": contract.get("pillar"),
           "dosage_window": key, "intake_type": contract.get("intake_type"), "time_bound": bool(itype.get("time_bound")),
           "content_dir": rel_dir, "notes": "; ".join(warn)}
    set_contract_status(qf, row, "awaiting_signature")
    if old:
        rows[rows.index(old)] = row
    else:
        rows.append(row)
    save(qf, rows)
    return {"enqueued": row, "warnings": warn}


def _transition(rows, qf, a, state, **extra):
    r = find(rows, a.content_id, a.channel_id)
    if not r:
        return {"error": "rendering non in coda"}
    if state not in TRANSITIONS.get(r["state"], set()):
        return {"error": f"transizione non ammessa: {r['state']} → {state} (ammesse: {', '.join(sorted(TRANSITIONS.get(r['state'], set())) ) or 'nessuna'})"}
    r["state"] = state
    r.update(extra)
    save(qf, rows)
    set_contract_status(qf, r, state)
    return {"updated": r}


def cmd_sign(cfg, qf, rows, a):
    return _transition(rows, qf, a, "approved", signed_at=now_of(a).isoformat(timespec="minutes"))


def cmd_schedule(cfg, qf, rows, a):
    return _transition(rows, qf, a, "scheduled", proposed_slot=a.slot)


def cmd_publish(cfg, qf, rows, a):
    return _transition(rows, qf, a, "published", published_at=a.date)


def cmd_return(cfg, qf, rows, a):
    ids = {v["id"] for v in cfg["review"]["verdicts"]}
    if a.verdict not in ids:
        return {"error": f"verdetto '{a.verdict}' non fra review.verdicts: {sorted(ids)}"}
    return _transition(rows, qf, a, "returned", verdict=a.verdict)


def cmd_drop(cfg, qf, rows, a):
    return _transition(rows, qf, a, "dropped")


def cmd_status(cfg, qf, rows, a):
    now = now_of(a)
    sla = cfg["calendar"]["human_signature_sla_hours"]
    fresh = cfg["intake"]["freshness_days"]["news"]
    waiting, over_sla, expired = [], [], []
    for r in rows:
        if r["state"] == "awaiting_signature":
            hours = (now - dt.datetime.fromisoformat(r["ready_at"])).total_seconds() / 3600
            item = {"content_id": r["content_id"], "channel": r["channel"], "hours_waiting": round(hours, 1), "proposed_slot": r.get("proposed_slot"), "sla_hours": sla_for(cfg, r["channel"])}
            waiting.append(item)
            if hours > sla_for(cfg, r["channel"]):
                over_sla.append(item)
            if r.get("time_bound") and hours > fresh * 24:
                expired.append(item)
    return {"now": now.isoformat(timespec="minutes"), "awaiting_signature": waiting, "over_sla": over_sla, "sla_hours": sla, "hook_expired": expired,
            "counts": {s: sum(1 for r in rows if r["state"] == s) for s in ("awaiting_signature", "approved", "scheduled", "published", "returned", "dropped")}}


def cmd_week(cfg, qf, rows, a):
    now = now_of(a)
    key = window_key(cfg, now)
    d = cfg["routing"]["dosage"]
    chans = d.get("applies_to_channels") or []
    _, used, _ = used_in_window(cfg, rows, chans[0] if chans else "", now)
    items = sorted([r for r in rows if r.get("dosage_window") == key], key=lambda r: r.get("proposed_slot") or "")
    return {"window": key, "items": [{"slot": r.get("proposed_slot"), "channel": r["channel"], "content_id": r["content_id"], "pillar": r.get("pillar"), "cta": r.get("cta_kind"), "state": r["state"]} for r in items],
            "dosage": {k: f"{used[k]}/{d[k]}" for k in ("pure", "tool_cta", "call_cta")}, "total": f"{sum(used.values())}/{d['total']}"}


def cmd_dosage(cfg, qf, rows, a):
    now = now_of(a)
    key, used, dosed = used_in_window(cfg, rows, a.channel_id, now)
    quota = QUOTA.get(a.cta_kind, "pure")
    if not dosed:
        return {"window": key, "quota": quota, "allowed": True, "note": f"il canale {a.channel_id} non è fra routing.dosage.applies_to_channels: nessun tetto"}
    ok = used[quota] < cfg["routing"]["dosage"][quota] and sum(used.values()) < cfg["routing"]["dosage"]["total"]
    return {"window": key, "quota": quota, "used": used[quota], "limit": cfg["routing"]["dosage"][quota], "allowed": ok, **({} if ok else {"error": "quota esaurita: decisione none o slittamento"})}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("enqueue"); p.add_argument("content_dir"); p.add_argument("channel_id"); p.add_argument("--now")
    p = sub.add_parser("sign"); p.add_argument("content_id"); p.add_argument("channel_id"); p.add_argument("--now")
    p = sub.add_parser("schedule"); p.add_argument("content_id"); p.add_argument("channel_id"); p.add_argument("slot")
    p = sub.add_parser("publish"); p.add_argument("content_id"); p.add_argument("channel_id"); p.add_argument("date")
    p = sub.add_parser("return"); p.add_argument("content_id"); p.add_argument("channel_id"); p.add_argument("verdict")
    p = sub.add_parser("drop"); p.add_argument("content_id"); p.add_argument("channel_id")
    for name in ("status", "week"):
        p = sub.add_parser(name); p.add_argument("--now")
    p = sub.add_parser("dosage"); p.add_argument("channel_id"); p.add_argument("cta_kind"); p.add_argument("--now")
    a = ap.parse_args()
    cfg, qf, rows = load(a.config)
    out = globals()["cmd_" + a.cmd](cfg, qf, rows, a)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 1 if "error" in out else 0


if __name__ == "__main__":
    sys.exit(main())
