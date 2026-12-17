"""Librerie del progetto: istantanea e ricostruzione.

Gli ambienti virtuali Python e node_modules contengono percorsi assoluti e
binari legati al sistema: copiarli fra PC li rompe. Claude Bridge li esclude
dal sync e ne trasporta invece la DESCRIZIONE riproducibile, nella cartella
`.cbridge/deps/` del progetto (sincronizzata come ogni altro file):

  python-freeze.txt   output di `pip freeze` dell'ambiente virtuale del progetto
  env.json            versioni di Python/Node/npm, nome della cartella del venv

Sull'altro PC `cbridge deps restore` ricrea il venv e reinstalla i pacchetti
(`pip install -r`), ed esegue `npm ci` (o `npm install`) se c'e' package.json.
"""

from __future__ import annotations

import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .common import atomic_write_bytes, log, now_iso

VENV_NAMES = (".venv", "venv", "env")


def _venv_python(root: Path) -> Optional[Path]:
    for n in VENV_NAMES:
        for rel in ("Scripts/python.exe", "bin/python"):
            p = root / n / rel
            if p.exists():
                return p
    return None


def _run(cmd: List[str], cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout,
                          encoding="utf-8", errors="replace")


def _version(cmd: List[str]) -> str:
    exe = shutil.which(cmd[0])
    if not exe:
        return ""
    try:
        r = subprocess.run([exe] + cmd[1:], capture_output=True, text=True, timeout=30)
        return (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr) else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def snapshot(root: Path) -> Dict[str, Any]:
    out_dir = root / ".cbridge" / "deps"
    info: Dict[str, Any] = {"generated": now_iso(), "os": platform.platform(),
                            "python": None, "node": _version(["node", "--version"]),
                            "npm": _version(["npm", "--version"]), "venv": None}
    vpy = _venv_python(root)
    written = []
    if vpy is not None:
        r = _run([str(vpy), "-m", "pip", "freeze", "--exclude-editable"], root)
        if r.returncode == 0:
            data = r.stdout.replace("\r\n", "\n").encode("utf-8")
            target = out_dir / "python-freeze.txt"
            if not target.exists() or target.read_bytes() != data:
                atomic_write_bytes(target, data)
            written.append(str(target))
        else:
            log(f"pip freeze fallito: {r.stderr.strip()[:300]}", "WARN")
        ver = _run([str(vpy), "--version"], root)
        info["python"] = (ver.stdout or ver.stderr).strip()
        info["venv"] = vpy.relative_to(root).parts[0]
    env_path = out_dir / "env.json"
    old = {}
    if env_path.exists():
        try:
            old = json.loads(env_path.read_text(encoding="utf-8"))
        except ValueError:
            old = {}
    # riscrive solo se cambia qualcosa oltre la data, per non creare modifiche fittizie
    if {k: v for k, v in old.items() if k != "generated"} != \
            {k: v for k, v in info.items() if k != "generated"}:
        atomic_write_bytes(env_path, (json.dumps(info, indent=2) + "\n").encode("utf-8"))
        written.append(str(env_path))
    return {"info": info, "written": written}


def restore_plan(root: Path) -> List[List[str]]:
    deps = root / ".cbridge" / "deps"
    plan: List[List[str]] = []
    env = {}
    if (deps / "env.json").exists():
        try:
            env = json.loads((deps / "env.json").read_text(encoding="utf-8"))
        except ValueError:
            env = {}
    freeze = deps / "python-freeze.txt"
    req = root / "requirements.txt"
    venv = env.get("venv") or ".venv"
    if freeze.exists() or req.exists():
        vpy = _venv_python(root)
        if vpy is None:
            plan.append([sys.executable, "-m", "venv", venv])
            vpy = root / venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        src = freeze if freeze.exists() else req
        plan.append([str(vpy), "-m", "pip", "install", "-r", str(src)])
    if (root / "package.json").exists():
        npm = shutil.which("npm") or "npm"
        if (root / "package-lock.json").exists():
            plan.append([npm, "ci"])
        else:
            plan.append([npm, "install"])
    return plan


def restore(root: Path, apply: bool) -> int:
    plan = restore_plan(root)
    if not plan:
        print("Nessuna libreria da ricostruire (manca .cbridge/deps/, requirements.txt e "
              "package.json).")
        return 0
    print(f"Ricostruzione delle librerie in {root}:")
    for cmd in plan:
        print("  " + " ".join(f'"{c}"' if " " in c else c for c in cmd))
    if not apply:
        print("\nProva a secco: rieseguire con --apply per installare.")
        return 0
    for cmd in plan:
        print(f"> {' '.join(cmd)}")
        r = subprocess.run(cmd, cwd=str(root))
        if r.returncode != 0:
            print(f"[errore] comando terminato con codice {r.returncode}")
            return r.returncode
    print("Librerie ricostruite.")
    return 0
