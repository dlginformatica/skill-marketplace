#!/usr/bin/env python3
"""Gate contenuti deterministico per Automotive Buyer Atlas."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


REFERENCE_DEF = re.compile(
    r"\[([A-Za-z0-9][A-Za-z0-9_.-]*)\]:\s*(?:\[[^\]]+\]\()?((?:https?|file)://[^\s)\"<]+|#[^\s\"<]+)",
    re.MULTILINE,
)
REFERENCE_USE = re.compile(r"\[([A-Za-z][A-Za-z0-9_.-]*-[A-Za-z0-9_.-]+)\]")
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD|FIXME|XXX|LOREM IPSUM|INSERIRE (?:QUI|FONTE|TESTO)|DA COMPLETARE)\b|\{\{[^}]+\}\}", re.IGNORECASE)
WORD = re.compile(r"\b[\wÀ-ÖØ-öø-ÿ’'-]+\b", re.UNICODE)


@dataclass
class Gate:
    name: str
    passed: bool
    metric: str
    threshold: str
    issues: list[str] = field(default_factory=list)


def load_json(path: Path | None, default: Any) -> Any:
    if path is None:
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Impossibile leggere {path}: {exc}") from exc


def normalize_paragraph(value: str) -> str:
    value = re.sub(r"\[[^\]]+\]\([^)]+\)", "", value)
    value = re.sub(r"\[[^\]]+\]", "", value)
    value = re.sub(r"\s+", " ", value).strip().casefold()
    return value


def normalize_for_search(value: str) -> str:
    value = re.sub(r"[`*_>#]", "", value)
    value = re.sub(r"\[[^\]]+\]\(([^)]+)\)", " ", value)
    value = re.sub(r"\s+", " ", value).strip().casefold()
    return value


def content_without_reference_definitions(text: str) -> str:
    return REFERENCE_DEF.sub("", text)


def audit_requirements(requirements: list[dict[str, Any]], corpus: str) -> Gate:
    issues: list[str] = []
    searchable = normalize_for_search(corpus)
    for item in requirements:
        item_id = str(item.get("id", "senza-id"))
        status = item.get("status")
        if status == "covered":
            snippets = item.get("evidence_snippets")
            if not isinstance(snippets, list) or not snippets:
                issues.append(f"{item_id}: coperto senza evidence_snippets.")
            else:
                missing = [snippet for snippet in snippets if normalize_for_search(str(snippet)) not in searchable]
                if missing:
                    issues.append(f"{item_id}: frammenti non trovati: {missing[:3]}.")
        elif status == "blocked":
            if not str(item.get("limitation", "")).strip():
                issues.append(f"{item_id}: blocco senza limitation.")
            sources = item.get("sources_consulted")
            if not isinstance(sources, list) or not sources:
                issues.append(f"{item_id}: blocco senza sources_consulted.")
        else:
            issues.append(f"{item_id}: stato non valido; usare covered o blocked.")
    return Gate("Requisiti coperti o bloccati", not issues, f"{len(requirements) - len(issues)}/{len(requirements)}", "100%", issues)


def audit_evidence(registry: list[dict[str, Any]], corpus: str) -> Gate:
    issues: list[str] = []
    searchable = normalize_for_search(corpus)
    required = ("id", "claim", "grade", "source_url", "as_of", "market", "evidence_snippet")
    for item in registry:
        item_id = str(item.get("id", "senza-id"))
        missing = [key for key in required if not item.get(key)]
        if missing:
            issues.append(f"{item_id}: campi mancanti {', '.join(missing)}.")
            continue
        if item.get("grade") not in {"A", "B"}:
            issues.append(f"{item_id}: claim critico con grado {item.get('grade')}, richiesto A/B.")
        if not str(item.get("source_url")).startswith(("https://", "http://")):
            issues.append(f"{item_id}: source_url non HTTP(S).")
        if normalize_for_search(str(item.get("evidence_snippet"))) not in searchable:
            issues.append(f"{item_id}: evidence_snippet non trovato nel corpus.")
    return Gate("Claim critici con fonte A/B", not issues, f"{len(registry) - len(issues)}/{len(registry)}", "100%", issues)


def audit_datasets(datasets: list[dict[str, Any]]) -> Gate:
    issues: list[str] = []
    for dataset in datasets:
        name = str(dataset.get("name", "dataset"))
        rows = dataset.get("rows", [])
        if not isinstance(rows, list):
            issues.append(f"{name}: rows non è una lista.")
            continue
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                issues.append(f"{name}[{index}]: riga non oggetto.")
                continue
            missing = [key for key in ("url", "date", "market") if not row.get(key)]
            if missing:
                issues.append(f"{name}[{index}]: mancano {', '.join(missing)}.")
    return Gate("Dataset con URL/data/mercato", not issues, str(len(issues)), "0 righe incomplete", issues)


def audit_external_gate(path: Path | None, name: str, required: bool) -> Gate:
    if path is None:
        return Gate(name, not required, "mancante", "VERDE" if required else "opzionale", [f"Report {name} non fornito."] if required else [])
    try:
        payload = load_json(path, {})
    except ValueError as exc:
        return Gate(name, False, "non leggibile", "VERDE", [str(exc)])
    raw = payload.get("overall")
    if raw is None and "passed" in payload:
        raw = "VERDE" if payload.get("passed") is True else "ROSSO"
    status = str(raw or "UNKNOWN").upper()
    passed = status in {"VERDE", "PASS", "GREEN"}
    return Gate(name, passed, status, "VERDE", [] if passed else [f"Il gate esterno {path} è {status}."])


def audit_corpus(corpus_paths: list[Path], config: dict[str, Any], requirements: list[dict[str, Any]], registry: list[dict[str, Any]], datasets: list[dict[str, Any]], software: dict[str, Any]) -> tuple[list[Gate], dict[str, Any]]:
    texts: list[str] = []
    hashes: dict[str, str] = {}
    for path in corpus_paths:
        text = path.read_text(encoding="utf-8")
        texts.append(f"\n<!-- FILE:{path} -->\n{text}")
        hashes[str(path)] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    corpus = "\n".join(texts)
    body = content_without_reference_definitions(corpus)
    # La baseline editoriale usa l'equivalente di `wc -w`: ogni unità separata
    # da spazi occupa superficie tipografica, inclusi numeri e URL citazionali.
    word_count = len(re.findall(r"\S+", corpus))
    chapter_count = len(re.findall(r"^#\s+\d+\.", corpus, re.MULTILINE))

    definitions = dict(REFERENCE_DEF.findall(corpus))
    generic_uses = set(re.findall(r"\[([^\]\n]+)\](?!\()", body))
    reference_like_uses = set(REFERENCE_USE.findall(body))
    used = {item for item in generic_uses if item in definitions} | reference_like_uses
    undefined = sorted(reference_like_uses - set(definitions))
    unused = sorted(set(definitions) - used)

    placeholders = [match.group(0) for match in PLACEHOLDER.finditer(corpus)]
    local_links = []
    link_targets = MARKDOWN_LINK.findall(corpus) + list(definitions.values())
    for target in link_targets:
        clean = target.strip().split()[0]
        if clean.startswith(("http://", "https://", "#", "mailto:", "data:", "/manus-storage/")):
            continue
        local_links.append(clean)

    paragraphs = [normalize_paragraph(part) for part in re.split(r"\n\s*\n", body)]
    long_paragraphs = [paragraph for paragraph in paragraphs if len(paragraph) >= 240 and not paragraph.startswith(("|", "#", ">"))]
    duplicates = sorted((paragraph, count) for paragraph, count in Counter(long_paragraphs).items() if count > 1)

    depth = config.get("depth", {})
    minimum_words = int(depth.get("minimum_total_words", 0))
    target_pages = int(depth.get("target_content_pages", 0))
    min_words_page = int(depth.get("minimum_words_per_content_page", 0))
    density_required = target_pages * min_words_page

    gates = [
        audit_requirements(requirements, corpus),
        audit_evidence(registry, corpus),
        Gate("Citazioni definite", not undefined, str(len(undefined)), "0 undefined", [f"Riferimento non definito: {item}" for item in undefined]),
        Gate("Citazioni usate", not unused, str(len(unused)), "0 inutilizzate", [f"Definizione non usata: {item}" for item in unused]),
        Gate("Segnaposto", not placeholders, str(len(placeholders)), "0", sorted(set(placeholders))[:50]),
        Gate("Percorsi locali nei link", not local_links, str(len(local_links)), "0", sorted(set(local_links))[:50]),
        Gate("Paragrafi lunghi duplicati", not duplicates, str(len(duplicates)), "0", [f"{count}× {paragraph[:160]}…" for paragraph, count in duplicates[:50]]),
        audit_datasets(datasets),
        Gate("Densità minima corpus", word_count >= max(minimum_words, density_required), str(word_count), f">= {max(minimum_words, density_required)} parole", [] if word_count >= max(minimum_words, density_required) else ["Corpus sotto il budget minimo di parole."]),
        Gate("Capitoli sostanziali", chapter_count >= 1, str(chapter_count), ">= 1", [] if chapter_count >= 1 else ["Nessun capitolo numerato di primo livello."]),
        Gate("Test software", int(software.get("failed", 0)) == 0, str(software.get("failed", "non dichiarato")), "0 falliti", [] if int(software.get("failed", 0)) == 0 else [str(item) for item in software.get("failures", [])]),
    ]

    metrics = {
        "words": word_count,
        "chapters": chapter_count,
        "reference_definitions": len(definitions),
        "reference_usages": len(used),
        "files": [str(path) for path in corpus_paths],
        "sha256": hashes,
    }
    return gates, metrics


def render_report(gates: list[Gate], metrics: dict[str, Any]) -> str:
    passed = all(gate.passed for gate in gates)
    lines = [
        "# Report gate contenuti",
        "",
        f"**Esito:** {'VERDE' if passed else 'ROSSO'}",
        "",
        "| Gate | Esito | Misura | Soglia |",
        "|---|---|---:|---:|",
    ]
    for gate in gates:
        lines.append(f"| {gate.name} | {'PASS' if gate.passed else 'FAIL'} | {gate.metric} | {gate.threshold} |")
    lines.extend(["", "## Metriche", "", f"Parole: **{metrics['words']}**. Capitoli: **{metrics['chapters']}**. Definizioni: **{metrics['reference_definitions']}**. Citazioni usate: **{metrics['reference_usages']}**.", ""])
    for gate in gates:
        if not gate.issues:
            continue
        lines.extend([f"## Rilievi — {gate.name}", ""])
        lines.extend(f"- {issue}" for issue in gate.issues)
        lines.append("")
    lines.extend(["## Impronte corpus", "", "| File | SHA-256 |", "|---|---|"])
    for path, digest in metrics["sha256"].items():
        lines.append(f"| `{path}` | `{digest}` |")
    lines.extend(["", "> Il processo può uscire dal loop soltanto con tutti i gate PASS. Un blocco documentato è accettabile solo nella matrice requisiti e non autorizza claim oltre la prova.", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Esegue il gate contenuti Automotive Buyer Atlas.")
    parser.add_argument("--corpus", action="append", type=Path, required=True, help="File Markdown; ripetibile")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--requirements", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--datasets", type=Path)
    parser.add_argument("--software-results", type=Path)
    parser.add_argument("--photo-gate-report", type=Path)
    parser.add_argument("--simulator-gate-report", type=Path)
    parser.add_argument("--catalog-gate-report", type=Path)
    parser.add_argument("--extension-gate-report", type=Path)
    parser.add_argument("--single-volume-gate-report", type=Path)
    parser.add_argument("--depth-gate-report", type=Path)
    parser.add_argument("--research-cycle-gate-report", type=Path)
    parser.add_argument("--editorial-design-gate-report", type=Path)
    parser.add_argument("--editorial-gate-report", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_output", type=Path)
    args = parser.parse_args()

    try:
        config = load_json(args.config, {})
        requirements = load_json(args.requirements, [])
        registry = load_json(args.evidence, [])
        datasets = load_json(args.datasets, [])
        software = load_json(args.software_results, {"failed": 0})
        gates, metrics = audit_corpus(args.corpus, config, requirements, registry, datasets, software)
        photo_required = config.get("quality", {}).get("photo_gate_required") is True
        gates.append(audit_external_gate(args.photo_gate_report, "Gate fotografico", photo_required))
        if args.photo_gate_report and args.photo_gate_report.is_file():
            metrics["photo_gate_report"] = {
                "path": str(args.photo_gate_report),
                "sha256": hashlib.sha256(args.photo_gate_report.read_bytes()).hexdigest(),
            }
        simulator_required = config.get("quality", {}).get("simulator_gate_required") is True
        gates.append(audit_external_gate(args.simulator_gate_report, "Gate simulatori multi-auto", simulator_required))
        if args.simulator_gate_report and args.simulator_gate_report.is_file():
            metrics["simulator_gate_report"] = {
                "path": str(args.simulator_gate_report),
                "sha256": hashlib.sha256(args.simulator_gate_report.read_bytes()).hexdigest(),
            }
        catalog_required = config.get("quality", {}).get("catalog_integrity_gate_required") is True
        gates.append(audit_external_gate(args.catalog_gate_report, "Gate integrità catalogo", catalog_required))
        if args.catalog_gate_report and args.catalog_gate_report.is_file():
            metrics["catalog_gate_report"] = {
                "path": str(args.catalog_gate_report),
                "sha256": hashlib.sha256(args.catalog_gate_report.read_bytes()).hexdigest(),
            }
        extension_required = config.get("quality", {}).get("extension_modules_gate_required") is True
        gates.append(audit_external_gate(args.extension_gate_report, "Gate media/aftermarket/buyer/slide", extension_required))
        if args.extension_gate_report and args.extension_gate_report.is_file():
            metrics["extension_gate_report"] = {
                "path": str(args.extension_gate_report),
                "sha256": hashlib.sha256(args.extension_gate_report.read_bytes()).hexdigest(),
            }
        single_volume_required = config.get("quality", {}).get("single_volume_gate_required") is True and config.get("publication", {}).get("output_mode") == "single-volume"
        gates.append(audit_external_gate(args.single_volume_gate_report, "Gate volume unico", single_volume_required))
        if args.single_volume_gate_report and args.single_volume_gate_report.is_file():
            metrics["single_volume_gate_report"] = {
                "path": str(args.single_volume_gate_report),
                "sha256": hashlib.sha256(args.single_volume_gate_report.read_bytes()).hexdigest(),
            }
        depth_required = config.get("quality", {}).get("anti_thin_content_gate_required") is True
        gates.append(audit_external_gate(args.depth_gate_report, "Gate anti-contenuto misero", depth_required))
        if args.depth_gate_report and args.depth_gate_report.is_file():
            metrics["depth_gate_report"] = {
                "path": str(args.depth_gate_report),
                "sha256": hashlib.sha256(args.depth_gate_report.read_bytes()).hexdigest(),
            }
        research_cycle_required = config.get("quality", {}).get("content_research_cycle_gate_required") is True
        gates.append(audit_external_gate(args.research_cycle_gate_report, "Gate ricerca/riscrittura anti-misero", research_cycle_required))
        if args.research_cycle_gate_report and args.research_cycle_gate_report.is_file():
            metrics["research_cycle_gate_report"] = {
                "path": str(args.research_cycle_gate_report),
                "sha256": hashlib.sha256(args.research_cycle_gate_report.read_bytes()).hexdigest(),
            }
        design_required = config.get("quality", {}).get("editorial_design_gate_required") is True
        gates.append(audit_external_gate(args.editorial_design_gate_report, "Gate design editoriale 10/10", design_required))
        if args.editorial_design_gate_report and args.editorial_design_gate_report.is_file():
            metrics["editorial_design_gate_report"] = {
                "path": str(args.editorial_design_gate_report),
                "sha256": hashlib.sha256(args.editorial_design_gate_report.read_bytes()).hexdigest(),
            }
        editorial_required = config.get("quality", {}).get("editorial_database_gate_required") is True
        gates.append(audit_external_gate(args.editorial_gate_report, "Gate database editoriale e rimandi dinamici", editorial_required))
        if args.editorial_gate_report and args.editorial_gate_report.is_file():
            metrics["editorial_gate_report"] = {
                "path": str(args.editorial_gate_report),
                "sha256": hashlib.sha256(args.editorial_gate_report.read_bytes()).hexdigest(),
            }
    except (ValueError, OSError) as exc:
        print(f"ERRORE: {exc}", file=sys.stderr)
        return 2

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(render_report(gates, metrics), encoding="utf-8")
    if args.json_output:
        payload = {
            "passed": all(gate.passed for gate in gates),
            "gates": [gate.__dict__ for gate in gates],
            "metrics": metrics,
        }
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{'VERDE' if all(gate.passed for gate in gates) else 'ROSSO'} — report: {args.report}")
    return 0 if all(gate.passed for gate in gates) else 1


if __name__ == "__main__":
    sys.exit(main())
