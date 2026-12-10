#!/usr/bin/env python3
"""Calcola screening, matrice pesata e ranking condizionale da dati già verificati."""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Confronto buyer multipiano e multilivello")
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()

    profile = json.loads(args.profile.read_text(encoding="utf-8"))
    matrix = json.loads(args.matrix.read_text(encoding="utf-8"))
    errors: list[str] = []
    if profile.get("completed") is not True:
        errors.append("Profilo buyer non completato")
    weights = profile.get("plane_weights", {})
    if not weights or any(not isinstance(value, (int, float)) or value < 0 for value in weights.values()) or sum(weights.values()) <= 0:
        errors.append("Pesi buyer non validi")
    total_weight = float(sum(weights.values()) or 1)
    normalized = {key: float(value) / total_weight for key, value in weights.items()}
    vehicle_ids = matrix.get("vehicle_ids", [])
    screening_rows = matrix.get("screening", [])
    screened_ids = {row.get("vehicle_id") for row in screening_rows if isinstance(row.get("passed"), bool)}
    missing_screening = sorted(set(vehicle_ids) - screened_ids)
    if missing_screening:
        errors.append(f"Screening mancante per: {missing_screening}")
    excluded = {
        row.get("vehicle_id")
        for row in screening_rows
        if row.get("passed") is False
    }
    minimum_coverage = float(matrix.get("minimum_weight_coverage", 0.8))
    results = []
    for vehicle_id in vehicle_ids:
        plane_scores: dict[str, list[tuple[float, float]]] = {}
        for metric in matrix.get("metrics", []):
            if metric.get("vehicle_id") != vehicle_id or metric.get("score") is None:
                continue
            plane = metric.get("plane")
            score = float(metric["score"])
            confidence = float(metric.get("confidence", 1))
            if plane not in weights or not 0 <= score <= 100 or not 0 <= confidence <= 1:
                errors.append(f"Metrica non valida: {vehicle_id}/{plane}")
                continue
            plane_scores.setdefault(plane, []).append((score, confidence))
        covered_weight = sum(normalized[plane] for plane in plane_scores)
        weighted_score = 0.0
        for plane, entries in plane_scores.items():
            confidence_sum = sum(confidence for _, confidence in entries)
            plane_score = sum(score * confidence for score, confidence in entries) / confidence_sum if confidence_sum else 0
            weighted_score += plane_score * normalized[plane]
        comparable_score = weighted_score / covered_weight if covered_weight else None
        eligible = vehicle_id not in excluded and covered_weight >= minimum_coverage
        if vehicle_id not in excluded and covered_weight < minimum_coverage:
            errors.append(f"Copertura pesi insufficiente per {vehicle_id}: {covered_weight:.1%}")
        results.append({
            "vehicle_id": vehicle_id,
            "screening_passed": vehicle_id not in excluded,
            "weight_coverage": round(covered_weight, 6),
            "score": round(comparable_score, 3) if comparable_score is not None and math.isfinite(comparable_score) else None,
            "ranking_eligible": eligible,
        })
    ranking = sorted((row for row in results if row["ranking_eligible"]), key=lambda row: row["score"], reverse=True)
    for position, row in enumerate(ranking, 1):
        row["rank"] = position
    scenario_pairs = {(row.get("vehicle_id"), row.get("scenario_type")) for row in matrix.get("scenarios", [])}
    required_scenarios = {"standard", "buyer", "stress"}
    for vehicle_id in vehicle_ids:
        missing = sorted(required_scenarios - {scenario for candidate, scenario in scenario_pairs if candidate == vehicle_id})
        if missing:
            errors.append(f"Scenari mancanti per {vehicle_id}: {missing}")
    decision = matrix.get("decision", {})
    if not decision.get("trade_offs") or not decision.get("reversal_conditions"):
        errors.append("Decisione priva di trade-off o condizioni di ribaltamento")
    if not ranking and any(vehicle_id not in excluded for vehicle_id in vehicle_ids):
        errors.append("Nessun veicolo ammesso al ranking nonostante candidati non esclusi")
    payload = {
        "overall": "VERDE" if not errors else "ROSSO",
        "profile_id": profile.get("profile_id"),
        "minimum_weight_coverage": minimum_coverage,
        "results": results,
        "ranking": ranking,
        "levels_completed": ["screening", "matrix", "scenarios", "decision"] if not errors else [],
        "decision": decision,
        "errors": errors,
    }
    atomic_json(args.json_report, payload)
    lines = [
        "# Confronto buyer multipiano e multilivello",
        "",
        f"**Esito:** {payload['overall']}  ",
        f"**Profilo:** `{payload['profile_id']}`",
        "",
        "| Veicolo | Screening | Copertura peso | Score | Ammesso al ranking |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in results:
        score = "—" if row["score"] is None else f"{row['score']:.1f}"
        lines.append(f"| {row['vehicle_id']} | {'PASS' if row['screening_passed'] else 'FAIL'} | {row['weight_coverage']:.1%} | {score} | {'SÌ' if row['ranking_eligible'] else 'NO'} |")
    lines.extend(["", "Il punteggio non sostituisce il giudizio: dati mancanti e condizioni di ribaltamento restano nel report JSON."])
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{payload['overall']} — {len(ranking)} veicoli in ranking")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
