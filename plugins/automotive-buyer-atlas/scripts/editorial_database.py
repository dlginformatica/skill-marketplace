#!/usr/bin/env python3
"""Nucleo deterministico del database editoriale Automotive Buyer Atlas."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

MARKER_RE = re.compile(r"^\s*<!--\s*atlas:id=([a-z0-9][a-z0-9._-]*)\s*-->\s*$", re.I)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
REF_RE = re.compile(r"\{\{ref:([a-z0-9][a-z0-9._-]*):(number|title|page|full)\}\}", re.I)
INDEX_RE = re.compile(r"\{\{index:([a-z0-9][a-z0-9._-]*)\}\}", re.I)
HARDCODED_RE = re.compile(
    r"\b(?:capitol[oi]|paragraf[oi]|sezion[ei]|tabell[ae]|figur[ae]|appendic[ei]|pagin[ae]|pag\.)\s+"
    r"(?:\d+(?:\.\d+)*|[A-Z])\b",
    re.I,
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def ensure_publication_columns(conn: sqlite3.Connection) -> None:
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(publications)")}
    migrations = {
        "publication_type": "ALTER TABLE publications ADD COLUMN publication_type TEXT NOT NULL DEFAULT 'Buyer Atlas'",
        "volume_title": "ALTER TABLE publications ADD COLUMN volume_title TEXT",
        "revision_label": "ALTER TABLE publications ADD COLUMN revision_label TEXT NOT NULL DEFAULT 'Rev.'",
    }
    for name, statement in migrations.items():
        if name not in columns:
            conn.execute(statement)


def initialize(db_path: Path, schema_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with connect(db_path) as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        ensure_publication_columns(conn)


@dataclass
class ParsedNode:
    id: str
    parent_id: str | None
    kind: str
    title: str
    body: str
    ordinal: int
    depth: int
    source_path: str
    start_line: int
    end_line: int

    @property
    def digest(self) -> str:
        return sha256_text(f"{self.kind}\n{self.title}\n{self.body}")


def _kind_for_block(first_line: str) -> tuple[str, str, int]:
    heading = HEADING_RE.match(first_line)
    if heading:
        depth = len(heading.group(1))
        kind = {1: "chapter", 2: "section", 3: "subsection"}.get(depth, "subsection")
        return kind, heading.group(2).strip(), depth
    stripped = first_line.lstrip()
    if stripped.startswith("|"):
        return "table", "", 0
    if stripped.startswith("!["):
        return "figure", "", 0
    return "paragraph", "", 0


def parse_marked_markdown(path: Path) -> list[ParsedNode]:
    lines = path.read_text(encoding="utf-8").splitlines()
    markers: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        match = MARKER_RE.match(line)
        if match:
            markers.append((index, match.group(1).lower()))
    if not markers:
        raise ValueError(f"{path}: nessun marker atlas:id")
    if len({item[1] for item in markers}) != len(markers):
        raise ValueError(f"{path}: ID marker duplicati")

    nodes: list[ParsedNode] = []
    heading_stack: dict[int, str] = {}
    ordinals: defaultdict[str | None, int] = defaultdict(int)
    for marker_index, (line_index, node_id) in enumerate(markers):
        end_index = markers[marker_index + 1][0] if marker_index + 1 < len(markers) else len(lines)
        block_lines = lines[line_index + 1 : end_index]
        while block_lines and not block_lines[0].strip():
            block_lines.pop(0)
        while block_lines and not block_lines[-1].strip():
            block_lines.pop()
        if not block_lines:
            raise ValueError(f"{path}:{line_index + 1}: marker senza contenuto {node_id}")
        kind, title, depth = _kind_for_block(block_lines[0])
        if kind in {"chapter", "section", "subsection"}:
            parent_id = next((heading_stack[level] for level in range(depth - 1, 0, -1) if level in heading_stack), None)
            heading_stack = {level: value for level, value in heading_stack.items() if level < depth}
            heading_stack[depth] = node_id
            body = "\n".join(block_lines[1:]).strip()
        else:
            parent_id = next((heading_stack[level] for level in sorted(heading_stack, reverse=True)), None)
            body = "\n".join(block_lines).strip()
            depth = max(heading_stack, default=0) + 1
        ordinals[parent_id] += 1
        nodes.append(ParsedNode(node_id, parent_id, kind, title, body, ordinals[parent_id], depth, str(path), line_index + 1, end_index))
    return nodes


def sync_publication(
    db_path: Path,
    publication_id: str,
    title: str,
    output_mode: str,
    sources: Iterable[Path],
    index_terms_path: Path | None = None,
    publication_type: str = "Buyer Atlas",
    volume_title: str | None = None,
    revision_label: str = "Rev.",
) -> dict:
    parsed: list[ParsedNode] = []
    for source in sources:
        parsed.extend(parse_marked_markdown(source))
    ids = [node.id for node in parsed]
    if len(ids) != len(set(ids)):
        raise ValueError("ID duplicati fra i file sorgente")
    now = utc_now()
    with connect(db_path) as conn:
        ensure_publication_columns(conn)
        existing = conn.execute("SELECT revision FROM publications WHERE id=?", (publication_id,)).fetchone()
        revision = (existing["revision"] if existing else 0) + 1
        conn.execute(
            "INSERT INTO publications(id,title,output_mode,publication_type,volume_title,revision_label,revision,updated_at) VALUES(?,?,?,?,?,?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET title=excluded.title, output_mode=excluded.output_mode, publication_type=excluded.publication_type, volume_title=excluded.volume_title, revision_label=excluded.revision_label, revision=excluded.revision, updated_at=excluded.updated_at",
            (publication_id, title, output_mode, publication_type, volume_title, revision_label, revision, now),
        )
        if ids:
            placeholders = ",".join("?" for _ in ids)
            conn.execute(
                f"UPDATE nodes SET status='archived', revision=revision+1, updated_at=? WHERE publication_id=? AND status='active' AND id NOT IN ({placeholders})",
                (now, publication_id, *ids),
            )
        conn.execute("UPDATE nodes SET ordinal=ordinal+1000000 WHERE publication_id=? AND status='active'", (publication_id,))
        conn.execute("DELETE FROM cross_references WHERE publication_id=?", (publication_id,))
        conn.execute("DELETE FROM index_occurrences WHERE node_id IN (SELECT id FROM nodes WHERE publication_id=?)", (publication_id,))
        for node in parsed:
            conn.execute(
                "INSERT INTO nodes(id,publication_id,parent_id,kind,title,body,ordinal,depth,status,source_path,source_start_line,source_end_line,content_sha256,revision,updated_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET parent_id=excluded.parent_id,kind=excluded.kind,title=excluded.title,body=excluded.body,ordinal=excluded.ordinal,depth=excluded.depth,status='active',source_path=excluded.source_path,source_start_line=excluded.source_start_line,source_end_line=excluded.source_end_line,content_sha256=excluded.content_sha256,revision=nodes.revision+1,updated_at=excluded.updated_at",
                (node.id, publication_id, node.parent_id, node.kind, node.title, node.body, node.ordinal, node.depth, "active", node.source_path, node.start_line, node.end_line, node.digest, 1, now),
            )
        node_ids = set(ids)
        for node in parsed:
            for target, mode in REF_RE.findall(node.body):
                target = target.lower()
                if target not in node_ids:
                    raise ValueError(f"Riferimento orfano {node.id} → {target}")
                token = f"{{{{ref:{target}:{mode.lower()}}}}}"
                conn.execute(
                    "INSERT INTO cross_references(publication_id,source_node_id,target_node_id,display_mode,raw_token) VALUES(?,?,?,?,?)",
                    (publication_id, node.id, target, mode.lower(), token),
                )
        if index_terms_path:
            payload = json.loads(index_terms_path.read_text(encoding="utf-8"))
            conn.execute("DELETE FROM index_aliases WHERE term_id IN (SELECT id FROM index_terms WHERE publication_id=?)", (publication_id,))
            conn.execute("DELETE FROM index_terms WHERE publication_id=?", (publication_id,))
            for term in payload.get("terms", []):
                conn.execute(
                    "INSERT INTO index_terms(id,publication_id,canonical_term,sort_key,see_term_id,see_also_json) VALUES(?,?,?,?,?,?)",
                    (term["id"], publication_id, term["canonical_term"], term.get("sort_key", term["canonical_term"].casefold()), term.get("see"), json.dumps(term.get("see_also", []), ensure_ascii=False)),
                )
                for alias in term.get("aliases", []):
                    conn.execute("INSERT INTO index_aliases(term_id,alias) VALUES(?,?)", (term["id"], alias))
        terms = {row["id"] for row in conn.execute("SELECT id FROM index_terms WHERE publication_id=?", (publication_id,))}
        for node in parsed:
            for term_id in INDEX_RE.findall(node.body):
                if term_id not in terms:
                    raise ValueError(f"Termine analitico inesistente {term_id} in {node.id}")
                conn.execute("INSERT OR IGNORE INTO index_occurrences(term_id,node_id,context) VALUES(?,?,?)", (term_id, node.id, node.title or node.body[:120]))
        conn.commit()
    return {"publication_id": publication_id, "revision": revision, "nodes": len(parsed), "references": sum(len(REF_RE.findall(node.body)) for node in parsed)}


def ordered_nodes(conn: sqlite3.Connection, publication_id: str) -> list[sqlite3.Row]:
    rows = list(conn.execute("SELECT * FROM nodes WHERE publication_id=? AND status='active'", (publication_id,)))
    by_parent: defaultdict[str | None, list[sqlite3.Row]] = defaultdict(list)
    for row in rows:
        by_parent[row["parent_id"]].append(row)
    for children in by_parent.values():
        children.sort(key=lambda item: (item["ordinal"], item["id"]))
    result: list[sqlite3.Row] = []
    def visit(parent: str | None) -> None:
        for row in by_parent[parent]:
            result.append(row)
            visit(row["id"])
    visit(None)
    return result


def compute_numbers(nodes: list[sqlite3.Row]) -> dict[str, str]:
    numbers: dict[str, str] = {}
    heading_counters: defaultdict[str | None, int] = defaultdict(int)
    table_counter: defaultdict[str, int] = defaultdict(int)
    figure_counter: defaultdict[str, int] = defaultdict(int)
    appendix_counter = 0
    node_by_id = {row["id"]: row for row in nodes}
    for row in nodes:
        kind = row["kind"]
        if kind in {"chapter", "section", "subsection"}:
            heading_counters[row["parent_id"]] += 1
            parent_number = numbers.get(row["parent_id"], "")
            numbers[row["id"]] = f"{parent_number + '.' if parent_number else ''}{heading_counters[row['parent_id']]}"
        elif kind == "appendix":
            appendix_counter += 1
            numbers[row["id"]] = chr(64 + appendix_counter)
        elif kind in {"table", "figure"}:
            ancestor = row["parent_id"]
            while ancestor and node_by_id[ancestor]["kind"] not in {"chapter", "appendix"}:
                ancestor = node_by_id[ancestor]["parent_id"]
            key = ancestor or "global"
            counter = table_counter if kind == "table" else figure_counter
            counter[key] += 1
            prefix = numbers.get(ancestor, "0")
            numbers[row["id"]] = f"{prefix}.{counter[key]}"
        else:
            parent = row["parent_id"]
            numbers[row["id"]] = numbers.get(parent, "")
    return numbers


def latest_page_map(conn: sqlite3.Connection, publication_id: str) -> tuple[dict[str, int], str | None]:
    build = conn.execute(
        "SELECT b.* FROM builds b JOIN publications p ON p.id=b.publication_id WHERE b.publication_id=? AND b.publication_revision=p.revision AND b.status='stable' ORDER BY b.created_at DESC LIMIT 1",
        (publication_id,),
    ).fetchone()
    if not build:
        return {}, None
    mapping = {row["node_id"]: row["page_number"] for row in conn.execute("SELECT node_id,page_number FROM page_map WHERE build_id=?", (build["id"],))}
    return mapping, build["id"]


def render(publication_id: str, db_path: Path, include_indexes: bool = True) -> tuple[str, dict]:
    with connect(db_path) as conn:
        publication = conn.execute("SELECT * FROM publications WHERE id=?", (publication_id,)).fetchone()
        if not publication:
            raise ValueError("Pubblicazione inesistente")
        nodes = ordered_nodes(conn, publication_id)
        numbers = compute_numbers(nodes)
        pages, build_id = latest_page_map(conn, publication_id)
        by_id = {row["id"]: row for row in nodes}
        all_nodes = {row["id"]: row for row in conn.execute("SELECT * FROM nodes WHERE publication_id=?", (publication_id,))}

        def active_target(target: str) -> str:
            visited: set[str] = set()
            while target not in by_id and target in all_nodes and all_nodes[target]["redirect_node_id"]:
                if target in visited:
                    break
                visited.add(target)
                target = all_nodes[target]["redirect_node_id"]
            return target

        def resolve(match: re.Match[str]) -> str:
            target, mode = match.group(1).lower(), match.group(2).lower()
            target = active_target(target)
            row = by_id.get(target)
            if not row:
                return f"[RIFERIMENTO ORFANO:{target}]"
            number, title, page = numbers.get(target, ""), row["title"] or target, pages.get(target)
            if mode == "number": return number
            if mode == "title": return title
            if mode == "page": return f"p. {page}" if page else "p. [da compilare]"
            return f"{number} — {title}" + (f", p. {page}" if page else "")

        output: list[str] = []
        for row in nodes:
            output.append(f'#metadata("{row["id"]}") <atlas-{row["id"]}>')
            kind = row["kind"]
            body = REF_RE.sub(resolve, row["body"])
            body = INDEX_RE.sub("", body).strip()
            if kind in {"chapter", "section", "subsection"}:
                level = {"chapter": 1, "section": 2, "subsection": 3}[kind]
                output.append(f"{'#' * level} {numbers[row['id']]} {row['title']}")
                if body: output.append(body)
            elif kind == "table":
                output.append(f"**Tabella {numbers[row['id']]}**")
                output.append(body)
            elif kind == "figure":
                output.append(f"**Figura {numbers[row['id']]}**")
                output.append(body)
            else:
                output.append(body)
            output.append("")

        if include_indexes:
            output.extend(["# Indice generale", ""])
            for row in nodes:
                if row["kind"] in {"chapter", "section", "subsection"}:
                    indent = "  " * max(0, row["depth"] - 1)
                    page = f" · p. {pages[row['id']]}" if row["id"] in pages else ""
                    output.append(f"{indent}- {numbers[row['id']]} {row['title']}{page}")
            output.extend(["", "# Indice analitico", ""])
            terms = list(conn.execute("SELECT * FROM index_terms WHERE publication_id=? ORDER BY sort_key", (publication_id,)))
            for term in terms:
                occurrences = list(conn.execute("SELECT node_id FROM index_occurrences WHERE term_id=?", (term["id"],)))
                term_pages = sorted({pages[row["node_id"]] for row in occurrences if row["node_id"] in pages})
                suffix = ", ".join(str(page) for page in term_pages) if term_pages else "[pagine da compilare]"
                see_target = by_id.get(term["see_term_id"]) if term["see_term_id"] else None
                see = f"; vedi {(see_target['title'] if see_target and see_target['title'] else term['see_term_id'])}" if term["see_term_id"] else ""
                output.append(f"- **{term['canonical_term']}**: {suffix}{see}")
        return "\n".join(output).strip() + "\n", {"nodes": len(nodes), "page_map_build": build_id, "pages": len(pages), "revision": publication["revision"]}


def audit(db_path: Path, publication_id: str, source_paths: Iterable[Path]) -> dict:
    issues: list[dict] = []
    with connect(db_path) as conn:
        ensure_publication_columns(conn)
        publication = conn.execute("SELECT * FROM publications WHERE id=?", (publication_id,)).fetchone()
        if not publication:
            return {"passed": False, "issues": [{"code": "publication_missing", "severity": "critical"}]}
        for field in ("title", "publication_type", "revision_label"):
            if not str(publication[field] or "").strip():
                issues.append({"code": "running_matter_metadata_missing", "severity": "critical", "field": field})
        if publication["output_mode"] != "single_volume" and not str(publication["publication_type"] or "").strip():
            issues.append({"code": "separate_volume_type_missing", "severity": "critical"})
        if int(publication["revision"]) < 1:
            issues.append({"code": "invalid_publication_revision", "severity": "critical", "revision": publication["revision"]})
        nodes = ordered_nodes(conn, publication_id)
        ids = [row["id"] for row in nodes]
        if len(ids) != len(set(ids)):
            issues.append({"code": "duplicate_ids", "severity": "critical"})
        for row in conn.execute("SELECT * FROM cross_references WHERE publication_id=?", (publication_id,)):
            target = conn.execute("SELECT status FROM nodes WHERE id=?", (row["target_node_id"],)).fetchone()
            redirect = conn.execute("SELECT redirect_node_id FROM nodes WHERE id=?", (row["target_node_id"],)).fetchone()
            redirect_active = bool(redirect and redirect["redirect_node_id"] and conn.execute("SELECT 1 FROM nodes WHERE id=? AND status='active'", (redirect["redirect_node_id"],)).fetchone())
            if not target or (target["status"] != "active" and not redirect_active):
                issues.append({"code": "orphan_reference", "severity": "critical", "source": row["source_node_id"], "target": row["target_node_id"]})
        for path in source_paths:
            for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if HARDCODED_RE.search(line) and not line.lstrip().startswith(("#", "|")):
                    issues.append({"code": "hard_coded_reference", "severity": "high", "path": str(path), "line": line_number, "text": line.strip()[:180]})
                if "{{ref:" in line and not REF_RE.search(line):
                    issues.append({"code": "malformed_reference_token", "severity": "critical", "path": str(path), "line": line_number})
        pages, build_id = latest_page_map(conn, publication_id)
        if build_id:
            for node_id in sorted(set(ids) - set(pages)):
                issues.append({"code": "node_without_page_mapping", "severity": "critical", "target": node_id})
        page_ref_targets: set[str] = set()
        for row in conn.execute("SELECT target_node_id FROM cross_references WHERE publication_id=? AND display_mode IN ('page','full')", (publication_id,)):
            target_id = row["target_node_id"]
            target = conn.execute("SELECT status,redirect_node_id FROM nodes WHERE id=?", (target_id,)).fetchone()
            if target and target["status"] != "active" and target["redirect_node_id"]:
                target_id = target["redirect_node_id"]
            page_ref_targets.add(target_id)
        for target in sorted(page_ref_targets - set(pages)):
            issues.append({"code": "missing_page_mapping", "severity": "critical", "target": target})
        if page_ref_targets and not build_id:
            issues.append({"code": "stale_or_missing_page_map", "severity": "critical"})
        terms_without_occurrences = list(conn.execute("SELECT id FROM index_terms WHERE publication_id=? AND id NOT IN (SELECT term_id FROM index_occurrences)", (publication_id,)))
        for term in terms_without_occurrences:
            issues.append({"code": "index_term_without_occurrence", "severity": "high", "term": term["id"]})
        return {
            "passed": not any(item["severity"] in {"critical", "high"} for item in issues),
            "publication_id": publication_id,
            "revision": publication["revision"],
            "publication_type": publication["publication_type"],
            "volume_title": publication["volume_title"],
            "revision_label": publication["revision_label"],
            "active_nodes": len(nodes),
            "page_map_build": build_id,
            "page_map_entries": len(pages),
            "issues": issues,
        }
