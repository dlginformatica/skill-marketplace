# -*- coding: utf-8 -*-
"""
migrate.py — Modo MIGRAZIONE MODELLO della skill project-capsule — v. file VERSION.

Prende un progetto per intero — file, componenti e conversazione integrale —
creato con un modello e lo prepara alla rigenerazione sullo stesso computer
con un altro modello:

    1. cattura una capsula completa del progetto (riuso di capture.py),
       includendo la conversazione come componenti di tipo `conversation`
       (trascrizione integrale + elements.json con ogni elemento);
    2. rinomina la cartella del progetto originale in <nome>.<modello-vecchio>;
    3. crea <nome>.<modello-nuovo> e vi ripristina l'intera capsula con
       verifica hash (riuso di restore.py);
    4. deposita nella nuova cartella la capsula, il suo sidecar .sha256,
       MIGRATION_REPORT.md e REGENERATION_PROMPT.md: il protocollo in due
       fasi (re-ingest + verifica, poi rigenerazione completa) che il modello
       nuovo esegue alla prima apertura.

Cosa NON puo' fare lo script (limiti dichiarati): cambiare modello o aprire
conversazioni nel client (lo fa l'utente); rinominare l'entita' "progetto"
interna all'applicazione (si rinomina dall'interfaccia; qui si rinominano le
cartelle); leggere la conversazione (la trascrizione e gli elementi li
compila Claude in sessione e li passa con --transcript / --elements).

Uso:
    python migrate.py --project <DIR> --new-model <NOME> --old-model <NOME>
                      [--transcript transcript.md] [--elements elements.json]
                      [--context context.json] [--components comp.json]
                      [--config capsule.config.json] [--profile NOME]
                      [--apply]

Senza --apply: prova a secco, stampa il MIGRATION_PLAN e non tocca nulla.
Exit code: 0 successo; 1 anomalie hash nel ripristino; 2 errore d'uso
(destinazioni gia' esistenti, percorsi mancanti, argomenti invalidi).
"""

from __future__ import annotations

import argparse
import io
import json
import shutil
import sys
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any, Dict, List, Optional

import capsule_common as cc
import capture
import restore

SCRIPT_DIR = Path(__file__).resolve().parent
PROMPT_TEMPLATE = SCRIPT_DIR.parent / "assets" / "regeneration-prompt.md"


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Migra un progetto (file + conversazione) verso un altro modello.")
    ap.add_argument("--project", required=True, help="Cartella radice del progetto da migrare.")
    ap.add_argument("--new-model", required=True, help="Nome del modello di destinazione (suffisso nuovo).")
    ap.add_argument("--old-model", required=True, help="Nome del modello d'origine (suffisso del vecchio).")
    ap.add_argument("--transcript", help="Trascrizione integrale della conversazione (file .md).")
    ap.add_argument("--elements", help="Elenco strutturato degli elementi della conversazione (elements.json).")
    ap.add_argument("--context", help="JSON di contesto di sessione (come in capture.py).")
    ap.add_argument("--components", help="JSON con ulteriori componenti da incorporare.")
    ap.add_argument("--config", help="capsule.config.json (default: profilo backup-completo).")
    ap.add_argument("--profile", help="Profilo di cattura (default: backup-completo).")
    ap.add_argument("--apply", action="store_true",
                    help="Esegue davvero (default: prova a secco con MIGRATION_PLAN).")
    return ap.parse_args(argv)


def model_suffix(model: str) -> str:
    """Suffisso di cartella sicuro per il nome del modello (punti ammessi)."""
    return "".join(ch if ch.isalnum() or ch in "-_." else "-" for ch in model.strip()) or "modello"


def conversation_components(transcript: Optional[str],
                            elements: Optional[str]) -> List[Dict[str, Any]]:
    """Voci componente per la conversazione (tipo conversation)."""
    comps: List[Dict[str, Any]] = []
    if transcript:
        comps.append({"type": "conversation", "name": "trascrizione",
                      "path": transcript,
                      "note": "Trascrizione integrale della conversazione d'origine."})
    if elements:
        comps.append({"type": "conversation", "name": "elementi",
                      "path": elements,
                      "note": "Elenco strutturato di ogni elemento della conversazione "
                              "(messaggi, decisioni, istruzioni, deliverable, questioni aperte)."})
    return comps


