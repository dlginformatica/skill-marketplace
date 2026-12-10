#!/usr/bin/env python3
"""Valida la configurazione Automotive Buyer Atlas senza dipendenze esterne."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REQUIRED_DELIVERABLES = {
    "monograph_markdown",
    "editorial_pdf",
    "datasets",
    "vehicle_catalog",
    "image_gallery",
    "photo_manifest",
    "publication_review_report",
    "video_manual_catalog",
    "authorized_media_archive",
    "aftermarket_appendix",
    "ten_pros_ten_cons",
    "buyer_profile_comparison",
    "vehicle_slide_deck",
    "publication_compliance_score",
    "single_volume",
    "financial_simulator_print_pdf",
    "usage_simulator_print_pdf",
    "anti_thin_content_report",
    "targeted_research_gap_registry",
    "editorial_design_report",
    "editorial_database",
    "dynamic_general_index",
    "dynamic_analytical_index",
    "model_year_matrix",
    "defect_software_recall_matrix",
    "real_world_consumption_charging",
    "offers_and_incentives",
    "commercial_data_feed",
    "dealer_appendix",
    "workshop_appendix",
    "web_app",
    "financial_simulator",
    "ownership_tco_comparison",
    "saved_scenarios",
    "quote_comparison",
    "local_pdf_ocr",
    "usage_cost_simulator",
    "handoffs",
    "drive_archive",
}

VALID_POWERTRAINS = {"bev", "full_hybrid", "phev", "diesel", "petrol", "mhev", "lpg", "cng"}
VALID_MODES = {"create", "review-existing"}


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"File non trovato: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON non valido a riga {exc.lineno}, colonna {exc.colno}: {exc.msg}") from exc


def validate(config: dict) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    project = config.get("project")
    require(isinstance(project, dict), "Manca l'oggetto project.", errors)
    if isinstance(project, dict):
        for key in ("mode", "slug", "title", "language", "as_of", "markets"):
            require(bool(project.get(key)), f"project.{key} è obbligatorio.", errors)
        require(project.get("mode") in VALID_MODES, "project.mode deve essere create o review-existing.", errors)
        require(isinstance(project.get("markets"), list) and bool(project.get("markets")), "project.markets deve essere una lista non vuota.", errors)

    vehicles = config.get("vehicles")
    require(isinstance(vehicles, list) and bool(vehicles), "vehicles deve contenere almeno una vettura.", errors)
    if isinstance(vehicles, list):
        for index, vehicle in enumerate(vehicles):
            prefix = f"vehicles[{index}]"
            require(isinstance(vehicle, dict), f"{prefix} deve essere un oggetto.", errors)
            if not isinstance(vehicle, dict):
                continue
            require(bool(vehicle.get("brand")), f"{prefix}.brand è obbligatorio.", errors)
            require(bool(vehicle.get("model")), f"{prefix}.model è obbligatorio.", errors)
            powertrains = vehicle.get("powertrains")
            require(isinstance(powertrains, list) and bool(powertrains), f"{prefix}.powertrains deve essere una lista non vuota.", errors)
            if isinstance(powertrains, list):
                unknown = sorted(set(powertrains) - VALID_POWERTRAINS)
                require(not unknown, f"{prefix}.powertrains contiene valori sconosciuti: {', '.join(unknown)}.", errors)

    depth = config.get("depth")
    require(isinstance(depth, dict), "Manca l'oggetto depth.", errors)
    level = pages = words_per_page = minimum_words = None
    if isinstance(depth, dict):
        level = depth.get("level")
        pages = depth.get("target_content_pages")
        words_per_page = depth.get("minimum_words_per_content_page")
        minimum_words = depth.get("minimum_total_words")
        require(isinstance(level, int) and 1 <= level <= 10, "depth.level deve essere un intero tra 1 e 10.", errors)
        require(isinstance(pages, int) and pages >= 10, "depth.target_content_pages deve essere un intero ≥ 10.", errors)
        require(isinstance(words_per_page, int) and 300 <= words_per_page <= 800, "depth.minimum_words_per_content_page deve essere tra 300 e 800.", errors)
        require(isinstance(minimum_words, int) and minimum_words > 0, "depth.minimum_total_words deve essere positivo.", errors)
        if all(isinstance(value, int) for value in (pages, words_per_page, minimum_words)):
            required_by_density = pages * words_per_page
            require(minimum_words >= required_by_density, f"depth.minimum_total_words ({minimum_words}) è inferiore a pagine × densità ({required_by_density}).", errors)
            if level == 5 and minimum_words < 108_000:
                warnings.append("Il livello 5 dovrebbe avere almeno 108.000 parole secondo la baseline.")

    publication = config.get("publication")
    require(isinstance(publication, dict), "Manca l'oggetto publication.", errors)
    if isinstance(publication, dict):
        require(publication.get("output_mode") in {"single-volume", "separate-volumes"}, "publication.output_mode deve essere single-volume o separate-volumes.", errors)
        require(isinstance(publication.get("also_emit_separate_volumes"), bool), "publication.also_emit_separate_volumes deve essere booleano.", errors)
        if publication.get("output_mode") == "single-volume":
            require(bool(publication.get("single_volume_config")), "publication.single_volume_config è obbligatorio.", errors)

    deliverables = config.get("deliverables")
    require(isinstance(deliverables, dict), "Manca l'oggetto deliverables.", errors)
    if isinstance(deliverables, dict):
        missing = sorted(REQUIRED_DELIVERABLES - set(deliverables))
        require(not missing, f"Deliverable obbligatori non configurati: {', '.join(missing)}.", errors)
        disabled = sorted(key for key in REQUIRED_DELIVERABLES if deliverables.get(key) is not True)
        require(not disabled, f"La replica completa richiede deliverable attivi: {', '.join(disabled)}.", errors)

    usage = config.get("usage_scenario")
    require(isinstance(usage, dict), "Manca l'oggetto usage_scenario.", errors)
    if isinstance(usage, dict):
        for key in ("price_refresh_on_mount", "price_cache_fallback", "show_price_source_and_freshness", "preserve_manual_overrides", "all_publication_vehicles_required"):
            require(usage.get(key) is True, f"usage_scenario.{key} deve essere true.", errors)
        enabled = set(usage.get("enabled_powertrains", []))
        require({"bev", "full_hybrid", "phev", "diesel"}.issubset(enabled), "usage_scenario.enabled_powertrains deve includere BEV, full_hybrid, PHEV e diesel.", errors)

    commercial = config.get("commercial_data")
    require(isinstance(commercial, dict), "Manca l'oggetto commercial_data.", errors)
    if isinstance(commercial, dict):
        for key in ("vehicle_catalog", "feed_config", "coverage_report"):
            require(bool(commercial.get(key)), f"commercial_data.{key} è obbligatorio.", errors)
        for key in ("refresh_button_required", "show_source_date_and_freshness", "cache_fallback_explicit", "preserve_manual_overrides", "all_publication_vehicles_required", "null_when_unavailable"):
            require(commercial.get(key) is True, f"commercial_data.{key} deve essere true.", errors)

    ownership = config.get("ownership_comparison")
    require(isinstance(ownership, dict), "Manca l'oggetto ownership_comparison.", errors)
    if isinstance(ownership, dict):
        for key in ("annual_km_required", "ownership_years_required", "total_km_calculated", "compare_full_hybrid_phev_diesel", "show_absolute_monthly_per_km_delta", "separate_tco_and_cash_requirement", "avoid_principal_depreciation_double_count", "save_load_duplicate_delete_export", "local_privacy_first_storage"):
            require(ownership.get(key) is True, f"ownership_comparison.{key} deve essere true.", errors)
        minimum_saved = ownership.get("minimum_saved_scenarios")
        require(isinstance(minimum_saved, int) and minimum_saved >= 6, "ownership_comparison.minimum_saved_scenarios deve essere ≥ 6.", errors)

    photography = config.get("photography")
    require(isinstance(photography, dict), "Manca l'oggetto photography.", errors)
    if isinstance(photography, dict):
        for key in ("require_front_sides_rear_interior_trunk_underhood_details", "require_visual_review", "require_provenance_and_usage_basis", "require_duplicate_detection"):
            require(photography.get(key) is True, f"photography.{key} deve essere true.", errors)
        minimum_photos = photography.get("minimum_photos_at_level_5_per_vehicle")
        require(isinstance(minimum_photos, int) and minimum_photos >= 18, "photography.minimum_photos_at_level_5_per_vehicle deve essere ≥ 18.", errors)

    media_archive = config.get("media_archive")
    require(isinstance(media_archive, dict), "Manca l'oggetto media_archive.", errors)
    if isinstance(media_archive, dict):
        require(bool(media_archive.get("manifest")), "media_archive.manifest è obbligatorio.", errors)
        for key in ("download_authorized_only", "keep_link_only_records", "require_sha256_for_local_files", "require_manual_article_video_search"):
            require(media_archive.get(key) is True, f"media_archive.{key} deve essere true.", errors)

    aftermarket = config.get("aftermarket")
    require(isinstance(aftermarket, dict), "Manca l'oggetto aftermarket.", errors)
    if isinstance(aftermarket, dict):
        require(bool(aftermarket.get("catalog")), "aftermarket.catalog è obbligatorio.", errors)
        for key in ("appendix_required", "require_exact_compatibility", "require_legal_warranty_adas_hv_checks"):
            require(aftermarket.get(key) is True, f"aftermarket.{key} deve essere true.", errors)

    buyer_decision = config.get("buyer_decision")
    require(isinstance(buyer_decision, dict), "Manca l'oggetto buyer_decision.", errors)
    if isinstance(buyer_decision, dict):
        require(buyer_decision.get("profile_required") is True, "buyer_decision.profile_required deve essere true.", errors)
        require(buyer_decision.get("exact_pros_per_vehicle") == 10, "buyer_decision.exact_pros_per_vehicle deve essere 10.", errors)
        require(buyer_decision.get("exact_cons_per_vehicle") == 10, "buyer_decision.exact_cons_per_vehicle deve essere 10.", errors)
        require(len(buyer_decision.get("required_planes", [])) >= 9, "buyer_decision.required_planes deve coprire almeno nove piani.", errors)
        require(set(buyer_decision.get("required_levels", [])) == {"screening", "matrix", "scenarios", "decision"}, "buyer_decision.required_levels deve contenere screening, matrix, scenarios e decision.", errors)
        coverage = buyer_decision.get("minimum_weight_coverage")
        require(isinstance(coverage, (int, float)) and 0.5 <= coverage <= 1, "buyer_decision.minimum_weight_coverage deve essere tra 0,5 e 1.", errors)

    slides = config.get("slides")
    require(isinstance(slides, dict), "Manca l'oggetto slides.", errors)
    if isinstance(slides, dict):
        require(slides.get("required") is True, "slides.required deve essere true.", errors)
        require(slides.get("photos_per_vehicle") == 5, "slides.photos_per_vehicle deve essere 5.", errors)
        for key in ("require_description_average_price_pros_cons", "require_green_photo_price_content_design_gates_before_generation"):
            require(slides.get(key) is True, f"slides.{key} deve essere true.", errors)

    editorial_design = config.get("editorial_design")
    require(isinstance(editorial_design, dict), "Manca l'oggetto editorial_design.", errors)
    if isinstance(editorial_design, dict):
        for key in ("contract", "gate_config", "assessment", "gate_report"):
            require(bool(editorial_design.get(key)), f"editorial_design.{key} è obbligatorio.", errors)
        require(editorial_design.get("required_score_each") == 10, "editorial_design.required_score_each deve essere 10.", errors)
        for key in ("require_visual_review", "require_before_after", "require_pdf_web_slide_consistency"):
            require(editorial_design.get(key) is True, f"editorial_design.{key} deve essere true.", errors)

    lifecycle = config.get("catalog_lifecycle")
    require(isinstance(lifecycle, dict), "Manca l'oggetto catalog_lifecycle.", errors)
    if isinstance(lifecycle, dict):
        require(bool(lifecycle.get("registry")), "catalog_lifecycle.registry è obbligatorio.", errors)
        for key in ("allow_seamless_add", "remove_as_reversible_archive", "snapshot_before_transaction", "rollback_on_integrity_failure", "preserve_historical_records"):
            require(lifecycle.get(key) is True, f"catalog_lifecycle.{key} deve essere true.", errors)

    editorial_database = config.get("editorial_database")
    require(isinstance(editorial_database, dict), "Manca l'oggetto editorial_database.", errors)
    if isinstance(editorial_database, dict):
        for key in ("database", "schema", "config", "source", "analytical_terms"):
            require(bool(editorial_database.get(key)), f"editorial_database.{key} è obbligatorio.", errors)
        for key in ("stable_ids_required", "forbid_hard_coded_references", "dynamic_numbering_required", "dynamic_general_index_required", "dynamic_analytical_index_required", "two_pass_pdf_mapping_required", "invalidate_page_map_on_revision", "snapshot_before_mutation", "rollback_required"):
            require(editorial_database.get(key) is True, f"editorial_database.{key} deve essere true.", errors)

    review_existing = config.get("review_existing")
    require(isinstance(review_existing, dict), "Manca l'oggetto review_existing.", errors)
    if isinstance(review_existing, dict):
        for key in ("enabled", "preserve_originals", "require_inventory_sha256", "require_before_after_diff", "require_requirement_by_requirement_score_1_to_10", "require_compliance_before_after_delta", "require_dynamic_reference_migration", "require_design_before_after", "rerun_all_mandatory_gates"):
            require(review_existing.get(key) is True, f"review_existing.{key} deve essere true.", errors)

    quality = config.get("quality")
    require(isinstance(quality, dict), "Manca l'oggetto quality.", errors)
    if isinstance(quality, dict):
        for key in ("content_gate_required", "photo_gate_required", "typography_gate_required", "review_existing_gate_required", "simulator_gate_required", "extension_modules_gate_required", "catalog_integrity_gate_required", "compliance_assessment_required", "single_volume_gate_required", "simulator_report_export_gate_required", "anti_thin_content_gate_required", "content_research_cycle_gate_required", "editorial_design_gate_required", "editorial_database_gate_required", "hard_gate_exit_only_when_green", "critical_claims_require_primary_source", "software_tests_required"):
            require(quality.get(key) is True, f"quality.{key} deve essere true.", errors)
        minimum = quality.get("minimum_page_occupancy")
        median = quality.get("median_page_occupancy")
        require(isinstance(minimum, (int, float)) and 0.5 <= minimum <= 0.9, "quality.minimum_page_occupancy deve essere tra 0,50 e 0,90.", errors)
        require(isinstance(median, (int, float)) and isinstance(minimum, (int, float)) and median >= minimum, "quality.median_page_occupancy deve essere ≥ minimum_page_occupancy.", errors)

    summary = {
        "level": level,
        "target_content_pages": pages,
        "minimum_total_words": minimum_words,
        "vehicle_count": len(vehicles) if isinstance(vehicles, list) else 0,
        "required_deliverables": len(REQUIRED_DELIVERABLES),
    }
    return errors, warnings, summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida config Automotive Buyer Atlas.")
    parser.add_argument("config", type=Path, help="Percorso al file JSON di configurazione")
    parser.add_argument("--json", action="store_true", help="Stampa il risultato in JSON")
    args = parser.parse_args()

    try:
        config = load_json(args.config)
        errors, warnings, summary = validate(config)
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
        if summary:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
