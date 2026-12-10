#!/usr/bin/env python3
"""Calcola conformità 1–10 per requisito, area e pubblicazione."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


GREEN = {"green", "verde", "pass", "passed"}
RED = {"red", "rosso", "fail", "failed"}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def band(score: float) -> str:
    if score < 3: return "non conforme grave"
    if score < 5: return "conformità bassa"
    if score < 7: return "conformità parziale"
    if score < 9: return "conformità alta"
    if score < 10: return "conformità eccellente"
    return "conformità piena verificata"


def main() -> int:
    parser = argparse.ArgumentParser(description="Score conformità pubblicazione 1–10")
    parser.add_argument("--requirements", type=Path, required=True)
    parser.add_argument("--assessment", type=Path, required=True)
    parser.add_argument("--gates", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()
    registry, assessment, gates_payload = load(args.requirements), load(args.assessment), load(args.gates)
    observations = {item.get("requirement_id"): item for item in assessment.get("observations", [])}
    gates = {item.get("id"): str(item.get("status", "unknown")).lower() for item in gates_payload.get("gates", [])}
    errors: list[str] = []
    rows = []
    for requirement in registry.get("requirements", []):
        requirement_id = requirement["id"]
        observation = observations.get(requirement_id)
        if not observation:
            errors.append(f"Assessment mancante: {requirement_id}")
            observation = {"applicable":True,"dimensions":{},"evidence":[],"rationale":"","findings":["Assessment mancante"],"revision_action":"Compilare assessment"}
        if observation.get("applicable") is False:
            if not observation.get("not_applicable_reason"):
                errors.append(f"{requirement_id}: non applicabile senza motivo")
            rows.append({**requirement,"applicable":False,"score":None,"raw_score":None,"gate_status":None,"evidence":observation.get("evidence", []),"rationale":observation.get("not_applicable_reason"),"findings":observation.get("findings", []),"revision_action":observation.get("revision_action", "")})
            continue
        dimensions = observation.get("dimensions", {})
        expected = requirement.get("dimensions", [])
        values = []
        for dimension in expected:
            value = dimensions.get(dimension)
            if not isinstance(value, (int, float)) or not 1 <= value <= 10:
                errors.append(f"{requirement_id}: dimensione {dimension} deve essere 1–10")
                value = 1
            values.append(float(value))
        if not observation.get("evidence"):
            errors.append(f"{requirement_id}: evidenza mancante")
        if not str(observation.get("rationale", "")).strip():
            errors.append(f"{requirement_id}: rationale mancante")
        raw_score = sum(values) / len(values) if values else 1.0
        gate_id = requirement.get("gate_id")
        gate_status = gates.get(gate_id) if gate_id else None
        score = raw_score
        if gate_id:
            if gate_status in RED:
                score = min(score, 3.0)
            elif gate_status not in GREEN:
                errors.append(f"{requirement_id}: gate {gate_id} non verificato")
                score = min(score, 3.0)
        score = round(max(1.0, min(10.0, score)), 2)
        if score < 10 and not str(observation.get("revision_action", "")).strip():
            errors.append(f"{requirement_id}: revisione richiesta ma azione assente")
        rows.append({**requirement,"applicable":True,"raw_score":round(raw_score,2),"score":score,"gate_status":gate_status,"evidence":observation.get("evidence", []),"rationale":observation.get("rationale"),"findings":observation.get("findings", []),"revision_action":observation.get("revision_action", "")})

    area_results = []
    for area_id, area in registry.get("areas", {}).items():
        members = [row for row in rows if row["area"] == area_id and row["applicable"]]
        weight = sum(float(row.get("weight", 1)) for row in members)
        score = sum(row["score"] * float(row.get("weight", 1)) for row in members) / weight if weight else None
        area_results.append({"id":area_id,"label":area.get("label"),"weight":area.get("weight",1),"score":round(score,2) if score is not None else None,"applicable_requirements":len(members)})
    applicable_areas = [area for area in area_results if area["score"] is not None]
    total_area_weight = sum(float(area["weight"]) for area in applicable_areas)
    weighted = sum(area["score"] * float(area["weight"]) for area in applicable_areas) / total_area_weight if total_area_weight else 1.0
    hard_scores = [row["score"] for row in rows if row["applicable"] and row.get("hard_gate")]
    minimum_hard = min(hard_scores) if hard_scores else 1.0
    cap = 10.0
    if minimum_hard < 4: cap = 3.0
    elif minimum_hard < 6: cap = 5.0
    elif minimum_hard < 8: cap = 7.0
    level = round(max(1.0, min(weighted, cap)), 2)
    target = float(registry.get("target_level", 9))
    hard_target = float(registry.get("minimum_hard_requirement_score", 8))
    passed = not errors and level >= target and minimum_hard >= hard_target
    revision_plan = sorted((row for row in rows if row["applicable"] and row["score"] < 10), key=lambda row: (not row.get("hard_gate",False), row["score"], -float(row.get("weight",1))))
    result = {"overall":"VERDE" if passed else "ROSSO","publication_id":assessment.get("publication_id"),"revision_id":assessment.get("revision_id"),"level":level,"weighted_score_before_cap":round(weighted,2),"hard_gate_cap":cap,"minimum_hard_requirement_score":round(minimum_hard,2),"band":band(level),"target_level":target,"areas":area_results,"requirements":rows,"revision_plan":[{"id":row["id"],"area":row["area"],"score":row["score"],"hard_gate":row.get("hard_gate",False),"action":row.get("revision_action"),"findings":row.get("findings",[])} for row in revision_plan],"errors":errors}
    atomic_json(args.json_report, result)
    lines = ["# Conformità pubblicazione alla skill", "", f"**Esito:** {result['overall']}  ", f"**Livello:** **{level:.2f}/10** — {result['band']}  ", f"**Media prima del cap:** {weighted:.2f}; **cap hard gate:** {cap:.1f}; **minimo hard requirement:** {minimum_hard:.2f}", "", "## Aree", "", "| Area | Score | Requisiti applicabili |", "|---|---:|---:|"]
    lines.extend(f"| {area['label']} | {area['score'] if area['score'] is not None else 'N/A'} | {area['applicable_requirements']} |" for area in area_results)
    lines.extend(["", "## Requisiti", "", "| ID | Requisito | Score | Hard | Gate | Azione |", "|---|---|---:|---:|---:|---|"])
    lines.extend(f"| {row['id']} | {row['label']} | {row['score'] if row['score'] is not None else 'N/A'} | {'SÌ' if row.get('hard_gate') else 'NO'} | {row.get('gate_status') or '—'} | {row.get('revision_action') or '—'} |" for row in rows)
    lines.extend(["", "## Piano revisione prioritario", ""])
    lines.extend(f"{index}. **{item['id']}** · {item['score']}/10 — {item['action']}" for index, item in enumerate(result["revision_plan"],1))
    if errors:
        lines.extend(["", "## Errori di assessment", "", *[f"- {error}" for error in errors]])
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{result['overall']} — livello {level:.2f}/10")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
