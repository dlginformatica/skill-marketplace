# -*- coding: utf-8 -*-
"""
upgrade.py — Aggiornamento alla release piu' recente, skill project-capsule — v. file VERSION.

Rileva l'ultima release disponibile nella cartella delle release del progetto
(le sottocartelle `v.X.Y` con dentro `project-capsule.zip`), la confronta con
la versione della skill in esecuzione (file VERSION nella radice della skill)
e, su richiesta, prepara l'aggiornamento.

Cosa fa --apply: apre il gestore file sulla cartella della release piu'
recente, con lo zip pronto per Impostazioni → Capabilities di Cowork; con
--install-dir copia inoltre l'albero della skill nuova in
<DIR>/project-capsule (aggiornamento in place per installazioni filesystem,
es. Claude Code: i file sostituiti vengono prima salvati in
.capsule-backup/<timestamp>/).

Cosa NON puo' fare (limite dichiarato): completare l'installazione dentro
Cowork — il caricamento dello zip nella GUI richiede il clic dell'utente.

Uso:
    python upgrade.py [--releases-root DIR] [--apply] [--install-dir DIR]

Default di --releases-root: la cartella due livelli sopra la skill in
esecuzione (layout del progetto: <root>/v.X.Y/project-capsule/).

Output macchina (per la GUI): righe CURRENT=, LATEST=, LATEST_DIR=,
LATEST_ZIP=, LATEST_GUI=.
Exit code: 0 gia' aggiornata; 10 aggiornamento disponibile (o applicato);
2 errore d'uso o nessuna release trovata.
"""

from __future__ import annotations

import argparse
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Tuple

import capsule_common as cc

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
VERSION_FILE = SKILL_ROOT / "VERSION"


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Aggiorna la skill all'ultima release.")
    ap.add_argument("--releases-root",
                    help="Cartella che contiene le release v.X.Y "
                         "(default: due livelli sopra la skill).")
    ap.add_argument("--apply", action="store_true",
                    help="Apre la cartella della release piu' recente "
                         "(e installa con --install-dir).")
    ap.add_argument("--install-dir",
                    help="Con --apply: copia la skill nuova in "
                         "<DIR>/project-capsule (backup dei sostituiti).")
    return ap.parse_args(argv)


def current_version() -> Tuple[int, ...]:
    if VERSION_FILE.is_file():
        txt = VERSION_FILE.read_text(encoding="utf-8").strip()
        t = version_tuple(txt)
        if t:
            return t
    return (0,)


def version_tuple(text: str) -> Optional[Tuple[int, ...]]:
    m = re.fullmatch(r"v?\.?(\d+(?:\.\d+)*)", text.strip())
    if not m:
        return None
    return tuple(int(x) for x in m.group(1).split("."))


def find_releases(root: Path) -> List[Tuple[Tuple[int, ...], Path]]:
    out: List[Tuple[Tuple[int, ...], Path]] = []
    if not root.is_dir():
        return out
    for d in root.iterdir():
        if not d.is_dir():
            continue
        t = version_tuple(d.name)
        if t and (d / "project-capsule.zip").is_file():
            out.append((t, d))
    out.sort()
    return out


def open_in_file_manager(path: Path) -> bool:
    try:
        system = platform.system().lower()
        if system.startswith("win"):
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif system == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
        return True
    except OSError:
        return False


def install_into(latest_skill: Path, install_dir: Path) -> Tuple[int, int]:
    """Copia l'albero skill in <install_dir>/project-capsule con backup. """
    dest_root = install_dir / "project-capsule"
    stamp = cc.compact_stamp(cc.now_utc_iso())
    written = backed = 0
    for p in sorted(latest_skill.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts:
            continue
        rel = p.relative_to(latest_skill)
        dest = dest_root / rel
        if dest.is_file():
            if cc.sha256_file(dest) == cc.sha256_file(p):
                continue
            bk = install_dir / ".capsule-backup" / stamp / "project-capsule" / rel
            bk.parent.mkdir(parents=True, exist_ok=True)
            bk.write_bytes(dest.read_bytes())
            backed += 1
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dest)
        written += 1
    return written, backed


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    # layout del progetto: <releases_root>/v.X.Y/project-capsule/
    default_root = SKILL_ROOT.parent.parent
    root = Path(args.releases_root).resolve() if args.releases_root else default_root

    cur = current_version()
    cur_str = ".".join(map(str, cur))
    releases = find_releases(root)
    if not releases:
        print(f"[errore] nessuna release trovata in {root} "
              f"(attese cartelle v.X.Y con project-capsule.zip).", file=sys.stderr)
        return 2

    latest_t, latest_dir = releases[-1]
    latest_str = ".".join(map(str, latest_t))
    latest_zip = latest_dir / "project-capsule.zip"
    latest_gui = latest_dir / "project-capsule" / "scripts" / "capsule_gui.py"

    print(f"# Aggiornamento project-capsule")
    print()
    print(f"- Versione in esecuzione: {cur_str}")
    print(f"- Release piu' recente:   {latest_str}  (`{latest_dir}`)")
    print(f"CURRENT={cur_str}")
    print(f"LATEST={latest_str}")
    print(f"LATEST_DIR={latest_dir}")
    print(f"LATEST_ZIP={latest_zip}")
    print(f"LATEST_GUI={latest_gui if latest_gui.is_file() else ''}")

    if latest_t <= cur:
        print("\nLa skill e' gia' alla release piu' recente.")
        return 0

    print(f"\nAggiornamento disponibile: {cur_str} → {latest_str}.")
    if not args.apply:
        print("Rieseguire con --apply per aprire la cartella della release "
              "(zip pronto per Impostazioni → Capabilities); aggiungere "
              "--install-dir per le installazioni filesystem.")
        return 10

    if args.install_dir:
        inst = Path(args.install_dir).resolve()
        written, backed = install_into(latest_dir / "project-capsule", inst)
        print(f"[ok] installazione filesystem: {written} file scritti in "
              f"{inst / 'project-capsule'} ({backed} sostituiti, salvati in "
              f".capsule-backup).")
    opened = open_in_file_manager(latest_dir)
    print(f"[{'ok' if opened else 'avviso'}] cartella della release "
          f"{'aperta' if opened else 'NON apribile da qui'}: {latest_dir}")
    print("Passo finale (tuo): carica project-capsule.zip in Impostazioni → "
          "Capabilities di Cowork per aggiornare la skill installata.")
    return 10


if __name__ == "__main__":
    raise SystemExit(main())
