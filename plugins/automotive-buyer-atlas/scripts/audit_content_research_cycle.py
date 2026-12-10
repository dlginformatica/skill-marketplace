#!/usr/bin/env python3
import argparse, json, re
from pathlib import Path


SHA = re.compile(r"^[a-f0-9]{64}$")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


parser = argparse.ArgumentParser(description="Verifica il ciclo anti-misero ricerca→riscrittura→riesame")
parser.add_argument("--gaps", type=Path, required=True)
parser.add_argument("--ledger", type=Path, required=True)
parser.add_argument("--before-depth-report", type=Path, required=True)
parser.add_argument("--after-depth-report", type=Path, required=True)
parser.add_argument("--report", type=Path, required=True)
parser.add_argument("--json", dest="json_report", type=Path, required=True)
args = parser.parse_args()
gaps, ledger = load(args.gaps).get("gaps", []), load(args.ledger).get("entries", [])
before, after = load(args.before_depth_report), load(args.after_depth_report)
entries = {item.get("unit_id"): item for item in ledger}
errors: list[str] = []
source_ids: set[str] = set(); negative_ids: set[str] = set()
for gap in gaps:
    gap_id, unit_id = gap.get("gap_id"), gap.get("unit_id")
    if not gap_id or not unit_id: errors.append("Gap senza gap_id/unit_id"); continue
    if gap.get("status") not in {"closed", "documented_unavailable"}: errors.append(f"{gap_id}: stato non chiuso")
    if not gap.get("queries"): errors.append(f"{gap_id}: query di ricerca assenti")
    if len(set(gap.get("preferred_source_classes", []))) < 2: errors.append(f"{gap_id}: classi fonte insufficienti")
    new_sources, negatives = gap.get("new_sources", []), gap.get("negative_searches", [])
    if not new_sources and not negatives: errors.append(f"{gap_id}: nessuna ricerca documentata")
    for source in new_sources:
        if not isinstance(source, dict) or not all(source.get(key) for key in ("id","url","source_class","accessed_at")): errors.append(f"{gap_id}: nuova fonte incompleta"); continue
        if not str(source["url"]).startswith(("http://","https://")): errors.append(f"{gap_id}: URL fonte non valido")
        source_ids.add(source["id"])
    for search in negatives:
        if not isinstance(search, dict) or not all(search.get(key) for key in ("id","query","source_classes","searched_at","outcome")): errors.append(f"{gap_id}: ricerca negativa incompleta"); continue
        negative_ids.add(search["id"])
    entry = entries.get(unit_id)
    if not entry: errors.append(f"{gap_id}: ledger mancante per {unit_id}"); continue
    if gap_id not in entry.get("gap_ids", []): errors.append(f"{gap_id}: non collegato al ledger")
for unit_id, entry in entries.items():
    before_sha, after_sha = entry.get("before_sha256"), entry.get("after_sha256")
    if not SHA.fullmatch(str(before_sha or "")) or not SHA.fullmatch(str(after_sha or "")): errors.append(f"{unit_id}: checksum before/after non validi")
    elif before_sha == after_sha: errors.append(f"{unit_id}: contenuto non modificato")
    if entry.get("review_status") != "verified": errors.append(f"{unit_id}: revisione non verificata")
    if not entry.get("change_summary"): errors.append(f"{unit_id}: change_summary assente")
    unknown_sources = set(entry.get("new_source_ids", [])) - source_ids
    unknown_negatives = set(entry.get("research_negative_log_ids", [])) - negative_ids
    if unknown_sources: errors.append(f"{unit_id}: fonti non presenti nel gap {sorted(unknown_sources)}")
    if unknown_negatives: errors.append(f"{unit_id}: ricerche negative non presenti {sorted(unknown_negatives)}")
if before.get("overall") != "ROSSO": errors.append("Report profondità before non rosso")
if after.get("overall") != "VERDE": errors.append("Report profondità after non verde")
if int(after.get("red_paragraphs", 1)) or int(after.get("red_chapters", 1)): errors.append("Rilievi profondità residui")
status = "VERDE" if not errors else "ROSSO"
payload = {"overall":status,"gaps":len(gaps),"ledger_entries":len(entries),"new_sources":len(source_ids),"negative_searches":len(negative_ids),"errors":errors}
args.json_report.parent.mkdir(parents=True,exist_ok=True); args.json_report.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
args.report.parent.mkdir(parents=True,exist_ok=True); args.report.write_text(f"# Gate ciclo ricerca anti-misero\n\n**Esito: {status}**\n\n| Metrica | Valore |\n|---|---:|\n| Lacune | {len(gaps)} |\n| Unità revisionate | {len(entries)} |\n| Nuove fonti | {len(source_ids)} |\n| Ricerche negative | {len(negative_ids)} |\n\n## Rilievi\n\n" + ("Nessuno." if not errors else "\n".join(f"- {item}" for item in errors)) + "\n",encoding="utf-8")
print(f"{status} — {len(gaps)} gap — {len(source_ids)} fonti — {len(negative_ids)} ricerche negative")
raise SystemExit(0 if not errors else 1)