def run_capture(args: argparse.Namespace, out_dir: Path,
                extra_components: List[Dict[str, Any]]) -> Path:
    """Invoca capture.main con gli argomenti della migrazione. Ritorna il path della capsula."""
    comp_file: Optional[Path] = None
    merged: List[Dict[str, Any]] = []
    if args.components:
        loaded = cc.load_json(Path(args.components))
        if not isinstance(loaded, list):
            raise ValueError("--components: il file deve contenere una lista JSON")
        merged.extend(loaded)
    merged.extend(extra_components)
    if merged:
        comp_file = out_dir / ".migration-components.json"
        cc.dump_json(merged, comp_file)

    argv = ["--project", str(args.project), "--out", str(out_dir)]
    if args.config:
        argv += ["--config", args.config]
    argv += ["--profile", args.profile or "backup-completo"]
    if args.context:
        argv += ["--context", args.context]
    if comp_file:
        argv += ["--components", str(comp_file)]

    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = capture.main(argv)
    if comp_file:
        try:
            comp_file.unlink()
        except OSError:
            pass
    if rc != 0:
        raise RuntimeError(f"cattura fallita (exit {rc})")
    zip_path = Path(buf.getvalue().strip().splitlines()[-1])
    if not zip_path.is_file():
        raise RuntimeError(f"capsula non trovata dopo la cattura: {zip_path}")
    return zip_path


