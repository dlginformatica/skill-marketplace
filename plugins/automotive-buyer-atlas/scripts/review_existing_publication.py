#!/usr/bin/env python3
"""Inventaria e verifica una pubblicazione consegnata senza modificarla."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inventory(root: Path) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        relative = path.relative_to(root).as_posix()
        result[relative] = {"sha256": sha256(path), "size": path.stat().st_size}
    return result


def gate_status(path: Path) -> str:
    payload = load_json(path)
    raw = payload.get("overall")
    if raw is None and "passed" in payload:
        raw = "VERDE" if payload.get("passed") is True else "ROSSO"
    status = str(raw or "UNKNOWN").upper()
    if status == "PASS":
        return "VERDE"
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit di pubblicazione Automotive Buyer Atlas già consegnata")
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--inventory", dest="inventory_path", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()

    request = load_json(args.request)
    mode = request.get("mode")
    root = Path(request["publication_root"]).resolve()
    issues_file = Path(request["issues_file"]).resolve()
    checks: list[dict] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "status": "PASS" if passed else "FAIL", "detail": detail})

    add("publication_root", root.is_dir(), str(root))
    add("preserve_originals", request.get("preserve_originals") is True, f"preserve_originals={request.get('preserve_originals')}")
    revision_dir = Path(request["revision_output_dir"]).resolve()
    add("revision_output_separate", revision_dir != root and root not in revision_dir.parents, f"root={root}; revision={revision_dir}")

    current = inventory(root) if root.is_dir() else {}
    args.inventory_path.parent.mkdir(parents=True, exist_ok=True)
    args.inventory_path.write_text(json.dumps({"root": str(root), "files": current}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for artifact in request.get("required_artifacts", []):
        pattern = artifact["glob"]
        alternatives = {pattern}
        if pattern.startswith("**/"):
            alternatives.add(pattern[3:])
        count = sum(
            1
            for relative in current
            if any(fnmatch.fnmatch(relative, candidate) or Path(relative).match(candidate) for candidate in alternatives)
        )
        minimum = int(artifact.get("minimum", 1))
        add(f"artifact.{artifact['id']}", count >= minimum, f"glob={pattern}; trovati={count}; minimo={minimum}")

    gate_results = []
    for raw_path in request.get("gate_reports", []):
        path = Path(raw_path).resolve()
        if not path.is_file():
            gate_results.append({"path": str(path), "status": "MISSING"})
            continue
        gate_results.append({"path": str(path), "status": gate_status(path), "sha256": sha256(path)})
    add("all_gates_green", bool(gate_results) and all(item["status"] == "VERDE" for item in gate_results), str(gate_results))

    compliance_summary = None
    compliance = request.get("compliance")
    if isinstance(compliance, dict):
        requirements_path = Path(compliance["requirements"]).resolve()
        assessment_path = Path(compliance["assessment"]).resolve()
        statuses_path = Path(compliance["gate_statuses"]).resolve()
        compliance_json = Path(compliance["report_json"]).resolve()
        compliance_markdown = Path(compliance["report_markdown"]).resolve()
        command = [
            sys.executable,
            str(Path(__file__).resolve().parent / "score_publication_compliance.py"),
            "--requirements", str(requirements_path),
            "--assessment", str(assessment_path),
            "--gates", str(statuses_path),
            "--report", str(compliance_markdown),
            "--json", str(compliance_json),
        ]
        subprocess.run(command, check=False, capture_output=True, text=True)
        if compliance_json.is_file():
            scored = load_json(compliance_json)
            compliance_summary = {
                "path": str(compliance_json),
                "sha256": sha256(compliance_json),
                "level": scored.get("level"),
                "band": scored.get("band"),
                "hard_gate_cap": scored.get("hard_gate_cap"),
                "minimum_hard_requirement_score": scored.get("minimum_hard_requirement_score"),
                "overall": scored.get("overall"),
                "requirements": len(scored.get("requirements", [])),
                "revision_items": len(scored.get("revision_plan", [])),
            }
            minimum_level = float(compliance.get("minimum_level", 9))
            target_reached = scored.get("overall") == "VERDE" and float(scored.get("level", 0)) >= minimum_level
            add("compliance_report", True, f"livello={scored.get('level')}/10; cap={scored.get('hard_gate_cap')}; requisiti={len(scored.get('requirements', []))}")
            add("compliance_target", mode == "audit_only" or target_reached, f"target={minimum_level}; raggiunto={target_reached}")
            compare_with = compliance.get("compare_with")
            if compare_with and Path(compare_with).is_file():
                delta_json = Path(compliance.get("delta_report_json", compliance_json.with_name("COMPLIANCE_DELTA.json"))).resolve()
                delta_markdown = Path(compliance.get("delta_report_markdown", compliance_markdown.with_name("COMPLIANCE_DELTA.md"))).resolve()
                subprocess.run([
                    sys.executable,
                    str(Path(__file__).resolve().parent / "compare_compliance_reports.py"),
                    "--before", str(Path(compare_with).resolve()),
                    "--after", str(compliance_json),
                    "--report", str(delta_markdown),
                    "--json", str(delta_json),
                ], check=False, capture_output=True, text=True)
                if delta_json.is_file():
                    compliance_summary["delta"] = load_json(delta_json).get("level_delta")
        else:
            add("compliance_report", False, "Report conformità non generato; verificare assessment e percorsi")

    design_summary = None
    if isinstance(compliance, dict):
        design_after_value = compliance.get("design_after_assessment")
        if design_after_value and Path(design_after_value).is_file():
            design_after_path = Path(design_after_value).resolve()
            design_after = load_json(design_after_path)
            dimensions = design_after.get("dimensions", [])
            ten_count = sum(float(item.get("score", 0)) == 10 for item in dimensions)
            design_summary = {"path": str(design_after_path), "sha256": sha256(design_after_path), "dimensions": len(dimensions), "at_10": ten_count, "all_at_10": bool(dimensions) and ten_count == len(dimensions)}
            add("editorial_design_assessment", True, f"dimensioni 10/10={ten_count}/{len(dimensions)}")
            add("editorial_design_target", mode == "audit_only" or design_summary["all_at_10"], f"tutte a 10/10={design_summary['all_at_10']}")
            design_before_value = compliance.get("design_before_assessment")
            if design_before_value and Path(design_before_value).is_file():
                design_delta_json = Path(compliance.get("design_delta_report_json", design_after_path.with_name("EDITORIAL_DESIGN_DELTA.json"))).resolve()
                design_delta_markdown = Path(compliance.get("design_delta_report_markdown", design_after_path.with_name("EDITORIAL_DESIGN_DELTA.md"))).resolve()
                subprocess.run([
                    sys.executable,
                    str(Path(__file__).resolve().parent / "compare_editorial_design_reports.py"),
                    "--before-assessment", str(Path(design_before_value).resolve()),
                    "--after-assessment", str(design_after_path),
                    "--report", str(design_delta_markdown),
                    "--json", str(design_delta_json),
                ], check=False, capture_output=True, text=True)
                if design_delta_json.is_file():
                    design_summary["delta_report"] = str(design_delta_json)
                    design_summary["delta_sha256"] = sha256(design_delta_json)
        elif mode != "audit_only":
            add("editorial_design_assessment", False, "Assessment design after mancante")

    issues = load_json(issues_file).get("issues", []) if issues_file.is_file() else []
    open_critical = [issue["id"] for issue in issues if issue.get("status") != "closed" and issue.get("severity") in {"critical", "high"}]
    if mode == "audit_only":
        add("critical_issues_closed", True, f"audit_only; aperti={open_critical}")
    else:
        add("critical_issues_closed", not open_critical, f"aperti={open_critical}")

    baseline_path = request.get("baseline_inventory")
    diff = {"added": [], "modified": [], "removed": []}
    if baseline_path:
        baseline = load_json(Path(baseline_path))["files"]
        diff["added"] = sorted(set(current) - set(baseline))
        diff["removed"] = sorted(set(baseline) - set(current))
        diff["modified"] = sorted(path for path in set(current) & set(baseline) if current[path]["sha256"] != baseline[path]["sha256"])

    passed = all(check["status"] == "PASS" for check in checks)
    payload = {
        "schema_version": 1,
        "mode": mode,
        "revision_id": request.get("revision_id"),
        "overall": "VERDE" if passed else "ROSSO",
        "file_count": len(current),
        "checks": checks,
        "gate_results": gate_results,
        "compliance": compliance_summary,
        "editorial_design": design_summary,
        "diff": diff,
    }
    args.json_report.parent.mkdir(parents=True, exist_ok=True)
    args.json_report.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rows = "\n".join(f"| {item['name']} | {item['status']} | {item['detail']} |" for item in checks)
    compliance_text = ""
    if compliance_summary:
        compliance_text = (
            f"\n## Conformità alla skill\n\n**Livello:** {compliance_summary['level']}/10 — {compliance_summary['band']}  \n"
            f"**Cap hard gate:** {compliance_summary['hard_gate_cap']}  \n"
            f"**Requisiti valutati:** {compliance_summary['requirements']}  \n"
            f"**Azioni di revisione:** {compliance_summary['revision_items']}\n"
        )
        if "delta" in compliance_summary:
            compliance_text += f"**Delta before/after:** {compliance_summary['delta']:+.2f}\n"
    if design_summary:
        compliance_text += (
            f"\n## Design editoriale\n\n**Dimensioni a 10/10:** {design_summary['at_10']}/{design_summary['dimensions']}  \n"
            f"**Target completo:** {design_summary['all_at_10']}\n"
        )
    args.report.write_text(
        f"# Revisione pubblicazione esistente\n\n**Esito: {payload['overall']}**  \n**Modalità:** `{mode}`  \n**Revision ID:** `{payload['revision_id']}`\n\n"
        f"| Controllo | Esito | Evidenza |\n|---|---:|---|\n{rows}\n\n"
        f"## Diff inventario\n\n- Aggiunti: {diff['added']}\n- Modificati: {diff['modified']}\n- Rimossi: {diff['removed']}\n{compliance_text}",
        encoding="utf-8",
    )
    print(f"{payload['overall']} — report: {args.report}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
