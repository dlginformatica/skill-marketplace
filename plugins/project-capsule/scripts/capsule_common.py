# -*- coding: utf-8 -*-
"""
capsule_common.py — Funzioni condivise per la skill project-capsule — v. file VERSION.

Solo libreria standard Python (>=3.8). Nessuna dipendenza esterna, cosi'
gli script girano identici su Windows, Linux/WSL2 e macOS, in Cowork o altrove.

Sezioni:
    - Costanti e utilita' di percorso
    - Hashing SHA-256
    - Probe dell'ambiente software (runtime, compilatori, librerie)
    - Rilevamento encoding / line ending (campionato, non lettura integrale)
    - Scansione filesystem
    - Validazione strutturale del manifest (schemi 1.0, 2.0 e 2.1)
    - Serializzazione JSON deterministica
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

SCHEMA_ID = "project-capsule/2.1"
CAPSULE_VERSION = "2.1"
SUPPORTED_SCHEMAS = {"project-capsule/1.0", "project-capsule/2.0",
                     "project-capsule/2.1"}

# Dimensione del campione letto per rilevare encoding e line ending.
SAMPLE_BYTES = 1 << 20  # 1 MiB

# Nomi canonici dei file di governo riconosciuti automaticamente in cattura.
GOVERNANCE_FILENAMES = [
    "CLAUDE.md",
    "BRIEF.md",
    "PLAN.md",
    "STATUS.md",
    "CHANGELOG.md",
    "MANIFEST.md",
    "REVIEW.md",
    "DIFF.md",
    "README.md",
    "ENVIRONMENT.md",
]

# Cartelle escluse di default dalla scansione della conoscenza (rumore tecnico).
DEFAULT_EXCLUDES = {
    ".git", ".hg", ".svn", "__pycache__", ".mypy_cache", ".pytest_cache",
    "node_modules", ".venv", "venv", "env", ".idea", ".vscode", "dist",
    "build", ".cache", ".DS_Store", ".project-capsule-work", ".capsule-backup",
}

# Estensioni considerate "binarie" (non si tenta il rilevamento line ending).
BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".ico", ".webp",
    ".pdf", ".zip", ".gz", ".tar", ".7z", ".rar", ".xlsx", ".xls", ".docx",
    ".doc", ".pptx", ".ppt", ".mp3", ".mp4", ".mov", ".avi", ".wav", ".flac",
    ".woff", ".woff2", ".ttf", ".otf", ".so", ".dll", ".dylib", ".exe", ".bin",
    ".blend", ".psd", ".ai", ".sketch", ".skill",
}

# Ruoli riconosciuti per i file dell'inventario.
FILE_ROLES = ("governance", "code", "document", "data", "binary", "other")

# Tipi di componente incorporabile: pacchetti skill, allegati di sessione,
# documenti esterni alla radice, strumenti/script locali e (v2.3) la
# conversazione integrale del progetto (trascrizione + elementi strutturati).
COMPONENT_TYPES = ("skill", "attachment", "document", "tool", "conversation")


# --------------------------------------------------------------------------- #
# Tempo
# --------------------------------------------------------------------------- #
def now_utc_iso() -> str:
    """Timestamp UTC ISO-8601 con suffisso Z, secondi interi."""
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def now_local_iso() -> str:
    """Timestamp locale ISO-8601 con offset, secondi interi."""
    return _dt.datetime.now().astimezone().replace(microsecond=0).isoformat()


def compact_stamp(utc_iso: str) -> str:
    """Da '2026-06-09T12:34:56Z' a '20260609T123456Z' per i nomi file."""
    return utc_iso.replace(":", "").replace("-", "")


# --------------------------------------------------------------------------- #
# Hashing
# --------------------------------------------------------------------------- #
def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    """SHA-256 esadecimale di un file, letto a blocchi da 1 MiB."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    """SHA-256 esadecimale di una sequenza di byte."""
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    """SHA-256 esadecimale di una stringa codificata UTF-8."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------- #
# Encoding / line ending — su campione, mai lettura integrale
# --------------------------------------------------------------------------- #
def _read_sample(path: Path) -> Optional[bytes]:
    try:
        with path.open("rb") as fh:
            return fh.read(SAMPLE_BYTES)
    except OSError:
        return None


