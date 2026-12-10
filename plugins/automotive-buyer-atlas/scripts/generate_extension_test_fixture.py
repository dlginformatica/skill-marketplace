#!/usr/bin/env python3
"""Genera fixture NON EDITORIALI per i test dei moduli estesi."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


PLANES = [
    "product", "usage", "economics_tco", "risk_reliability", "service_network",
    "practicality", "technology_software", "residual_value", "subjective_fit",
]


def write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera fixture di test moduli estesi")
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--pros-cons", type=Path, required=True)
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--photos", type=Path, required=True)
    parser.add_argument("--slides", type=Path, required=True)
    args = parser.parse_args()
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    vehicles = [item for item in catalog.get("vehicles", []) if item.get("publication_status") == "published" and item.get("lifecycle_status", "active") == "active"]
    ids = [item["id"] for item in vehicles]

    pros_vehicles = []
    for vehicle_id in ids:
        pros = [{"id":f"{vehicle_id}-pro-{index:02d}","claim":f"Vantaggio fixture {index}","plane":PLANES[(index-1)%len(PLANES)],"buyer_segments":["test"],"importance":50,"evidence_ids":[f"evidence-pro-{index}"],"source_urls":["https://example.com/test-evidence"],"as_of":"2026-08-26","confidence":1,"countercondition":"Fixture: non usare in pubblicazione"} for index in range(1, 11)]
        cons = [{"id":f"{vehicle_id}-con-{index:02d}","claim":f"Svantaggio fixture {index}","plane":PLANES[(index-1)%len(PLANES)],"buyer_segments":["test"],"importance":50,"evidence_ids":[f"evidence-con-{index}"],"source_urls":["https://example.com/test-evidence"],"as_of":"2026-08-26","confidence":1,"countercondition":"Fixture: non usare in pubblicazione"} for index in range(1, 11)]
        pros_vehicles.append({"vehicle_id":vehicle_id,"template_only":True,"pros":pros,"cons":cons})
    write(args.pros_cons, {"schema_version":1,"test_fixture":True,"vehicle_index":ids,"vehicles":pros_vehicles})

    screening = [{"vehicle_id":vehicle_id,"passed":True,"reason":"Fixture senza vincoli hard","evidence_ids":["test"]} for vehicle_id in ids]
    metrics = []
    scenarios = []
    for vehicle_index, vehicle_id in enumerate(ids):
        for plane_index, plane in enumerate(PLANES):
            metrics.append({"vehicle_id":vehicle_id,"plane":plane,"metric":"fixture","value":70+vehicle_index,"unit":"score","direction":"higher_better","score":70+vehicle_index+plane_index/10,"confidence":1,"source_url":"https://example.com/test-evidence","as_of":"2026-08-26"})
        for scenario in ("standard", "buyer", "stress"):
            scenarios.append({"vehicle_id":vehicle_id,"scenario_type":scenario,"result":"fixture","source_ids":["test"]})
    write(args.matrix, {"schema_version":1,"test_fixture":True,"profile_id":"buyer-validation","minimum_weight_coverage":0.8,"vehicle_ids":ids,"screening":screening,"metrics":metrics,"scenarios":scenarios,"decision":{"ranking":[],"trade_offs":["Fixture: confronto trade-off"],"missing_data":[],"reversal_conditions":["Fixture: condizione di ribaltamento"]}})

    photo_vehicles = []
    slide_vehicles = []
    for vehicle in vehicles:
        vehicle_id = vehicle["id"]
        photo_ids = [f"{vehicle_id}-photo-test-{index:02d}" for index in range(1, 6)]
        images = [{"id":photo_id,"visual_review":{"status":"pass","reviewer":"fixture","notes":"Solo test; non usare in pubblicazione"}} for photo_id in photo_ids]
        photo_vehicles.append({"key":vehicle_id,"brand":vehicle.get("brand"),"model":vehicle.get("model"),"model_year":vehicle.get("model_year"),"market":vehicle.get("market"),"has_third_row":False,"images":images})
        slide_vehicles.append({"vehicle_id":vehicle_id,"title":f"{vehicle.get('brand')} {vehicle.get('model')}","description":"Descrizione fixture utilizzata soltanto per validare lunghezza, collegamenti e hard gate della skill.","average_price":{"value":40000,"currency":"EUR","territory":"IT","as_of":"2026-08-26","sample_size":3,"minimum":39000,"maximum":41000,"median":40000,"source_ids":["test"]},"photo_ids":photo_ids,"pros_cons_ref":vehicle_id,"buyer_summary":"Fixture di test","ready":True})
    write(args.photos, {"schema_version":1,"test_fixture":True,"vehicles":photo_vehicles})
    write(args.slides, {"schema_version":1,"test_fixture":True,"vehicle_index":ids,"vehicles":slide_vehicles})
    print(f"FIXTURE_CREATE — {len(ids)} veicoli")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
