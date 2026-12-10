#!/usr/bin/env python3
"""Confronta conformità before/after per requisito, area e livello complessivo."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Confronta due report conformità")
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()
    before = json.loads(args.before.read_text(encoding="utf-8"))
    after = json.loads(args.after.read_text(encoding="utf-8"))
    before_req = {item["id"]:item for item in before.get("requirements", [])}
    after_req = {item["id"]:item for item in after.get("requirements", [])}
    ids = sorted(set(before_req) | set(after_req))
    requirements = []
    for requirement_id in ids:
        old, new = before_req.get(requirement_id, {}), after_req.get(requirement_id, {})
        old_score, new_score = old.get("score"), new.get("score")
        delta = round(new_score-old_score,2) if isinstance(old_score,(int,float)) and isinstance(new_score,(int,float)) else None
        requirements.append({"id":requirement_id,"label":new.get("label",old.get("label")),"before":old_score,"after":new_score,"delta":delta})
    before_areas = {item["id"]:item for item in before.get("areas", [])}
    after_areas = {item["id"]:item for item in after.get("areas", [])}
    areas = []
    for area_id in sorted(set(before_areas)|set(after_areas)):
        old, new = before_areas.get(area_id,{}), after_areas.get(area_id,{})
        old_score, new_score = old.get("score"), new.get("score")
        areas.append({"id":area_id,"label":new.get("label",old.get("label")),"before":old_score,"after":new_score,"delta":round(new_score-old_score,2) if isinstance(old_score,(int,float)) and isinstance(new_score,(int,float)) else None})
    payload = {"publication_id":after.get("publication_id"),"before_level":before.get("level"),"after_level":after.get("level"),"level_delta":round(float(after.get("level",0))-float(before.get("level",0)),2),"areas":areas,"requirements":requirements,"remaining_revision_plan":after.get("revision_plan",[])}
    args.json_report.parent.mkdir(parents=True, exist_ok=True)
    args.json_report.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    lines=["# Conformità before/after","",f"**Livello:** {payload['before_level']}/10 → {payload['after_level']}/10 (**{payload['level_delta']:+.2f}**) ","","| Area | Prima | Dopo | Δ |","|---|---:|---:|---:|"]
    lines.extend(f"| {item['label']} | {item['before']} | {item['after']} | {item['delta'] if item['delta'] is not None else 'N/A'} |" for item in areas)
    lines.extend(["","## Requisito per requisito","","| ID | Requisito | Prima | Dopo | Δ |","|---|---|---:|---:|---:|"])
    lines.extend(f"| {item['id']} | {item['label']} | {item['before']} | {item['after']} | {item['delta'] if item['delta'] is not None else 'N/A'} |" for item in requirements)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"DELTA_CONFORMITÀ {payload['level_delta']:+.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
