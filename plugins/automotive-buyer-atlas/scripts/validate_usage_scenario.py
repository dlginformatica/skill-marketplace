#!/usr/bin/env python3
"""Verifica bilancio chilometrico e parametri minimi dello Scenario standard."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida Scenario di impiego standard.")
    parser.add_argument("scenario", type=Path)
    args = parser.parse_args()

    errors: list[str] = []
    try:
        data = json.loads(args.scenario.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1

    home = data.get("home", {})
    if home.get("pv_kwp") != 7.8:
        fail("home.pv_kwp deve essere 7,8 nella baseline standard.", errors)
    if home.get("storage_nominal_kwh") != 20:
        fail("home.storage_nominal_kwh deve essere 20 nella baseline standard.", errors)

    routes = {route.get("id"): route for route in data.get("routes", []) if isinstance(route, dict)}
    for required in ("rocca-priora-roma", "rocca-priora-basciano", "leisure"):
        if required not in routes:
            fail(f"Manca la rotta {required}.", errors)

    monthly = 0.0
    if "rocca-priora-roma" in routes:
        route = routes["rocca-priora-roma"]
        monthly += float(route.get("round_trip_km", 0)) * (
            float(route.get("routine_round_trips_monthly", 0))
            + float(route.get("extra_round_trips_monthly", 0))
        )
    if "rocca-priora-basciano" in routes:
        route = routes["rocca-priora-basciano"]
        monthly += float(route.get("round_trip_km", 0)) * float(route.get("round_trips_monthly", 0))
    if "leisure" in routes:
        monthly += float(routes["leisure"].get("kilometres_monthly", 0))

    expected = data.get("expected_distance", {})
    expected_monthly = float(expected.get("monthly_km", 0))
    expected_annual = float(expected.get("annual_km", 0))
    if not math.isclose(monthly, expected_monthly, abs_tol=0.05):
        fail(f"Distanza mensile calcolata {monthly:.1f} km, attesa {expected_monthly:.1f} km.", errors)
    if not math.isclose(monthly * 12, expected_annual, abs_tol=0.6):
        fail(f"Distanza annuale calcolata {monthly * 12:.1f} km, attesa {expected_annual:.1f} km.", errors)

    for route_id, route in routes.items():
        shares = route.get("road_shares", {})
        total = sum(float(shares.get(key, 0)) for key in ("urban", "extra_urban", "motorway"))
        if not math.isclose(total, 1.0, abs_tol=1e-6):
            fail(f"Le quote strada di {route_id} sommano a {total:.6f}, non 1.", errors)

    feed = data.get("price_feed", {})
    for key in ("refresh_on_every_mount", "preserve_manual_overrides"):
        if feed.get(key) is not True:
            fail(f"price_feed.{key} deve essere true.", errors)
    if "visible_warning" not in str(feed.get("fallback_policy", "")):
        fail("price_feed.fallback_policy deve imporre un warning visibile.", errors)

    result = {
        "valid": not errors,
        "errors": errors,
        "computed_monthly_km": round(monthly, 1),
        "computed_annual_km": round(monthly * 12, 1),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
