#!/usr/bin/env python3
import argparse, json
from pathlib import Path
from editorial_database import audit

parser = argparse.ArgumentParser(description="Hard gate del database editoriale e dei riferimenti dinamici")
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--source", type=Path, action="append", required=True)
parser.add_argument("--general-index", type=Path, required=True)
parser.add_argument("--analytical-index", type=Path, required=True)
parser.add_argument("--report", type=Path, required=True)
parser.add_argument("--json", type=Path, required=True)
args = parser.parse_args()
result = audit(args.db, args.publication_id, args.source)
for label, path, heading in (("general_index", args.general_index, "# Indice generale"), ("analytical_index", args.analytical_index, "# Indice analitico")):
    if not path.is_file() or heading not in path.read_text(encoding="utf-8"):
        result.setdefault("issues", []).append({"code": f"missing_or_invalid_{label}", "severity": "critical", "path": str(path)})
result["passed"] = not any(item.get("severity") in {"critical", "high"} for item in result.get("issues", []))
rows = ["# Gate database editoriale", "", f"**Esito:** {'VERDE' if result['passed'] else 'ROSSO'}", "", f"Nodi attivi: **{result.get('active_nodes', 0)}** · Page-map: **{result.get('page_map_entries', 0)}**", "", "| Severità | Codice | Dettaglio |", "|---|---|---|"]
for issue in result.get("issues", []):
    detail = "; ".join(f"{key}={value}" for key, value in issue.items() if key not in {"severity", "code"})
    rows.append(f"| {issue['severity']} | `{issue['code']}` | {detail} |")
if not result.get("issues"):
    rows.append("| — | — | Nessun rilievo |")
args.report.parent.mkdir(parents=True, exist_ok=True)
args.report.write_text("\n".join(rows) + "\n", encoding="utf-8")
args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print("VERDE" if result["passed"] else "ROSSO")
raise SystemExit(0 if result["passed"] else 1)
