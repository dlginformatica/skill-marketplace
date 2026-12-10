#!/usr/bin/env python3
import argparse, base64, hashlib, json, shutil
from pathlib import Path


PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl2nZQAAAAASUVORK5CYII=")


parser = argparse.ArgumentParser(description="Genera fixture del gate design editoriale")
parser.add_argument("--templates", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--score", type=int, choices=[9,10], required=True)
args = parser.parse_args(); args.output.mkdir(parents=True,exist_ok=True)
contract_path = args.output / "contract.json"; config_path = args.output / "config.json"
shutil.copy2(args.templates / "editorial_design_contract.example.json", contract_path)
shutil.copy2(args.templates / "editorial_design_gate_config.example.json", config_path)
config = json.loads(config_path.read_text(encoding="utf-8")); samples=[]
for index, role in enumerate(config["required_sample_roles"],1):
    path = args.output / "samples" / f"{index:02d}-{role}.png"; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(PNG)
    samples.append({"id":f"sample-{role}","role":role,"path":str(path.relative_to(args.output)),"page":index,"reviewed":True,"findings":[]})
for report_id in ("pdf-gate","photo-gate","content-gate","running-matter-gate"):
    (args.output / f"{report_id}.json").write_text(json.dumps({"overall":"VERDE","test_fixture":True})+"\n",encoding="utf-8")
dimensions=[]
for index, dimension_id in enumerate(config["required_dimensions"]):
    score = 9 if args.score == 9 and index == 0 else 10
    dimensions.append({"id":dimension_id,"score":score,"evidence_ids":[samples[index % len(samples)]["id"],samples[(index+1) % len(samples)]["id"]],"rationale":"Fixture: contratto rispettato e campioni verificati." if score == 10 else "Fixture: gerarchia tipografica ancora da correggere.","findings":[] if score == 10 else ["Contrasto gerarchico insufficiente"],"correction":None if score == 10 else "Aumentare distinzione fra titolo e sottotitolo"})
assessment={"schema_version":1,"test_fixture":True,"publication_id":"fixture-design","revision_id":"R10" if args.score == 10 else "R09","reviewed_at":"2026-08-26T12:00:00Z","reviewer":"fixture-independent-reviewer","visual_review_completed":True,"contract_sha256":hashlib.sha256(contract_path.read_bytes()).hexdigest(),"samples":samples,"external_reports":[{"id":item,"path":f"{item}.json"} for item in ("pdf-gate","photo-gate","content-gate","running-matter-gate")],"deterministic_metrics":{"embedded_fonts":True,"minimum_image_dpi":300,"minimum_contrast_ratio":7.1,"palette_colors":["#F3EFE3","#141414","#E43D30"],"cover_present":True,"running_matter_verified":True},"dimensions":dimensions}
(args.output / "assessment.json").write_text(json.dumps(assessment,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"DESIGN_FIXTURE — {len(dimensions)} dimensioni — score {args.score}")
