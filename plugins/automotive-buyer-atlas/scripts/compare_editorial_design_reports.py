#!/usr/bin/env python3
import argparse, json
from pathlib import Path


parser = argparse.ArgumentParser(description="Confronta due assessment/report del design editoriale")
parser.add_argument("--before-assessment", type=Path, required=True)
parser.add_argument("--after-assessment", type=Path, required=True)
parser.add_argument("--report", type=Path, required=True)
parser.add_argument("--json", dest="json_report", type=Path, required=True)
args = parser.parse_args()
before = json.loads(args.before_assessment.read_text(encoding="utf-8")); after = json.loads(args.after_assessment.read_text(encoding="utf-8"))
before_map = {item["id"]:float(item.get("score",0)) for item in before.get("dimensions",[])}; after_map = {item["id"]:float(item.get("score",0)) for item in after.get("dimensions",[])}
ids = sorted(set(before_map) | set(after_map)); rows=[]
for dimension_id in ids:
    old, new = before_map.get(dimension_id,0), after_map.get(dimension_id,0); rows.append({"id":dimension_id,"before":old,"after":new,"delta":round(new-old,2)})
all_ten = bool(rows) and all(item["after"] == 10 for item in rows)
payload={"overall":"VERDE" if all_ten else "ROSSO","publication_id":after.get("publication_id"),"before_revision":before.get("revision_id"),"after_revision":after.get("revision_id"),"dimensions":rows,"all_after_at_10":all_ten}
args.json_report.parent.mkdir(parents=True,exist_ok=True); args.json_report.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
table="\n".join(f"| {item['id']} | {item['before']:.0f} | {item['after']:.0f} | {item['delta']:+.0f} |" for item in rows)
args.report.parent.mkdir(parents=True,exist_ok=True); args.report.write_text(f"# Confronto design editoriale\n\n**Esito: {payload['overall']}**\n\n| Dimensione | Before | After | Delta |\n|---|---:|---:|---:|\n{table}\n",encoding="utf-8")
print(f"{payload['overall']} — {len(rows)} dimensioni — after 10/10={all_ten}")
raise SystemExit(0 if all_ten else 1)
