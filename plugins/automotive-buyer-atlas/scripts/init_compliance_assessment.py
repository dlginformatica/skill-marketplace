#!/usr/bin/env python3
"""Inizializza una riga di assessment per ogni requisito canonico."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Inizializza assessment conformità")
    parser.add_argument("--requirements", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--publication-id", required=True)
    parser.add_argument("--revision-id", default="R00")
    args = parser.parse_args()
    registry = json.loads(args.requirements.read_text(encoding="utf-8"))
    observations = []
    for requirement in registry.get("requirements", []):
        observations.append({
            "requirement_id": requirement["id"],
            "applicable": True,
            "not_applicable_reason": None,
            "dimensions": {dimension: None for dimension in requirement.get("dimensions", [])},
            "evidence": [],
            "rationale": "",
            "findings": [],
            "revision_action": ""
        })
    payload = {"schema_version":1,"publication_id":args.publication_id,"revision_id":args.revision_id,"assessed_at":None,"assessor":None,"observations":observations}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ASSESSMENT_INIT — {len(observations)} requisiti")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
