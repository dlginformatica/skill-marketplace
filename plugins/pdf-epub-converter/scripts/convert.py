#!/usr/bin/env python3
"""End-to-end orchestrator for PDF↔EPUB conversion with a quality-assurance loop.

Phases:
  1. INTAKE     — validated on the CLI.
  2. ANALYSE    — analyse_source.py produces analysis.json.
  3. CONVERT    — page_sanitizer → typography_control → pdf_to_epub/epub_to_pdf.
  4. INSPECT    — quality_inspector.py produces qa_report.json and qa_report.html.
  5. REVIEW     — caller (human in the loop) looks at qa_report.html.
  6. REFINE     — if score < target, refinement flags are applied and phase 3
                  is repeated, up to --max-iterations.

Usage:
    python scripts/convert.py \
        --direction pdf-to-epub \
        --input libro.pdf --output libro.epub \
        --output-profile reflowable \
        --typography-profile preserve-original \
        --language auto \
        --quality-target 100 \
        --max-iterations 7 \
        [--refinement-file iterN_refinements.json]

The refinement file (JSON list of CLI strings) is consulted between iterations to
apply the knobs listed in references/refinement_matrix.md. If absent, the script
uses the QA report to pick corrective flags automatically.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

LOG = logging.getLogger("convert")

SCRIPTS = Path(__file__).resolve().parent


def run(cmd: list[str], log_path: Path) -> int:
    LOG.info("+ %s", " ".join(cmd))
    with log_path.open("ab") as lf:
        lf.write(("\n$ " + " ".join(cmd) + "\n").encode("utf-8"))
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        assert proc.stdout is not None
        for line in proc.stdout:
            lf.write(line)
            sys.stdout.buffer.write(line)
        rc = proc.wait()
    return rc


@dataclass
class RunState:
    work_root: Path
    iteration: int = 0
    # Flag effettivamente passati agli script della pipeline in questa
    # iterazione: si accumulano fra un'iterazione e l'altra (vedi merge_flags).
    refinement_flags: dict[str, str] = field(default_factory=dict)
    # Flag forniti dall'utente con --refinement-file: vincoli persistenti,
    # riapplicati a ogni iterazione e mai sovrascritti dai flag automatici.
    user_flags: dict[str, str] = field(default_factory=dict)


# Gruppi di flag mutuamente esclusivi: applicare un flag del gruppo rimuove
# gli altri flag dello stesso gruppo (regola «l'ultimo vince» della
# references/refinement_matrix.md, §"How to chain multiple corrections",
# punto 3). Per uno *stesso* flag con valore diverso vince l'ultimo valore
# e tutti gli altri flag restano applicati.
MUTUALLY_EXCLUSIVE: tuple[frozenset[str], ...] = (
    frozenset({"--image-quality", "--jpeg-quality", "--png-compression"}),
    frozenset({"--font-fallbacks", "--embed-all-fonts"}),
)


def merge_flags(current: dict[str, str], new: dict[str, str],
                pinned: dict[str, str] | None = None) -> dict[str, str]:
    """Fonde i flag della nuova iterazione con quelli gia' applicati.

    - i flag gia' applicati restano (correggere un criterio non annulla piu'
      la correzione ottenuta al giro precedente);
    - stesso flag con valore diverso: vince il valore nuovo, gli altri flag
      restano;
    - flag mutuamente esclusivi (MUTUALLY_EXCLUSIVE): il flag nuovo scaccia
      gli altri del suo gruppo;
    - `pinned` (i flag utente da --refinement-file) sono vincoli persistenti:
      vengono riapplicati per ultimi, quindi vincono sempre e non possono
      essere ne' sovrascritti ne' scacciati dai flag automatici.
    """
    pinned = pinned or {}
    merged = dict(current)
    for flag, value in new.items():
        for group in MUTUALLY_EXCLUSIVE:
            if flag in group:
                for other in group:
                    if other != flag and other in merged and other not in pinned:
                        merged.pop(other)
        merged[flag] = value
    merged.update(pinned)
    return merged


def qa_flags_from_report(report: dict, direction: str) -> tuple[dict[str, str], list[str]]:
    """Turn failed/partial criteria into CLI flags for the next iteration.

    Only flags that the pipeline scripts actually accept (the per-script
    whitelists in do_iteration) are generated. Failed criteria without an
    automatic knob are returned as notes, so the report can state that no
    automatic knob is available instead of iterating in vain.
    Returns (flags, no_knob_notes).
    """
    flags: dict[str, str] = {}
    notes: list[str] = []
    for c in report.get("criteria", []):
        if c["status"] == "pass" or c["status"] == "skipped":
            continue
        code = c["code"]
        if code == "A2" and direction == "pdf-to-epub":
            # pdf_to_epub.py: --reading-order
            flags.setdefault("--reading-order", "pdfminer-strict")
        elif code == "D1":
            # pdf_to_epub.py / epub_to_pdf.py: --image-resample-strategy, --allow-upsample
            flags.setdefault("--image-resample-strategy", "aggressive")
            flags.setdefault("--allow-upsample", "1.15")
        elif code == "E1" and direction == "pdf-to-epub":
            # page_sanitizer.py (PDF input only): --blank-page-detection
            flags.setdefault("--blank-page-detection", "aggressive")
        elif code == "E2" and direction == "pdf-to-epub":
            # page_sanitizer.py (PDF input only): --duplicate-page-drop
            flags.setdefault("--duplicate-page-drop", "true")
        else:
            notes.append(f"criterio {code}: nessun knob automatico disponibile")
    return flags, notes


def do_iteration(args: argparse.Namespace, state: RunState) -> dict[str, Any]:
    state.iteration += 1
    it_dir = state.work_root / f"iter-{state.iteration}"
    it_dir.mkdir(parents=True, exist_ok=True)
    log_path = state.work_root / "conversion.log"
    LOG.info("=== iteration %d ===", state.iteration)

    # ── Phase 2: ANALYSE ──
    analysis_json = it_dir / "analysis.json"
    rc = run([sys.executable, str(SCRIPTS / "analyse_source.py"),
              "--input", str(args.input), "--out", str(analysis_json)], log_path)
    if rc != 0:
        raise SystemExit(f"analyse_source failed (rc={rc})")

    # ── Phase 3a: TYPOGRAPHY ──
    typography_used = it_dir / "typography.used.json"
    rc = run([sys.executable, str(SCRIPTS / "typography_control.py"),
              "--analysis", str(analysis_json),
              "--profile", args.typography_profile,
              "--language", args.language,
              "--out", str(typography_used)], log_path)
    if rc != 0:
        raise SystemExit(f"typography_control failed (rc={rc})")

    # ── Phase 3b: PAGE SANITIZE (only for PDF input) ──
    sanitize_report = it_dir / "sanitize.json"
    sanitized_input = args.input
    if args.input.suffix.lower() == ".pdf":
        sanitized_input = it_dir / f"sanitized{args.input.suffix}"
        cmd = [sys.executable, str(SCRIPTS / "page_sanitizer.py"),
               "--input", str(args.input),
               "--output", str(sanitized_input),
               "--analysis", str(analysis_json),
               "--report", str(sanitize_report)]
        for flag in ("--blank-page-detection", "--duplicate-page-drop",
                     "--rotation-autofix", "--empty-glyph-threshold"):
            if flag in state.refinement_flags:
                cmd += [flag, state.refinement_flags[flag]]
        rc = run(cmd, log_path)
        if rc != 0:
            raise SystemExit(f"page_sanitizer failed (rc={rc})")

    # ── Phase 3c: CONVERT ──
    output_path = args.output if state.iteration == 1 else it_dir / args.output.name
    workdir = it_dir / "conv"
    workdir.mkdir(parents=True, exist_ok=True)
    images_report = workdir / "images.report.json"

    if args.direction == "pdf-to-epub":
        cmd = [sys.executable, str(SCRIPTS / "pdf_to_epub.py"),
               "--input", str(sanitized_input),
               "--output", str(output_path),
               "--typography", str(typography_used),
               "--output-profile", args.output_profile,
               "--workdir", str(workdir)]
        for flag in ("--image-resample-strategy", "--allow-upsample",
                     "--reading-order"):
            if flag in state.refinement_flags:
                cmd += [flag, state.refinement_flags[flag]]
    else:
        cmd = [sys.executable, str(SCRIPTS / "epub_to_pdf.py"),
               "--input", str(sanitized_input),
               "--output", str(output_path),
               "--typography", str(typography_used),
               "--output-profile", args.output_profile,
               "--workdir", str(workdir)]
        for flag in ("--image-resample-strategy", "--allow-upsample",
                     "--pdfa-version"):
            if flag in state.refinement_flags:
                cmd += [flag, state.refinement_flags[flag]]

    rc = run(cmd, log_path)
    if rc != 0:
        raise SystemExit(f"{args.direction} failed (rc={rc})")

    # ── Phase 3d: POSTPROCESS ──
    post_out = output_path
    rc = run([sys.executable, str(SCRIPTS / "postprocess.py"),
              "--input", str(output_path),
              "--output", str(post_out)], log_path)
    if rc != 0:
        LOG.warning("postprocess exited with rc=%d (continuing)", rc)

    # ── Phase 4: QA ──
    qa_json = it_dir / "qa_report.json"
    qa_html = it_dir / "qa_report.html"
    cmd = [sys.executable, str(SCRIPTS / "quality_inspector.py"),
           "--source", str(args.input),
           "--output", str(output_path),
           "--source-analysis", str(analysis_json),
           "--typography-used", str(typography_used),
           "--json-out", str(qa_json),
           "--html-out", str(qa_html),
           "--target-score", str(args.quality_target)]
    if images_report.exists():
        cmd += ["--images-report", str(images_report)]
    if sanitize_report.exists():
        cmd += ["--sanitize-report", str(sanitize_report)]
    rc = run(cmd, log_path)
    if rc != 0:
        raise SystemExit(f"quality_inspector failed (rc={rc})")

    report = json.loads(qa_json.read_text(encoding="utf-8"))
    LOG.info("iteration %d — score %.1f / %.1f (target)",
             state.iteration, report["total_score"], args.quality_target)

    # Mirror latest outputs to the qa folder root for convenience.
    latest_html = state.work_root / "qa_report.html"
    latest_json = state.work_root / "qa_report.json"
    shutil.copy2(qa_html, latest_html)
    shutil.copy2(qa_json, latest_json)

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--direction", required=True,
                        choices=["pdf-to-epub", "epub-to-pdf"])
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--output-profile", required=True,
                        choices=["reflowable", "fixed-layout",
                                  "print-ready-pdf", "digital-pdf"])
    parser.add_argument("--typography-profile", default="preserve-original",
                        choices=["preserve-original", "book-classic",
                                  "book-modern", "custom"])
    parser.add_argument("--language", default="auto")
    parser.add_argument("--quality-target", type=float, default=100.0)
    parser.add_argument("--max-iterations", type=int, default=7)
    parser.add_argument("--refinement-file", type=Path, default=None,
                        help="Optional JSON object mapping CLI flags to values. "
                             "These are persistent user constraints: they are applied "
                             "from iteration 1 and kept, unchanged, in every following "
                             "iteration (automatic flags never override them).")
    parser.add_argument("--non-interactive", action="store_true",
                        help="Do not prompt; stop when target reached or max-iterations hit")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    qa_root = args.output.parent / (args.output.stem + ".qa")
    qa_root.mkdir(parents=True, exist_ok=True)
    state = RunState(work_root=qa_root)

    if args.refinement_file and args.refinement_file.exists():
        state.user_flags = dict(json.loads(args.refinement_file.read_text("utf-8")))
        state.refinement_flags.update(state.user_flags)

    last_report: dict[str, Any] | None = None
    results: list[tuple[int, float, Path]] = []  # (iteration, score, output path)
    no_knob_notes: list[str] = []
    # Memoria di tutti i set di flag gia' provati: interrompe le oscillazioni
    # A->B->A->B, che il confronto con la sola iterazione precedente non vedeva.
    tried_flagsets: set[frozenset] = {frozenset(state.refinement_flags.items())}
    stop_reason: str | None = None
    best_seen: float | None = None
    stale_rounds = 0
    for _ in range(args.max_iterations):
        last_report = do_iteration(args, state)
        score = float(last_report["total_score"])
        it_output = (args.output if state.iteration == 1
                     else qa_root / f"iter-{state.iteration}" / args.output.name)
        results.append((state.iteration, score, it_output))
        if last_report["total_score"] >= args.quality_target:
            LOG.info("Quality target reached.")
            stop_reason = "target di qualita' raggiunto"
            no_knob_notes = []   # note dell'iterazione precedente: non pertinenti
            break
        # Stallo: il punteggio non migliora per due iterazioni consecutive.
        if best_seen is None or score > best_seen + 1e-9:
            best_seen, stale_rounds = score, 0
        else:
            stale_rounds += 1
            if stale_rounds >= 2:
                stop_reason = (f"punteggio fermo a {best_seen:.1f} per 2 iterazioni "
                               f"consecutive: loop terminato")
                LOG.info("%s", stop_reason)
                break
        if args.non_interactive:
            new_flags, no_knob_notes = qa_flags_from_report(last_report, args.direction)
            for note in no_knob_notes:
                LOG.info("%s", note)
            if not new_flags:
                stop_reason = "nessun flag automatico applicabile: loop terminato"
                LOG.info("%s", stop_reason)
                break
            merged = merge_flags(state.refinement_flags, new_flags, state.user_flags)
            key = frozenset(merged.items())
            if key in tried_flagsets:
                stop_reason = ("set di flag gia' provato (oscillazione fra criteri): "
                               "loop terminato")
                LOG.info("%s", stop_reason)
                break
            tried_flagsets.add(key)
            state.refinement_flags = merged
            LOG.info("Flag attivi per l'iterazione %d: %s", state.iteration + 1,
                     " ".join(f"{k} {v}" for k, v in sorted(merged.items())) or "(nessuno)")
        else:
            LOG.info("Score %.1f below target %.1f — open %s and decide which defects "
                      "to fix; re-run convert.py with the flags from the refinement matrix.",
                      last_report["total_score"], args.quality_target,
                      qa_root / "qa_report.html")
            stop_reason = "revisione manuale richiesta (modalita' interattiva)"
            break
    if stop_reason is None:
        stop_reason = f"numero massimo di iterazioni raggiunto ({args.max_iterations})"

    # Copy-back: deliver the output of the best-scoring iteration to
    # args.output (iterations >= 2 write only inside iter-N/).
    best_iteration: int | None = None
    best_score: float | None = None
    if results:
        best_iteration, best_score, best_path = max(results, key=lambda r: (r[1], -r[0]))
        if best_path != args.output and best_path.exists():
            shutil.copy2(best_path, args.output)
            LOG.info("Output consegnato dall'iterazione %d (score %.1f): %s -> %s",
                     best_iteration, best_score, best_path, args.output)

    summary = {
        "final_score": best_score if best_score is not None else
                       (last_report["total_score"] if last_report else None),
        "best_iteration": best_iteration,
        "iterations_used": state.iteration,
        "qa_root": str(qa_root),
        "output": str(args.output),
        "quality_target": args.quality_target,
        "no_automatic_knob": no_knob_notes,
        "stop_reason": stop_reason,
        "flags_applied": dict(sorted(state.refinement_flags.items())),
        "user_flags": dict(sorted(state.user_flags.items())),
        "flagsets_tried": len(tried_flagsets),
    }
    notes_md = "".join(f"- {n}\n" for n in no_knob_notes)
    flags_md = " ".join(f"{k} {v}" for k, v in sorted(state.refinement_flags.items()))
    user_md = " ".join(f"{k} {v}" for k, v in sorted(state.user_flags.items()))
    (qa_root / "final_summary.md").write_text(
        "# Final summary\n\n"
        f"- Output: {args.output}\n"
        f"- Final score: {summary['final_score']}\n"
        f"- Best iteration (delivered output): {summary['best_iteration']}\n"
        f"- Iterations used: {summary['iterations_used']}\n"
        f"- Target: {summary['quality_target']}\n"
        f"- Stop reason: {stop_reason}\n"
        f"- Flag sets tried: {summary['flagsets_tried']}\n"
        f"- Flags applied in the last iteration: {flags_md or '(none)'}\n"
        f"- Persistent user flags (--refinement-file): {user_md or '(none)'}\n"
        f"- QA folder: {summary['qa_root']}\n"
        + (f"\n## Criteri senza knob automatico\n\n{notes_md}" if notes_md else ""),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
