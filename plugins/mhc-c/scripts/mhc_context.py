"""MHC-C local context and capture. Giano owns every lifecycle/registry action.

Python 3.10+, bundled PyYAML (MIT); no pip, MCP client or network required.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).parent / "vendor"))
import yaml
import giano_reader as bridge

SKILLS = ("mhc-note", "mhc-trace", "mhc-modlog", "mhc-pdl", "mhc-output", "mhc-place", "mhc-status", "mhc-onboard")
FOLDERS = {"note": "notes", "trace": "traces", "modlog": "modlogs", "pdl": "pdl", "output": "drafts", "place": "notes"}
DEFAULTS = {
    "note": ["topic", "content", "references"],
    "trace": ["insights", "conceptual_map", "formulations", "open_questions", "context_forward", "warnings"],
    "modlog": ["decision", "rationale", "files_touched", "references"],
    "pdl": ["goal", "audience", "constraints", "draft_outline"],
    "output": ["type", "references", "metadata"],
    "place": ["content", "rationale", "references"],
}
RESERVED = {"registro", "proposte", ".git", ".mhc-config.json", "session_topology.yaml", "istruzioni.md", "giornale.md", "state.md", "_org"}


class UniqueLoader(yaml.SafeLoader):
    pass


def mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str) or key in result:
            raise ValueError("YAML keys must be unique strings")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)


def frontmatter(path):
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8-sig")
    if len(text) > 1_000_000:
        raise ValueError("Metadata file exceeds 1 MB")
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError(f"Missing YAML frontmatter: {path.name}")
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise ValueError(f"Unclosed frontmatter: {path.name}")
    source = "\n".join(lines[1:end])
    if any(isinstance(token, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken)) for token in yaml.scan(source)):
        raise ValueError("YAML aliases/anchors are not supported in project metadata")
    data = yaml.load(source, Loader=UniqueLoader)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a mapping")
    return data


def project_mode(root):
    root = bridge.root_path(root)
    adapt_file = bridge.inside(root, "adapt.md")
    adapt = (frontmatter(adapt_file) if adapt_file.exists() and
             adapt_file.read_text(encoding="utf-8-sig").startswith("---") else {})
    instructions = bridge.inside(root, "istruzioni.md")
    marker = instructions.exists() and bridge.MARKER in instructions.read_text(encoding="utf-8-sig")
    backend = adapt.get("tracing_backend")
    if backend == "giano":
        return root, adapt, "giano"
    if marker and backend is None:
        return root, adapt, "giano"
    if marker:
        raise ValueError("Giano instructions conflict with the explicitly selected tracing_backend; resolve the conflict before using MHC-C")
    if backend not in (None, "standalone", "mhc-h"):
        raise ValueError("Unknown tracing_backend; no automatic fallback")
    return root, adapt, "standalone"


def artifact_path(root, relative):
    if not isinstance(relative, str) or not relative.strip():
        raise ValueError("An explicit relative artifact path is required")
    rel = Path(relative)
    if rel.is_absolute() or rel.drive or any(p.lower() in RESERVED or p in ("..", ".") or ":" in p for p in rel.parts):
        raise ValueError("Reserved or unsafe artifact path")
    path = bridge.inside(root, relative)
    # Resolving inside the root alone is not enough: a junction may point into registro.
    physical = path.resolve().relative_to(root)
    if any(p.lower() in RESERVED for p in physical.parts):
        raise ValueError("Artifact resolves into a reserved area")
    return path


def context(root, skill="mhc-status", assistant="codex", thread=None):
    if skill not in SKILLS or assistant not in ("codex", "claude", "cowork", "chatgpt"):
        raise ValueError("Unsupported skill or assistant")
    root, adapt, mode = project_mode(root)
    if mode == "standalone":
        return {"mode": mode, "protocol": f"references/standalone/{skill}.md", "giano_active": False}
    routing = adapt.get("skills", {})
    if not isinstance(routing, dict):
        raise ValueError("skills must be a mapping")
    enabled = routing.get(skill, "enabled")
    if enabled not in ("enabled", "disabled", "redirected"):
        raise ValueError("Invalid skill routing")
    kind = skill.removeprefix("mhc-")
    folder_key = FOLDERS.get(kind)
    folder = None
    fields = None
    if folder_key:
        types = adapt.get("artifact_types", {})
        if types.get(folder_key) == "absent":
            enabled = "disabled"
        folder = adapt.get("folders", {}).get(folder_key, folder_key)
        if kind == "output":
            folder = adapt.get("primary_output_location", folder)
        if enabled == "redirected":
            folder = adapt.get("routing_rules", {}).get(skill)
            if not isinstance(folder, str):
                raise ValueError("Redirected skill needs routing_rules.<skill>: relative/path")
        artifact_path(root, folder)
        fields = adapt.get("content_schemas", {}).get(kind, {}).get("fields", DEFAULTS[kind])
        if not isinstance(fields, list) or not fields or not all(isinstance(f, str) and f.strip() for f in fields) or len(set(fields)) != len(fields):
            raise ValueError("content_schemas fields must be distinct non-empty strings")
    snapshot = bridge.status(root)
    sid = snapshot["active_session"]
    presences = []
    for name in snapshot["proposal_files"]:
        # Giano's proposal protocol is a simple line header, not general YAML.
        # A colon in the title is legal and must not break the connection check.
        raw = bridge.inside(root, "proposte/" + name).read_text(encoding="utf-8-sig").splitlines()
        data = {}
        if not raw or raw[0] != "---" or "---" not in raw[1:]:
            continue
        for line in raw[1:raw.index("---", 1)]:
            key, sep, value = line.partition(":")
            if sep and key in ("tipo", "seduta", "proponente", "conversazione_codex"):
                if key in data:
                    raise ValueError(f"Ambiguous presence header: {name}")
                data[key] = value.strip()
        if data.get("tipo") == "presenza" and data.get("seduta") == sid and sid:
            presences.append(data)
    identities = {p.get("proponente") for p in presences}
    thread = thread or os.environ.get("CODEX_THREAD_ID")
    linked = bool(presences) and identities == {"assistente-" + assistant}
    if assistant == "codex":
        ids = {p.get("conversazione_codex") for p in presences}
        linked = linked and bool(thread and bridge.UUID_RE.fullmatch(thread)) and ids == {thread.lower()}
    reason = ("skill-disabled" if enabled == "disabled" else
              "not-initialized" if not snapshot["giano_tracing_initialized"] else
              "ambiguous-session" if snapshot["ambiguous_sessions"] else
              "no-open-session" if not sid else
              "presence-not-bound" if not linked else None)
    return {"mode": mode, "root": str(root), "project": adapt.get("project_name", root.name),
            "skill": skill, "folder": folder, "fields": fields, "session_id": sid,
            "assistant": assistant, "ready": reason is None, "blocked_reason": reason,
            "giano_active": reason is None, "snapshot": snapshot,
            "note": "Local declared binding only. No proof of a live process, capture success, human ratification or remote witnessing."}


def capture(root, request, assistant="codex", thread=None):
    kind = request.get("type")
    if kind not in FOLDERS:
        raise ValueError("Unsupported capture type")
    ctx = context(root, "mhc-" + kind, assistant, thread)
    if ctx["mode"] != "giano" or not ctx["ready"]:
        raise ValueError(f"Capture unavailable: {ctx.get('blocked_reason', ctx['mode'])}")
    root = bridge.root_path(root)
    name = request.get("filename", "")
    if Path(name).name != name or not name.endswith(".md"):
        raise ValueError("filename must be a single Markdown filename; use a provenance sidecar for native outputs")
    target = artifact_path(root, str(Path(ctx["folder"]) / name))
    content = request.get("content")
    if not isinstance(content, dict) or set(content) != set(ctx["fields"]):
        raise ValueError("Content keys must match the active content_schema exactly")
    if not all(isinstance(v, (str, list, dict)) for v in content.values()):
        raise ValueError("Content fields must contain text, a list or an object")
    approval = request.get("editorial_approval")
    if approval is not None and (not isinstance(approval, dict) or not approval.get("evidence")):
        raise ValueError("Editorial approval requires a specific user statement reference")
    metadata = {"artifact_type": kind, "title": bridge.one_line(request.get("title", ""), "title"),
                "project": ctx["project"], "created": datetime.now(timezone.utc).isoformat(),
                "session_id": ctx["session_id"], "tracing_backend": "giano",
                "inputs": request.get("inputs", []), "source_sessions": request.get("source_sessions", []),
                "validation": "approved" if approval else "pending_review",
                "editorial_approval": approval, "giano_act": "not_submitted"}
    body = "\n".join(f"## {field}\n\n{value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)}\n" for field, value in content.items())
    text = "---\n" + yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False) + "---\n\n" + body
    target.parent.mkdir(parents=True, exist_ok=True)
    artifact_path(root, str(target.relative_to(root)))
    fd, temporary = tempfile.mkstemp(prefix=".mhc-draft-", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, target)  # complete publication, no overwrite
    finally:
        Path(temporary).unlink(missing_ok=True)
    return {"file": str(target), "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "validation": metadata["validation"], "accepted_by_giano": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--assistant", choices=("codex", "claude", "cowork", "chatgpt"), default="codex")
    parser.add_argument("--codex-thread")
    commands = parser.add_subparsers(dest="command", required=True)
    read = commands.add_parser("context")
    read.add_argument("--skill", choices=SKILLS, default="mhc-status")
    write = commands.add_parser("capture")
    write.add_argument("--request", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "context":
            result = context(args.root, args.skill, args.assistant, args.codex_thread)
        else:
            result = capture(args.root, json.loads(args.request.read_text(encoding="utf-8-sig")), args.assistant, args.codex_thread)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError, AttributeError, yaml.YAMLError) as exc:
        print(json.dumps({"error": str(exc), "written": False}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
