# -*- coding: utf-8 -*-
"""
preflight.py — Verifica preventiva del restore, skill project-capsule — v. file VERSION.

Controllo non distruttivo, piu' profondo del dry-run, da eseguire PRIMA di
applicare un ripristino — in particolare su capsule ricevute da terzi o
capsule d'ambiente. Riconosce da solo il tipo di capsula (progetto, schemi
project-capsule/1.0-2.1, oppure ambiente, schema claude-env/1.0).

Controlli (esito PASS / WARN / FAIL per ciascuno):
    - archivio zip integro (CRC su ogni membro);
    - sidecar .sha256 coerente, se presente accanto alla capsula;
    - manifest presente e valido per il suo schema;
    - hash SHA-256 di ogni file incorporato (payload e componenti);
    - versione di Python adeguata (>= 3.8);
    - destinazione creabile e scrivibile (sonda di scrittura);
    - spazio disco libero >= 110% dei byte da scrivere;
    - conflitti con file gia' presenti e diversi nella destinazione;
    - percorsi risultanti oltre i 240 caratteri (limite classico Windows);
    - collisioni di sole maiuscole/minuscole fra i percorsi della capsula;
    - promemoria dei componenti richiesti non installabili da file.

Verdetto finale: GO (tutti PASS) / GO CON AVVERTENZE (nessun FAIL) / NO-GO.

Uso:
    python preflight.py --capsule <ZIP> --target <DIR> [--report PATH]

Exit code: 0 GO; 1 GO con avvertenze; 2 NO-GO o errore d'uso; 3 capsula o
manifest illeggibili.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import capsule_common as cc

WIN_PATH_LIMIT = 240


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Preflight non distruttivo del restore.")
    ap.add_argument("--capsule", required=True, help="Capsula .zip (progetto o ambiente).")
    ap.add_argument("--target", required=True, help="Destinazione prevista del ripristino.")
    ap.add_argument("--report", help="Salva il rapporto anche su file.")
    return ap.parse_args(argv)


class Check:
    def __init__(self) -> None:
        self.rows: List[Tuple[str, str, str]] = []

    def add(self, status: str, label: str, detail: str = "") -> None:
        self.rows.append((status, label, detail))

    @property
    def verdict(self) -> str:
        if any(s == "FAIL" for s, _, _ in self.rows):
            return "NO-GO"
        if any(s == "WARN" for s, _, _ in self.rows):
            return "GO CON AVVERTENZE"
        return "GO"


def collect_entries(manifest: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Voci uniformi {arc, dest_rel, sha256, bytes} per progetto o ambiente."""
    out: List[Dict[str, Any]] = []
    if manifest.get("schema") in cc.SUPPORTED_SCHEMAS:           # capsula di progetto
        for e in manifest["knowledge"]["files"]:
            if e.get("embedded"):
                out.append({"arc": f"payload/{e['path']}", "dest_rel": e["path"],
                            "sha256": e["sha256"], "bytes": e["bytes"]})
        for comp in manifest.get("components") or []:
            if comp.get("missing_at_capture"):
                continue
            base = f"components/{comp['type']}/{comp['name']}"
            for f in comp.get("files") or []:
                out.append({"arc": f"{base}/{f['path']}",
                            "dest_rel": f"{base}/{f['path']}",
                            "sha256": f["sha256"], "bytes": f["bytes"]})
    else:                                                        # capsula d'ambiente
        for s in manifest.get("sections") or []:
            prefix = (f"env/{s['name']}" if s.get("kind") == "env"
                      else f"projects/{s['name']}")
            for e in s.get("files") or []:
                out.append({"arc": f"{prefix}/{e['path']}",
                            "dest_rel": f"{prefix}/{e['path']}",
                            "sha256": e["sha256"], "bytes": e["bytes"]})
    return out


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    capsule = Path(args.capsule).resolve()
    target = Path(args.target).resolve()
    ck = Check()

    if not capsule.is_file():
        print(f"[errore] capsula inesistente: {capsule}", file=sys.stderr)
        return 2

    # 1. archivio integro
    try:
        zf = zipfile.ZipFile(capsule)
        bad = zf.testzip()
        if bad:
            ck.add("FAIL", "Archivio zip integro (CRC)", f"membro corrotto: {bad}")
        else:
            ck.add("PASS", "Archivio zip integro (CRC)", f"{len(zf.namelist())} membri")
    except zipfile.BadZipFile as e:
        print(f"[errore] zip illeggibile: {e}", file=sys.stderr)
        return 3

    # 2. sidecar
    side = capsule.with_name(capsule.name + ".sha256")
    if side.is_file():
        try:
            declared = side.read_text(encoding="utf-8").split()[0]
            actual = cc.sha256_file(capsule)
            ck.add("PASS" if declared == actual else "FAIL",
                   "Sidecar .sha256 coerente",
                   "combacia" if declared == actual else
                   f"dichiarato {declared[:12]}…, reale {actual[:12]}…")
        except (OSError, IndexError):
            ck.add("WARN", "Sidecar .sha256 coerente", "sidecar illeggibile")
    else:
        ck.add("WARN", "Sidecar .sha256 coerente", "sidecar assente accanto alla capsula")

    # 3. manifest
    names = set(zf.namelist())
    manifest: Optional[Dict[str, Any]] = None
    kind = ""
    for mname, mkind in (("CAPSULE_MANIFEST.json", "progetto"),
                         ("env-manifest.json", "ambiente")):
        if mname in names:
            try:
                manifest = cc.json.loads(zf.read(mname).decode("utf-8"))
                kind = mkind
            except ValueError:
                print(f"[errore] {mname} illeggibile", file=sys.stderr)
                return 3
            break
    if manifest is None:
        print("[errore] nessun manifest riconosciuto nella capsula", file=sys.stderr)
        return 3
    errors = (cc.validate_manifest(manifest) if kind == "progetto"
              else _validate_env(manifest))
    if errors:
        ck.add("FAIL", "Manifest valido",
               f"{len(errors)} errori (primo: {errors[0]})")
    else:
        ck.add("PASS", "Manifest valido", f"capsula di {kind}, schema {manifest.get('schema')}")

    entries = collect_entries(manifest) if not errors else []
    total_bytes = sum(e["bytes"] for e in entries)

    # 4. hash dei contenuti
    if entries:
        mismatch = missing = 0
        for e in entries:
            if e["arc"] not in names:
                missing += 1
                continue
            if cc.sha256_bytes(zf.read(e["arc"])) != e["sha256"]:
                mismatch += 1
        if mismatch or missing:
            ck.add("FAIL", "Hash dei file incorporati",
                   f"{mismatch} difformi, {missing} assenti su {len(entries)}")
        else:
            ck.add("PASS", "Hash dei file incorporati",
                   f"{len(entries)} file verificati ({total_bytes} byte)")

    # 5. python
    ok_py = sys.version_info >= (3, 8)
    ck.add("PASS" if ok_py else "FAIL", "Versione di Python >= 3.8",
           sys.version.split()[0])

    # 6. destinazione scrivibile
    writable = cc.check_writable(target)
    ck.add("PASS" if writable else "FAIL", "Destinazione creabile e scrivibile",
           str(target))

    # 7. spazio disco
    try:
        probe_dir = target if target.exists() else target.parent
        free = shutil.disk_usage(probe_dir).free
        need = int(total_bytes * 1.1)
        ck.add("PASS" if free >= need else "FAIL",
               "Spazio disco sufficiente (>=110% del necessario)",
               f"liberi {free} byte, richiesti ~{need}")
    except OSError as e:
        ck.add("WARN", "Spazio disco sufficiente", f"non determinabile: {e}")

    # 8. conflitti con file esistenti
    conflicts: List[str] = []
    for e in entries:
        dest = target / e["dest_rel"]
        if dest.is_file() and cc.sha256_file(dest) != e["sha256"]:
            conflicts.append(e["dest_rel"])
    if conflicts:
        ck.add("WARN", "Conflitti con file gia' presenti e diversi",
               f"{len(conflicts)} (primi: {', '.join(conflicts[:5])}) — "
               f"serviranno --overwrite e backup")
    else:
        ck.add("PASS", "Conflitti con file gia' presenti e diversi", "nessuno")

    # 9. percorsi lunghi (Windows)
    long_paths = [e["dest_rel"] for e in entries
                  if len(str(target / e["dest_rel"])) > WIN_PATH_LIMIT]
    if long_paths:
        ck.add("WARN", f"Percorsi oltre {WIN_PATH_LIMIT} caratteri (limite Windows)",
               f"{len(long_paths)} (primo: {long_paths[0][:80]}…)")
    else:
        ck.add("PASS", f"Percorsi entro {WIN_PATH_LIMIT} caratteri", "tutti")

    # 10. collisioni di solo case
    lower: Dict[str, List[str]] = {}
    for e in entries:
        lower.setdefault(e["dest_rel"].lower(), []).append(e["dest_rel"])
    coll = [v for v in lower.values() if len(set(v)) > 1]
    if coll:
        ck.add("WARN", "Collisioni di sole maiuscole/minuscole",
               f"{len(coll)} gruppi (su Windows/macOS un file sovrascrive l'altro)")
    else:
        ck.add("PASS", "Collisioni di sole maiuscole/minuscole", "nessuna")

    # 11. componenti richiesti (promemoria)
    req = manifest.get("required_components") or {}
    req_count = sum(len(req.get(k) or []) for k in ("skills", "plugins",
                                                    "mcp_connectors", "folders"))
    if kind == "ambiente":
        ck.add("WARN", "Passi manuali post-restore",
               "login, ri-approvazioni e installazione app restano manuali "
               "(checklist generata dal restore)")
    elif req_count:
        ck.add("WARN", "Componenti richiesti dichiarati",
               f"{req_count} voci da verificare in sessione dopo il restore")
    else:
        ck.add("PASS", "Componenti richiesti dichiarati", "nessuno")
    zf.close()

    # Rapporto
    L = [f"# Preflight — {capsule.name} → `{target}`", ""]
    L.append(f"- Tipo: capsula di {kind} | Verdetto: **{ck.verdict}**")
    L.append("")
    L.append("| Esito | Controllo | Dettaglio |")
    L.append("| --- | --- | --- |")
    for s, label, detail in ck.rows:
        L.append(f"| {s} | {label} | {detail} |")
    L.append("")
    if ck.verdict == "NO-GO":
        L.append("Esito: NON procedere con --apply finche' i FAIL non sono risolti.")
    elif ck.verdict == "GO CON AVVERTENZE":
        L.append("Esito: si puo' procedere, dopo aver valutato le avvertenze "
                 "(conflitti → --overwrite con backup; percorsi lunghi → "
                 "destinazione piu' corta; passi manuali → checklist).")
    else:
        L.append("Esito: via libera al ripristino.")
    report = "\n".join(L) + "\n"
    sys.stdout.write(report)
    if args.report:
        rp = Path(args.report)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(report, encoding="utf-8")
        print(f"[ok] rapporto salvato: {rp}", file=sys.stderr)

    return {"GO": 0, "GO CON AVVERTENZE": 1, "NO-GO": 2}[ck.verdict]


def _validate_env(m: Dict[str, Any]) -> List[str]:
    """Validazione minima del manifest d'ambiente (come claude_env.restore)."""
    errs: List[str] = []
    if m.get("schema") != "claude-env/1.0":
        return [f"schema non supportato: {m.get('schema')!r}"]
    if not isinstance(m.get("sections"), list):
        return ["sections mancante"]
    for i, s in enumerate(m["sections"]):
        if s.get("kind") not in ("env", "project") or not s.get("name"):
            errs.append(f"sections[{i}]: kind/name invalidi")
        for j, e in enumerate(s.get("files") or []):
            p = e.get("path")
            if not p or p.startswith("/") or ".." in Path(p).parts:
                errs.append(f"sections[{i}].files[{j}].path non sicuro")
            if not e.get("sha256") or len(e["sha256"]) != 64:
                errs.append(f"sections[{i}].files[{j}].sha256 malformato")
    return errs


if __name__ == "__main__":
    raise SystemExit(main())