def run_restore(capsule: Path, target: Path) -> int:
    """Invoca restore.main --apply sulla nuova cartella. Ritorna l'exit code."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = restore.main(["--capsule", str(capsule), "--target", str(target), "--apply"])
    return rc


def render_prompt(project_name: str, old_model: str, new_model: str,
                  old_folder: Path, new_folder: Path, capsule_name: str) -> str:
    if not PROMPT_TEMPLATE.is_file():
        raise RuntimeError(f"template del protocollo mancante: {PROMPT_TEMPLATE}")
    text = PROMPT_TEMPLATE.read_text(encoding="utf-8")
    for key, val in (
        ("{{PROJECT_NAME}}", project_name),
        ("{{OLD_MODEL}}", old_model),
        ("{{NEW_MODEL}}", new_model),
        ("{{OLD_FOLDER}}", str(old_folder)),
        ("{{NEW_FOLDER}}", str(new_folder)),
        ("{{CAPSULE}}", capsule_name),
        ("{{DATE}}", cc.now_local_iso()),
    ):
        text = text.replace(key, val)
    return text


def render_report(project_name: str, old_model: str, new_model: str,
                  old_folder: Path, new_folder: Path, capsule_name: str,
                  restore_rc: int, has_transcript: bool, has_elements: bool) -> str:
    L = [
        f"# Rapporto di migrazione — {project_name}",
        "",
        f"- Eseguita: {cc.now_local_iso()}",
        f"- Modello d'origine: {old_model}",
        f"- Modello di destinazione: {new_model}",
        f"- Cartella originale (rinominata): `{old_folder}`",
        f"- Cartella rigenerata (questa): `{new_folder}`",
        f"- Capsula: `{capsule_name}` (sidecar `.sha256` accanto)",
        f"- Ripristino: {'hash tutti OK' if restore_rc == 0 else 'ANOMALIE RILEVATE (vedi RESTORE_REPORT.md)'}",
        f"- Conversazione: trascrizione {'inclusa' if has_transcript else 'NON inclusa'} | "
        f"elementi {'inclusi' if has_elements else 'NON inclusi'}",
        "",
        "## Prossimi passi",
        "",
        "1. Nell'applicazione, rinomina (se vuoi) il progetto seguendo le cartelle:",
        f"   vecchio → `{old_folder.name}`, nuovo → `{new_folder.name}`.",
        f"2. Apri una NUOVA conversazione con il modello {new_model} su questa",
        "   cartella.",
        "3. Fai eseguire al nuovo modello `REGENERATION_PROMPT.md`: FASE 1",
        "   re-ingest e verifica, FASE 2 rigenerazione completa in `rigenerati/`.",
        "   L'esito va in `REGENERATION_REPORT.md`.",
        "",
        "La cartella originale non e' stata modificata nel contenuto: solo",
        "rinominata. Resta la base di confronto autentica (hash nella capsula).",
        "",
    ]
    return "\n".join(L)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    project = Path(args.project).resolve()
    if not project.is_dir():
        print(f"[errore] cartella progetto inesistente: {project}", file=sys.stderr)
        return 2
    for label, p in (("--transcript", args.transcript), ("--elements", args.elements),
                     ("--context", args.context), ("--components", args.components)):
        if p and not Path(p).is_file():
            print(f"[errore] {label}: file inesistente: {p}", file=sys.stderr)
            return 2

    name = project.name
    parent = project.parent
    suf_old = model_suffix(args.old_model)
    suf_new = model_suffix(args.new_model)
    if suf_old == suf_new:
        print("[errore] --old-model e --new-model coincidono: nessuna migrazione "
              "da fare.", file=sys.stderr)
        return 2
    if name.endswith(f".{suf_old}") or name.endswith(f".{suf_new}"):
        print(f"[errore] la cartella '{name}' porta gia' un suffisso di modello: "
              "sembra l'esito di una migrazione precedente. Esegui la migrazione "
              "dalla cartella senza suffisso, o rinomina prima il progetto.",
              file=sys.stderr)
        return 2
    old_folder = parent / f"{name}.{suf_old}"
    new_folder = parent / f"{name}.{suf_new}"
    if old_folder.exists() or new_folder.exists():
        print(f"[errore] destinazione gia' esistente: "
              f"{old_folder if old_folder.exists() else new_folder}", file=sys.stderr)
        return 2

    if not args.transcript:
        print("[avviso] nessuna trascrizione (--transcript): la migrazione resta "
              "valida ma la conversazione NON sara' integrale.", file=sys.stderr)
    if not args.elements:
        print("[avviso] nessun elenco elementi (--elements): il protocollo di "
              "rigenerazione non potra' verificare la copertura totale.", file=sys.stderr)

    if not args.apply:
        # MIGRATION_PLAN: prova a secco, nessuna scrittura.
        file_count = sum(1 for _ in cc.iter_files(project))
        print("# MIGRATION_PLAN (prova a secco — nessuna modifica eseguita)")
        print()
        print(f"- Progetto: `{project}` ({file_count} file scansionabili)")
        print(f"- Rinomina originale → `{old_folder}`")
        print(f"- Nuova cartella → `{new_folder}` (ripristino integrale dalla capsula)")
        print(f"- Capsula: profilo '{args.profile or 'backup-completo'}', "
              f"conversazione: trascrizione {'si' if args.transcript else 'NO'}, "
              f"elementi {'si' if args.elements else 'NO'}")
        print(f"- Nella nuova cartella: capsula + sidecar, REGENERATION_PROMPT.md "
              f"(fasi: re-ingest+verifica, rigenerazione completa), MIGRATION_REPORT.md")
        print()
        print("Rieseguire con --apply per procedere.")
        return 0

    print(f"[1/5] Cattura capsula da {project}", file=sys.stderr)
    extra = conversation_components(args.transcript, args.elements)
    capsule = run_capture(args, parent, extra)
    sidecar = capsule.with_name(capsule.name + ".sha256")

    print(f"[2/5] Rinomina originale → {old_folder.name}", file=sys.stderr)
    project.rename(old_folder)

    print(f"[3/5] Creazione e ripristino → {new_folder.name}", file=sys.stderr)
    new_folder.mkdir(parents=True)
    restore_rc = run_restore(capsule, new_folder)
    if restore_rc not in (0, 1):
        print(f"[errore] ripristino fallito (exit {restore_rc}); l'originale e' "
              f"conservato in {old_folder}", file=sys.stderr)
        return restore_rc

    print("[4/5] Deposito capsula, protocollo e rapporto", file=sys.stderr)
    shutil.move(str(capsule), str(new_folder / capsule.name))
    if sidecar.is_file():
        shutil.move(str(sidecar), str(new_folder / sidecar.name))
    prompt = render_prompt(name, args.old_model, args.new_model,
                           old_folder, new_folder, capsule.name)
    (new_folder / "REGENERATION_PROMPT.md").write_text(prompt, encoding="utf-8")
    report = render_report(name, args.old_model, args.new_model, old_folder,
                           new_folder, capsule.name, restore_rc,
                           bool(args.transcript), bool(args.elements))
    (new_folder / "MIGRATION_REPORT.md").write_text(report, encoding="utf-8")

    print("[5/5] Esito", file=sys.stderr)
    if restore_rc == 1:
        print("[avviso] il ripristino segnala anomalie: leggere RESTORE_REPORT.md "
              "nella nuova cartella prima di proseguire.", file=sys.stderr)
    print(f"[ok] migrazione completata: {new_folder}", file=sys.stderr)
    print(str(new_folder))
    return restore_rc


if __name__ == "__main__":
    raise SystemExit(main())
