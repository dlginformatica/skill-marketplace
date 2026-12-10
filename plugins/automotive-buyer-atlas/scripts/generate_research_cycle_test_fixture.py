#!/usr/bin/env python3
import argparse, json
from pathlib import Path


parser = argparse.ArgumentParser(description="Genera fixture del ciclo ricerca anti-misero")
parser.add_argument("--before-depth-report", type=Path, required=True)
parser.add_argument("--after-depth-report", type=Path, required=True)
parser.add_argument("--gaps", type=Path, required=True)
parser.add_argument("--ledger", type=Path, required=True)
args = parser.parse_args()
before = json.loads(args.before_depth_report.read_text(encoding="utf-8")); after = json.loads(args.after_depth_report.read_text(encoding="utf-8"))
after_units = {item["unit_id"]: item for item in after.get("units", [])}
gaps, entries = [], []
for index, unit in enumerate((item for item in before.get("units", []) if item.get("status") == "red"), 1):
    current = after_units.get(unit["unit_id"])
    if not current or current.get("status") != "green": raise SystemExit(f"Unità after verde mancante: {unit['unit_id']}")
    gap_id, source_id, negative_id = f"gap-{index:03d}", f"source-new-{index:03d}", f"negative-search-{index:03d}"
    gap = {
        "gap_id":gap_id,"unit_id":unit["unit_id"],"chapter":unit["chapter"],"severity":"critical" if index == 1 else "high",
        "missing":unit.get("gaps", ["sostanza","evidenze","utilità buyer"]),
        "queries":[f"fixture model year mercato {unit['chapter']} dati tecnici"],
        "preferred_source_classes":["official","instrumented_test","regulator"],"status":"closed",
        "new_sources":[{"id":source_id,"url":f"https://example.org/fixture-source-{index}","source_class":"official","accessed_at":"2026-08-26T12:00:00Z","claim_ids":[f"fixture-claim-{index}"]}],
        "negative_searches":([{"id":negative_id,"query":f"fixture ricerca alternativa {index}","source_classes":["official","regulator"],"searched_at":"2026-08-26T12:05:00Z","outcome":"Nessun secondo dataset pubblico; limite dichiarato."}] if index == 1 else [])
    }
    gaps.append(gap)
    entries.append({"unit_id":unit["unit_id"],"before_sha256":unit["sha256"],"after_sha256":current["sha256"],"gap_ids":[gap_id],"new_source_ids":[source_id],"research_negative_log_ids":[negative_id] if index == 1 else [],"change_summary":"Aggiunti fatti verificabili, metodo, fonte e conseguenza decisionale; rimosse formulazioni generiche.","review_status":"verified"})
payload_gaps = {"schema_version":1,"test_fixture":True,"gaps":gaps}
payload_ledger = {"schema_version":1,"test_fixture":True,"publication_id":"fixture-publication","revision_id":"R02","entries":entries}
for path, payload in ((args.gaps,payload_gaps),(args.ledger,payload_ledger)):
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"RESEARCH_CYCLE_FIXTURE — {len(gaps)} gap")
