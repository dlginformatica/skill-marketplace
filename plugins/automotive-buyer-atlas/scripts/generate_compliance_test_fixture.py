#!/usr/bin/env python3
"""Genera assessment di test before/after per lo scoring di conformità."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def make_assessment(requirements: dict, after: bool) -> dict:
    observations = []
    for requirement in requirements.get("requirements", []):
        requirement_id = requirement["id"]
        if not after and requirement_id == "QA-05":
            observations.append({"requirement_id":requirement_id,"applicable":False,"not_applicable_reason":"Fixture: interfaccia non inclusa nel perimetro campione","dimensions":{},"evidence":["fixture-na"],"rationale":"Non applicabile nella fixture","findings":[],"revision_action":""})
            continue
        value = 10 if after else (5 if requirement_id in {"DEL-06", "DEL-07", "BUY-05"} else 8)
        observations.append({
            "requirement_id": requirement_id,
            "applicable": True,
            "not_applicable_reason": None,
            "dimensions": {dimension:value for dimension in requirement.get("dimensions", [])},
            "evidence": [f"fixture-evidence-{requirement_id.lower()}"],
            "rationale": "Fixture di test completa" if after else "Fixture di test con conformità parziale",
            "findings": [] if after else (["Copertura da completare"] if value < 10 else []),
            "revision_action": "" if after else "Completare e verificare il requisito",
        })
    return {"schema_version":1,"publication_id":"fixture-publication","revision_id":"R02" if after else "R01","assessed_at":"2026-08-26T12:00:00Z","assessor":"fixture","observations":observations}


def main() -> int:
    parser = argparse.ArgumentParser(description="Fixture conformità before/after")
    parser.add_argument("--requirements", type=Path, required=True)
    parser.add_argument("--before-assessment", type=Path, required=True)
    parser.add_argument("--before-gates", type=Path, required=True)
    parser.add_argument("--after-assessment", type=Path, required=True)
    parser.add_argument("--after-gates", type=Path, required=True)
    args = parser.parse_args()
    requirements = json.loads(args.requirements.read_text(encoding="utf-8"))
    gate_ids = sorted({str(item["gate_id"]) for item in requirements.get("requirements", []) if item.get("hard_gate") and item.get("gate_id")})
    write(args.before_assessment, make_assessment(requirements, False))
    write(args.after_assessment, make_assessment(requirements, True))
    write(args.before_gates, {"schema_version":1,"gates":[{"id":gate_id,"status":"red" if gate_id == "photo" else "green","report_path":f"fixture-{gate_id}.json","sha256":f"fixture-{gate_id}"} for gate_id in gate_ids]})
    write(args.after_gates, {"schema_version":1,"gates":[{"id":gate_id,"status":"green","report_path":f"fixture-{gate_id}.json","sha256":f"fixture-{gate_id}"} for gate_id in gate_ids]})
    print(f"COMPLIANCE_FIXTURE — {len(requirements.get('requirements', []))} requisiti")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
