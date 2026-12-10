#!/usr/bin/env python3
import argparse, hashlib, json, re
from pathlib import Path


SHA = re.compile(r"^[a-f0-9]{64}$")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def green(payload: dict) -> bool:
    return payload.get("passed") is True or str(payload.get("overall", payload.get("status", ""))).upper() in {"VERDE", "PASS", "PASSED"}


parser = argparse.ArgumentParser(description="Gate design editoriale: ogni dimensione deve essere 10/10")
parser.add_argument("--config", type=Path, required=True)
parser.add_argument("--contract", type=Path, required=True)
parser.add_argument("--assessment", type=Path, required=True)
parser.add_argument("--base-dir", type=Path, required=True)
parser.add_argument("--report", type=Path, required=True)
parser.add_argument("--json", dest="json_report", type=Path, required=True)
args = parser.parse_args()
config, contract, assessment = load(args.config), load(args.contract), load(args.assessment)
base = args.base_dir.resolve(); errors: list[str] = []
required_dimensions = set(config.get("required_dimensions", [])); dimensions = {item.get("id"):item for item in assessment.get("dimensions", [])}
samples = {item.get("id"):item for item in assessment.get("samples", [])}; roles = {item.get("role") for item in samples.values() if item.get("reviewed") is True}
if assessment.get("visual_review_completed") is not True: errors.append("Revisione visiva non completata")
if not assessment.get("reviewer"): errors.append("Revisore mancante")
contract_hash = hashlib.sha256(args.contract.read_bytes()).hexdigest()
if assessment.get("contract_sha256") != contract_hash: errors.append("Checksum contratto design non coerente")
missing_roles = set(config.get("required_sample_roles", [])) - roles
if missing_roles: errors.append(f"Ruoli campione mancanti: {sorted(missing_roles)}")
for sample in samples.values():
    path = (base / str(sample.get("path", ""))).resolve()
    if not path.is_file(): errors.append(f"Campione mancante: {sample.get('id')}")
    if sample.get("reviewed") is not True: errors.append(f"Campione non revisionato: {sample.get('id')}")
    if sample.get("findings"): errors.append(f"Campione con rilievi aperti: {sample.get('id')}")
missing_dimensions = required_dimensions - set(dimensions)
if missing_dimensions: errors.append(f"Dimensioni mancanti: {sorted(missing_dimensions)}")
minimum_evidence = int(config.get("minimum_evidence_per_dimension", 2)); required_score = float(config.get("required_score_each", 10))
for dimension_id in sorted(required_dimensions):
    item = dimensions.get(dimension_id, {})
    if float(item.get("score", 0)) != required_score: errors.append(f"{dimension_id}: punteggio {item.get('score')} invece di {required_score:g}")
    evidence_ids = item.get("evidence_ids", [])
    if len(set(evidence_ids)) < minimum_evidence: errors.append(f"{dimension_id}: prove insufficienti")
    unknown = set(evidence_ids) - set(samples)
    if unknown: errors.append(f"{dimension_id}: prove sconosciute {sorted(unknown)}")
    if not item.get("rationale"): errors.append(f"{dimension_id}: motivazione assente")
    if item.get("findings"): errors.append(f"{dimension_id}: rilievi aperti")
    if item.get("correction") not in {None, ""}: errors.append(f"{dimension_id}: correzione ancora richiesta")
metrics = assessment.get("deterministic_metrics", {})
if config.get("require_embedded_fonts") and metrics.get("embedded_fonts") is not True: errors.append("Font non verificati come embedded")
if float(metrics.get("minimum_image_dpi", 0)) < float(config.get("minimum_image_dpi", 150)): errors.append("DPI immagini sotto soglia")
if float(metrics.get("minimum_contrast_ratio", 0)) < float(config.get("minimum_contrast_ratio", 4.5)): errors.append("Contrasto sotto soglia")
if config.get("require_palette_definition") and len(metrics.get("palette_colors", [])) < 3: errors.append("Palette non definita")
if metrics.get("cover_present") is not True: errors.append("Copertina non verificata")
external = []
external_ids = {item.get("id") for item in assessment.get("external_reports", [])}
missing_external = set(config.get("required_external_report_ids", [])) - external_ids
if missing_external: errors.append(f"Report esterni obbligatori mancanti: {sorted(missing_external)}")
for item in assessment.get("external_reports", []):
    path = (base / str(item.get("path", ""))).resolve()
    if not path.is_file(): errors.append(f"Report esterno mancante: {item.get('id')}"); continue
    payload = load(path); ok = green(payload); external.append({"id":item.get("id"),"path":str(path),"green":ok,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    if config.get("require_all_external_reports_green") and not ok: errors.append(f"Report esterno rosso: {item.get('id')}")
status = "VERDE" if not errors else "ROSSO"
payload = {"overall":status,"publication_id":assessment.get("publication_id"),"revision_id":assessment.get("revision_id"),"dimensions":len(required_dimensions),"dimensions_at_10":sum(1 for key in required_dimensions if float(dimensions.get(key,{}).get("score",0)) == 10),"samples":len(samples),"external_reports":external,"errors":errors}
args.json_report.parent.mkdir(parents=True,exist_ok=True); args.json_report.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
args.report.parent.mkdir(parents=True,exist_ok=True); args.report.write_text(f"# Gate design editoriale\n\n**Esito: {status}**\n\n| Metrica | Valore |\n|---|---:|\n| Dimensioni a 10/10 | {payload['dimensions_at_10']}/{payload['dimensions']} |\n| Campioni revisionati | {len(samples)} |\n| Report esterni | {len(external)} |\n\n## Rilievi\n\n" + ("Nessuno." if not errors else "\n".join(f"- {item}" for item in errors)) + "\n",encoding="utf-8")
print(f"{status} — {payload['dimensions_at_10']}/{payload['dimensions']} dimensioni a 10/10")
raise SystemExit(0 if not errors else 1)