def detect_encoding_sample(sample: Optional[bytes]) -> str:
    """
    Rilevamento essenziale dell'encoding via BOM e decodifica del campione.
    Niente librerie esterne: si privilegia robustezza e determinismo.
    Il giudizio vale per il campione (primo MiB), sufficiente in pratica.
    """
    if sample is None:
        return "unknown"
    if sample.startswith(b"\xef\xbb\xbf"):
        return "UTF-8-BOM"
    if sample.startswith(b"\xff\xfe") or sample.startswith(b"\xfe\xff"):
        return "UTF-16"
    try:
        sample.decode("utf-8")
        return "UTF-8"
    except UnicodeDecodeError:
        return "non-UTF-8"


def detect_line_ending_sample(sample: Optional[bytes]) -> str:
    """Ritorna 'CRLF', 'LF', 'CR', 'mixed', 'none' o 'n/a' sul campione."""
    if sample is None or not sample:
        return "n/a"
    crlf = sample.count(b"\r\n")
    cr = sample.count(b"\r") - crlf
    lf = sample.count(b"\n") - crlf
    present = [name for name, n in (("CRLF", crlf), ("LF", lf), ("CR", cr)) if n > 0]
    if not present:
        return "none"
    if len(present) == 1:
        return present[0]
    return "mixed"


def detect_text_props(path: Path, is_binary: bool) -> Tuple[str, str]:
    """Ritorna (encoding, line_ending) leggendo un solo campione dal disco."""
    if is_binary:
        return "binary", "n/a"
    sample = _read_sample(path)
    return detect_encoding_sample(sample), detect_line_ending_sample(sample)


# --------------------------------------------------------------------------- #
# Probe ambiente software
# --------------------------------------------------------------------------- #
def _run(cmd: List[str], timeout: int = 8) -> Optional[str]:
    """Esegue un comando e ritorna stdout+stderr come stringa, o None se assente/fallito."""
    exe = cmd[0]
    if shutil.which(exe) is None:
        return None
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return None
    out = (proc.stdout or "") + (proc.stderr or "")
    out = out.strip()
    return out or None


def _first_line(text: Optional[str]) -> Optional[str]:
    if not text:
        return None
    return text.splitlines()[0].strip()


def probe_runtimes() -> Dict[str, Any]:
    """Rileva interpreti/runtime comuni con la rispettiva versione."""
    runtimes: Dict[str, Any] = {}
    runtimes["python"] = {
        "version": platform.python_version(),
        "implementation": platform.python_implementation(),
        "executable": sys.executable,
    }
    probes: List[Tuple[str, List[str]]] = [
        ("node", ["node", "--version"]),
        ("deno", ["deno", "--version"]),
        ("bun", ["bun", "--version"]),
        ("java", ["java", "-version"]),
        ("ruby", ["ruby", "--version"]),
        ("php", ["php", "--version"]),
        ("perl", ["perl", "--version"]),
        ("rscript", ["Rscript", "--version"]),
        ("dotnet", ["dotnet", "--version"]),
        ("go", ["go", "version"]),
        ("rustc", ["rustc", "--version"]),
    ]
    for key, cmd in probes:
        line = _first_line(_run(cmd))
        if line:
            runtimes[key] = {"version": line}
    return runtimes


def probe_compilers() -> List[Dict[str, str]]:
    """Rileva compilatori/toolchain comuni."""
    out: List[Dict[str, str]] = []
    probes: List[Tuple[str, List[str]]] = [
        ("gcc", ["gcc", "--version"]),
        ("g++", ["g++", "--version"]),
        ("clang", ["clang", "--version"]),
        ("cl", ["cl"]),  # MSVC
        ("javac", ["javac", "-version"]),
        ("go", ["go", "version"]),
        ("rustc", ["rustc", "--version"]),
        ("tsc", ["tsc", "--version"]),
        ("make", ["make", "--version"]),
        ("cmake", ["cmake", "--version"]),
        ("nvcc", ["nvcc", "--version"]),
    ]
    for name, cmd in probes:
        line = _first_line(_run(cmd))
        if line:
            out.append({"name": name, "version": line})
    return out


