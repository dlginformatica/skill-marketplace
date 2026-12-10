"""Read-only Giano context for MHC-C. Presence/proposals belong to the external bridge.
Based on the public Giano filesystem protocol. No lifecycle or proposal writer.
"""
from pathlib import Path
import json
import re

MARKER = "<!-- giano-istruzioni-tracciato "
UUID_RE = re.compile(r"^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$", re.IGNORECASE)

def inside(root: Path, relative: str) -> Path:
    path = root / relative
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"Path leaves the selected project: {relative}")
    return path


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Incomplete/invalid record: {path.name}:{line_number}; retry after Giano finishes writing") from exc
        if not isinstance(row, dict):
            raise ValueError(f"Unexpected record: {path.name}:{line_number}")
        rows.append(row)
    return rows


def root_path(root: Path) -> Path:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Select a project folder, not a document")
    return root


def status(root: Path) -> dict:
    root = root_path(root)
    instructions = inside(root, "istruzioni.md")
    text = instructions.read_text(encoding="utf-8-sig") if instructions.exists() else ""
    # A register directory alone could be the old MHC register. Do not confuse them.
    initialized = MARKER in text
    sessions_dir = inside(root, "registro/sessioni")
    sessions = []
    if initialized and sessions_dir.exists():
        for path in sorted(sessions_dir.glob("*.jsonl")):
            inside(root, str(path.relative_to(root)))
            rows = read_rows(path)
            opening = next((row for row in rows if row.get("evento") == "apertura"), None)
            if opening is None:
                continue
            if opening.get("sid") != path.stem:
                raise ValueError(f"Session identity mismatch: {path.name}")
            closing = next((row for row in rows if row.get("evento") == "chiusura"), None)
            sessions.append({"sid": path.stem, "closed": closing is not None,
                             "records": rows, "file": str(path)})
    open_sessions = [session["sid"] for session in sessions if not session["closed"]]
    outcomes = read_rows(inside(root, "registro/esiti-proposte.jsonl")) if initialized else []
    proposals_dir = inside(root, "proposte")
    names = sorted(path.name for path in proposals_dir.glob("*.md")) if initialized and proposals_dir.exists() else []
    return {"root": str(root), "giano_tracing_initialized": initialized,
            "open_sessions_on_disk": open_sessions,
            "active_session": open_sessions[0] if len(open_sessions) == 1 else None,
            "ambiguous_sessions": len(open_sessions) > 1,
            "sessions": sessions[-5:], "proposal_files": names,
            "outcomes": outcomes,
            "note": "On-disk observations only; an open record does not prove Giano is currently running. No notary verification performed."}


def one_line(value: str, field: str) -> str:
    if not value.strip() or any(char in value for char in ("\r", "\n", "\0")):
        raise ValueError(f"{field} must be a non-empty single line")
    return value.strip()
