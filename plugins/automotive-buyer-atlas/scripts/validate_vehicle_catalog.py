#!/usr/bin/env python3
"""Valida il catalogo canonico condiviso dai simulatori Automotive Buyer Atlas."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


POWERTRAINS = {"bev", "full_hybrid", "phev", "diesel", "petrol", "mhev", "lpg", "cng"}
SEGMENTS = {"urban", "extra_urban", "motorway"}


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def is_http(value: Any) -> bool:
    return isinstance(value, str) and value.startswith(("https://", "http://"))


def load(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Catalogo non leggibile: {exc}") from exc


def validate(payload: dict[str, Any]) -> tuple[list[str], list[str], dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []
    vehicles = payload.get("vehicles")
    require(payload.get("version") == 1, "version deve essere 1.", errors)
    require(isinstance(vehicles, list) and bool(vehicles), "vehicles deve essere una lista non vuota.", errors)
    if not isinstance(vehicles, list):
        return errors, warnings, {"vehicles": 0, "finance_presets": 0, "usage_profiles": 0}

    vehicle_ids: list[str] = []
    preset_ids: list[str] = []
    usage_ids: list[str] = []
    for index, vehicle in enumerate(vehicles):
        prefix = f"vehicles[{index}]"
        if not isinstance(vehicle, dict):
            errors.append(f"{prefix} deve essere un oggetto.")
            continue
        vehicle_id = vehicle.get("id")
        require(isinstance(vehicle_id, str) and bool(vehicle_id), f"{prefix}.id obbligatorio.", errors)
        if isinstance(vehicle_id, str):
            vehicle_ids.append(vehicle_id)
        for key in ("brand", "model", "variant", "model_year", "market"):
            require(bool(vehicle.get(key)), f"{prefix}.{key} obbligatorio.", errors)
        require(vehicle.get("publication_status") in {"published", "comparison_only", "blocked"}, f"{prefix}.publication_status non valido.", errors)
        source = vehicle.get("source")
        require(isinstance(source, dict), f"{prefix}.source obbligatorio.", errors)
        if isinstance(source, dict):
            require(is_http(source.get("url")), f"{prefix}.source.url deve essere HTTP(S).", errors)
            require(bool(source.get("as_of")), f"{prefix}.source.as_of obbligatorio.", errors)

        finance = vehicle.get("finance")
        require(isinstance(finance, dict), f"{prefix}.finance obbligatorio.", errors)
        if isinstance(finance, dict):
            if finance.get("available") is True:
                presets = finance.get("presets")
                require(isinstance(presets, list) and bool(presets), f"{prefix}.finance.presets deve essere non vuoto.", errors)
                if isinstance(presets, list):
                    for p_index, preset in enumerate(presets):
                        pfx = f"{prefix}.finance.presets[{p_index}]"
                        if not isinstance(preset, dict):
                            errors.append(f"{pfx} deve essere un oggetto.")
                            continue
                        preset_id = preset.get("id")
                        require(isinstance(preset_id, str) and bool(preset_id), f"{pfx}.id obbligatorio.", errors)
                        if isinstance(preset_id, str):
                            preset_ids.append(preset_id)
                        require(is_http(preset.get("source_url")), f"{pfx}.source_url deve essere HTTP(S).", errors)
                        require(bool(preset.get("as_of")), f"{pfx}.as_of obbligatorio.", errors)
                        for money_key in ("list_price_eur", "offer_price_eur", "down_payment_eur", "balloon_eur"):
                            value = preset.get(money_key)
                            require(value is None or (isinstance(value, (int, float)) and value >= 0), f"{pfx}.{money_key} deve essere null o ≥ 0.", errors)
            else:
                require(bool(finance.get("blocked_reason")), f"{prefix}.finance indisponibile senza blocked_reason.", errors)
                require(bool(finance.get("sources_consulted")), f"{prefix}.finance indisponibile senza sources_consulted.", errors)

        usage = vehicle.get("usage")
        require(isinstance(usage, dict), f"{prefix}.usage obbligatorio.", errors)
        if isinstance(usage, dict):
            if usage.get("available") is True:
                profile = usage.get("profile")
                require(isinstance(profile, dict), f"{prefix}.usage.profile obbligatorio.", errors)
                if isinstance(profile, dict):
                    profile_id = profile.get("id")
                    require(profile_id == vehicle_id, f"{prefix}.usage.profile.id deve coincidere con vehicle.id.", errors)
                    if isinstance(profile_id, str):
                        usage_ids.append(profile_id)
                    powertrain = profile.get("powertrain")
                    require(powertrain in POWERTRAINS, f"{prefix}.usage.profile.powertrain non valido.", errors)
                    if powertrain in {"bev", "phev"}:
                        consumption = profile.get("electric_kwh_per_100km")
                        require(isinstance(consumption, dict) and SEGMENTS.issubset(consumption), f"{prefix}: consumi elettrici per tre segmenti obbligatori.", errors)
                    if powertrain in {"full_hybrid", "phev", "diesel", "petrol", "mhev", "lpg", "cng"}:
                        consumption = profile.get("fuel_l_per_100km")
                        require(isinstance(consumption, dict) and SEGMENTS.issubset(consumption), f"{prefix}: consumi carburante per tre segmenti obbligatori.", errors)
                    require(bool(profile.get("method")), f"{prefix}.usage.profile.method obbligatorio.", errors)
                    require(is_http(profile.get("source_url")), f"{prefix}.usage.profile.source_url deve essere HTTP(S).", errors)
                    require(bool(profile.get("as_of")), f"{prefix}.usage.profile.as_of obbligatorio.", errors)
            else:
                require(bool(usage.get("blocked_reason")), f"{prefix}.usage indisponibile senza blocked_reason.", errors)
                require(bool(usage.get("sources_consulted")), f"{prefix}.usage indisponibile senza sources_consulted.", errors)

    duplicate_vehicles = sorted({item for item in vehicle_ids if vehicle_ids.count(item) > 1})
    duplicate_presets = sorted({item for item in preset_ids if preset_ids.count(item) > 1})
    require(not duplicate_vehicles, f"ID veicolo duplicati: {', '.join(duplicate_vehicles)}.", errors)
    require(not duplicate_presets, f"ID preset duplicati: {', '.join(duplicate_presets)}.", errors)
    published = [item.get("id") for item in vehicles if isinstance(item, dict) and item.get("publication_status") == "published"]
    missing_usage = sorted(set(published) - set(usage_ids))
    if missing_usage:
        warnings.append(f"Profili d'impiego bloccati o mancanti per: {', '.join(missing_usage)}.")
    return errors, warnings, {
        "vehicles": len(vehicle_ids),
        "published": len(published),
        "finance_presets": len(preset_ids),
        "usage_profiles": len(usage_ids),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida vehicle_catalog.json.")
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        errors, warnings, summary = validate(load(args.catalog))
    except ValueError as exc:
        errors, warnings, summary = [str(exc)], [], {}
    result = {"valid": not errors, "errors": errors, "warnings": warnings, "summary": summary}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("VALIDO" if not errors else "NON VALIDO")
        for warning in warnings:
            print(f"WARNING: {warning}")
        for error in errors:
            print(f"ERRORE: {error}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