def probe_python_libraries(limit: int = 400) -> List[Dict[str, str]]:
    """Elenca i pacchetti Python installati (nome+versione) via importlib.metadata."""
    libs: List[Dict[str, str]] = []
    try:
        import importlib.metadata as md
    except ImportError:  # pragma: no cover
        return libs
    seen = set()
    for dist in md.distributions():
        try:
            name = dist.metadata["Name"]
            version = dist.version
        except Exception:
            continue
        if not name or name.lower() in seen:
            continue
        seen.add(name.lower())
        libs.append({"name": name, "version": version, "manager": "pip"})
        if len(libs) >= limit:
            break
    libs.sort(key=lambda d: d["name"].lower())
    return libs


def probe_node_globals() -> List[Dict[str, str]]:
    """Elenca i pacchetti npm globali, se npm e' presente."""
    out: List[Dict[str, str]] = []
    raw = _run(["npm", "ls", "-g", "--depth=0", "--json"], timeout=15)
    if not raw:
        return out
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return out
    deps = data.get("dependencies", {}) or {}
    for name, info in sorted(deps.items()):
        version = info.get("version", "") if isinstance(info, dict) else ""
        out.append({"name": name, "version": version, "manager": "npm-global"})
    return out


def probe_os() -> Dict[str, str]:
    """Informazioni su sistema operativo e host."""
    return {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "node": platform.node(),
        "locale_pref": os.environ.get("LANG") or os.environ.get("LC_ALL") or "unset",
    }


def probe_environment(include_python_libs: bool = True,
                      include_node_globals: bool = True) -> Dict[str, Any]:
    """Aggrega l'intero probe deterministico dell'ambiente locale."""
    env: Dict[str, Any] = {
        "probed_utc": now_utc_iso(),
        "os": probe_os(),
        "runtimes": probe_runtimes(),
        "compilers": probe_compilers(),
        "libraries": [],
    }
    if include_python_libs:
        env["libraries"].extend(probe_python_libraries())
    if include_node_globals:
        env["libraries"].extend(probe_node_globals())
    return env


# --------------------------------------------------------------------------- #
# Scansione filesystem
# --------------------------------------------------------------------------- #
def iter_files(root: Path, excludes: Optional[Iterable[str]] = None) -> Iterable[Path]:
    """Itera i file sotto root saltando le cartelle escluse (per nome)."""
    excl = set(DEFAULT_EXCLUDES)
    if excludes:
        excl |= set(excludes)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in excl]
        for name in filenames:
            p = Path(dirpath) / name
            yield p


def relposix(path: Path, root: Path) -> str:
    """Percorso relativo a root in forma POSIX (portabile fra OS)."""
    return path.relative_to(root).as_posix()


def check_writable(path: Path, create: bool = True) -> bool:
    """
    Verifica scrivibilita' effettiva creando un file sonda.

    La scrittura e' la prova decisiva: se riesce, la cartella e' scrivibile.
    La rimozione della sonda e' best-effort, perche' alcuni filesystem montati
    (es. cartelle Windows esposte in sandbox) permettono la scrittura ma non la
    cancellazione senza un permesso separato. Un fallimento di unlink NON deve
    far risultare la cartella come non scrivibile.

    Con create=False (usato dal dry-run, che non deve scrivere nulla) la
    destinazione NON viene creata: la sonda viene fatta nel primo antenato
    esistente della destinazione.
    """
    base = path
    if create:
        try:
            base.mkdir(parents=True, exist_ok=True)
        except OSError:
            return False
    else:
        while not base.exists():
            parent = base.parent
            if parent == base:
                return False
            base = parent
        if not base.is_dir():
            return False
    probe = base / f".project-capsule-write-test-{os.getpid()}-{_dt.datetime.now().strftime('%H%M%S%f')}"
    try:
        probe.write_text("ok", encoding="utf-8")
    except OSError:
        return False
    try:
        probe.unlink()
    except OSError:
        pass
    return True


