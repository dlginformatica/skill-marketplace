#!/usr/bin/env python3
"""Gate bloccante su copertura multi-auto e refresh dei simulatori."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class Gate:
    name: str
    passed: bool
    metric: str
    threshold: str
    issues: list[str]


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def bool_gate(name: str, payload: dict[str, Any], keys: tuple[str, ...]) -> Gate:
    missing = [key for key in keys if payload.get(key) is not True]
    return Gate(name, not missing, f"{len(keys) - len(missing)}/{len(keys)}", "100%", [f"{key} non verificato." for key in missing])


def main() -> int:
    parser = argparse.ArgumentParser(description="Verifica copertura dei simulatori.")
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--coverage", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_output", type=Path)
    args = parser.parse_args()

    catalog = load(args.catalog)
    coverage = load(args.coverage)
    expected = {item.get("id") for item in catalog.get("vehicles", []) if item.get("publication_status") == "published"}
    declared = set(coverage.get("publication_vehicle_ids", []))
    finance = set(coverage.get("financial_simulator_vehicle_ids", []))
    usage = set(coverage.get("usage_simulator_vehicle_ids", []))
    gates = [
        Gate("Catalogo dichiarato", declared == expected, f"{len(declared & expected)}/{len(expected)}", "100%", [f"Mancante/eccedente: {item}" for item in sorted(declared ^ expected)]),
        Gate("Copertura simulatore finanziario", finance == expected, f"{len(finance & expected)}/{len(expected)}", "100%", [f"Mancante/eccedente: {item}" for item in sorted(finance ^ expected)]),
        Gate("Copertura simulatore d'impiego", usage == expected, f"{len(usage & expected)}/{len(expected)}", "100%", [f"Mancante/eccedente: {item}" for item in sorted(usage ^ expected)]),
        bool_gate("Refresh commerciale", coverage.get("commercial_refresh", {}), ("button_present", "source_and_freshness_visible", "cache_and_fallback_explicit", "manual_overrides_preserved")),
        bool_gate("Refresh energetico", coverage.get("energy_refresh", {}), ("refresh_on_mount", "manual_button_present", "source_and_freshness_visible", "cache_and_fallback_explicit", "manual_overrides_preserved")),
        bool_gate("Confronto TCO", coverage.get("ownership_comparison", {}), ("annual_km_input", "ownership_years_input", "total_km_visible", "full_hybrid_phev_diesel_present", "absolute_monthly_per_km_delta_visible", "tco_and_cash_separated", "principal_not_double_counted_with_depreciation")),
        bool_gate("Scenari persistenti", coverage.get("saved_scenarios", {}), ("save", "load", "duplicate", "delete", "export", "local_only")),
    ]
    tests = coverage.get("tests", {})
    failed = tests.get("failed")
    cases = tests.get("cases", [])
    test_issues = []
    if failed != 0:
        test_issues.append(f"Test falliti: {failed!r}.")
    if not isinstance(cases, list) or len(cases) < 10:
        test_issues.append("Mancano i dieci casi minimi di feed, copertura, TCO e persistenza.")
    gates.append(Gate("Test simulatori", not test_issues, f"failed={failed}; casi={len(cases) if isinstance(cases, list) else 0}", "0 falliti; >=10 casi", test_issues))

    passed = all(gate.passed for gate in gates)
    lines = [
        "# Gate copertura simulatori",
        "",
        f"**Esito:** {'VERDE' if passed else 'ROSSO'}",
        "",
        "| Gate | Esito | Misura | Soglia |",
        "|---|---|---:|---:|",
    ]
    for gate in gates:
        lines.append(f"| {gate.name} | {'PASS' if gate.passed else 'FAIL'} | {gate.metric} | {gate.threshold} |")
    for gate in gates:
        if gate.issues:
            lines.extend(["", f"## Rilievi — {gate.name}", ""])
            lines.extend(f"- {issue}" for issue in gate.issues)
    lines.extend(["", "> Tutte le vetture pubblicate devono comparire in entrambi i simulatori; i benchmark non sono vetture pubblicate.", ""])
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines), encoding="utf-8")
    if args.json_output:
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(json.dumps({"passed": passed, "overall": "VERDE" if passed else "ROSSO", "gates": [asdict(gate) for gate in gates]}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{'VERDE' if passed else 'ROSSO'} — report: {args.report}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
