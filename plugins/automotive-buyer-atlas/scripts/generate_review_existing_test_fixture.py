#!/usr/bin/env python3
import argparse, json, shutil, subprocess, sys
from pathlib import Path


parser = argparse.ArgumentParser(description="Genera fixture completa review-existing")
parser.add_argument("--requirements", type=Path, required=True)
parser.add_argument("--gate-statuses", type=Path, required=True)
parser.add_argument("--design-before", type=Path, required=True)
parser.add_argument("--design-after", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
root = args.output.resolve(); publication = root / "publication"; revision = root / "revision"
publication.mkdir(parents=True, exist_ok=True); revision.mkdir(parents=True, exist_ok=True)
(publication / "MONOGRAFIA_FIXTURE.md").write_text("# Pubblicazione fixture\n\nContenuto verificato.\n", encoding="utf-8")
(root / "issues.json").write_text(json.dumps({"issues": []}, indent=2) + "\n", encoding="utf-8")
requirements = root / "requirements.json"; statuses = root / "gate-statuses.json"
shutil.copy2(args.requirements, requirements); shutil.copy2(args.gate_statuses, statuses)
before_assessment, before_gates = root / "before-assessment.json", root / "before-gates.json"
after_assessment, after_gates = root / "after-assessment.json", root / "after-gates.json"
subprocess.run([sys.executable, str(Path(__file__).with_name("generate_compliance_test_fixture.py")), "--requirements", str(requirements), "--before-assessment", str(before_assessment), "--before-gates", str(before_gates), "--after-assessment", str(after_assessment), "--after-gates", str(after_gates)], check=True)
before_report = root / "COMPLIANCE_BEFORE.json"
subprocess.run([sys.executable, str(Path(__file__).with_name("score_publication_compliance.py")), "--requirements", str(requirements), "--assessment", str(before_assessment), "--gates", str(before_gates), "--report", str(root / "COMPLIANCE_BEFORE.md"), "--json", str(before_report)], check=False)
design_before, design_after = root / "design-before.json", root / "design-after.json"
shutil.copy2(args.design_before, design_before); shutil.copy2(args.design_after, design_after)
gate_paths = []
for name in ("CONTENT","PHOTO","SIMULATOR","CATALOG","EXTENSION","PDF","DEPTH","RESEARCH","EDITORIAL_DATABASE","EDITORIAL_DESIGN","RUNNING_MATTER"):
    path = root / f"{name}_GATE_REPORT.json"; path.write_text(json.dumps({"overall":"VERDE","test_fixture":True}, indent=2) + "\n", encoding="utf-8"); gate_paths.append(str(path))
request = {
    "schema_version": 1, "mode": "revise", "publication_root": str(publication), "revision_id": "R02", "revision_output_dir": str(revision), "preserve_originals": True, "baseline_inventory": None,
    "required_artifacts": [{"id":"monograph","glob":"**/*MONOGRAFIA*.md","minimum":1}], "gate_reports": gate_paths,
    "compliance": {"requirements":str(requirements),"assessment":str(after_assessment),"gate_statuses":str(after_gates),"report_json":str(root / "COMPLIANCE_AFTER.json"),"report_markdown":str(root / "COMPLIANCE_AFTER.md"),"compare_with":str(before_report),"delta_report_json":str(root / "COMPLIANCE_DELTA.json"),"delta_report_markdown":str(root / "COMPLIANCE_DELTA.md"),"design_before_assessment":str(design_before),"design_after_assessment":str(design_after),"design_delta_report_json":str(root / "EDITORIAL_DESIGN_DELTA.json"),"design_delta_report_markdown":str(root / "EDITORIAL_DESIGN_DELTA.md"),"minimum_level":10.0},
    "issues_file": str(root / "issues.json")
}
(root / "request.json").write_text(json.dumps(request, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"REVIEW_EXISTING_FIXTURE — {root}")