# --------------------------------------------------------------------------- #
# Validazione strutturale del manifest
# --------------------------------------------------------------------------- #
def validate_manifest(manifest: Any) -> List[str]:
    """
    Verifica che il manifest abbia la struttura minima per un ripristino
    sicuro. Copre gli schemi 1.0, 2.0 e 2.1. Ritorna l'elenco degli errori
    (vuoto = valido). Non solleva eccezioni.
    """
    errors: List[str] = []
    if not isinstance(manifest, dict):
        return ["il manifest non e' un oggetto JSON"]

    schema = manifest.get("schema")
    if schema not in SUPPORTED_SCHEMAS:
        errors.append(f"schema non supportato: {schema!r} "
                      f"(supportati: {sorted(SUPPORTED_SCHEMAS)})")

    src = manifest.get("source")
    if not isinstance(src, dict) or not src.get("project_name"):
        errors.append("source.project_name mancante")

    kn = manifest.get("knowledge")
    if not isinstance(kn, dict):
        errors.append("blocco knowledge mancante")
        return errors

    files = kn.get("files")
    if not isinstance(files, list):
        errors.append("knowledge.files mancante o non lista")
        return errors

    for i, entry in enumerate(files):
        if not isinstance(entry, dict):
            errors.append(f"knowledge.files[{i}] non e' un oggetto")
            continue
        path = entry.get("path")
        sha = entry.get("sha256")
        if not path or not isinstance(path, str):
            errors.append(f"knowledge.files[{i}].path mancante")
        elif path.startswith("/") or ".." in Path(path).parts or ":" in path.split("/")[0]:
            errors.append(f"knowledge.files[{i}].path non sicuro: {path!r}")
        if not sha or not isinstance(sha, str) or len(sha) != 64:
            errors.append(f"knowledge.files[{i}].sha256 mancante o malformato")

    declared = kn.get("file_count")
    if isinstance(declared, int) and declared != len(files):
        errors.append(f"file_count dichiarato {declared} ma knowledge.files ne contiene {len(files)}")

    comps = manifest.get("components")
    if comps is not None:
        if not isinstance(comps, list):
            errors.append("components: deve essere una lista")
        else:
            for i, comp in enumerate(comps):
                if not isinstance(comp, dict):
                    errors.append(f"components[{i}] non e' un oggetto")
                    continue
                if comp.get("type") not in COMPONENT_TYPES:
                    errors.append(f"components[{i}].type sconosciuto: {comp.get('type')!r}")
                if not comp.get("name") or not isinstance(comp.get("name"), str):
                    errors.append(f"components[{i}].name mancante")
                for j, cf in enumerate(comp.get("files") or []):
                    if not isinstance(cf, dict):
                        errors.append(f"components[{i}].files[{j}] non e' un oggetto")
                        continue
                    pathc = cf.get("path")
                    shac = cf.get("sha256")
                    if not pathc or not isinstance(pathc, str) or \
                       pathc.startswith("/") or ".." in Path(pathc).parts or \
                       ":" in pathc.split("/")[0]:
                        errors.append(f"components[{i}].files[{j}].path non sicuro: {pathc!r}")
                    if not shac or not isinstance(shac, str) or len(shac) != 64:
                        errors.append(f"components[{i}].files[{j}].sha256 mancante o malformato")

    return errors


# --------------------------------------------------------------------------- #
# JSON deterministico
# --------------------------------------------------------------------------- #
def dump_json(obj: Any, path: Path) -> None:
    """Serializza JSON con chiavi ordinate, UTF-8 senza BOM, newline finale."""
    text = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=False)
    path.write_text(text + "\n", encoding="utf-8")


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))
