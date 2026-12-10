#!/usr/bin/env python3
import argparse, json, re
from pathlib import Path
from editorial_database import INDEX_RE, REF_RE, compute_numbers, connect, ensure_publication_columns, latest_page_map, ordered_nodes


def safe_name(node_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", node_id).strip("-")


def typst_text(value: str) -> str:
    return value.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]").replace("#", "\\#")


parser = argparse.ArgumentParser(description="Renderizza un progetto Typst dal database editoriale")
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--nodes-dir", type=Path, required=True)
parser.add_argument("--general-index", type=Path)
parser.add_argument("--analytical-index", type=Path)
args = parser.parse_args()
args.nodes_dir.mkdir(parents=True, exist_ok=True); args.output.parent.mkdir(parents=True, exist_ok=True)
with connect(args.db) as conn:
    ensure_publication_columns(conn)
    publication = conn.execute("SELECT * FROM publications WHERE id=?", (args.publication_id,)).fetchone()
    if not publication: raise SystemExit("Pubblicazione inesistente")
    nodes = ordered_nodes(conn, args.publication_id); numbers = compute_numbers(nodes); pages, build_id = latest_page_map(conn, args.publication_id)
    node_map = {node["id"]: node for node in nodes}
    all_nodes = {row["id"]: row for row in conn.execute("SELECT * FROM nodes WHERE publication_id=?", (args.publication_id,))}
    publication_type = publication["publication_type"] if "publication_type" in publication.keys() else "Buyer Atlas"
    volume_title = publication["volume_title"] if "volume_title" in publication.keys() else None
    revision_label = publication["revision_label"] if "revision_label" in publication.keys() else "Rev."
    header_parts = [publication["title"]]
    if publication["output_mode"] != "single_volume":
        header_parts.append(publication_type)
        if volume_title:
            header_parts.append(volume_title)
    running_header = " · ".join(header_parts)
    def resolve(match: re.Match[str]) -> str:
        target, mode = match.group(1).lower(), match.group(2).lower()
        visited: set[str] = set()
        while target not in node_map and target in all_nodes and all_nodes[target]["redirect_node_id"]:
            if target in visited: break
            visited.add(target); target = all_nodes[target]["redirect_node_id"]
        row = node_map.get(target)
        if not row: return f"[RIFERIMENTO ORFANO:{target}]"
        number, title, page = numbers.get(target, ""), row["title"] or target, pages.get(target)
        if mode == "number": return number
        if mode == "title": return title
        if mode == "page": return f"p. {page}" if page else "p. [da compilare]"
        return f"{number} — {title}" + (f", p. {page}" if page else "")
    lines = [
        '#import "@preview/cmarker:0.1.10"',
        f'#let publication-title = [{typst_text(publication["title"])}]',
        f'#let running-header = [{typst_text(running_header)}]',
        f'#let revision-label = [{typst_text(revision_label)}]',
        f'#let publication-revision = {int(publication["revision"])}',
        '#set page(',
        '  paper: "a4",',
        '  margin: (top: 20mm, bottom: 20mm, left: 18mm, right: 18mm),',
        '  header: context { set text(size: 7.5pt, fill: rgb("#555555")); align(left, running-header) },',
        '  footer: context {',
        '    set text(size: 7pt, fill: rgb("#555555"))',
        '    let current = counter(page).get().first()',
        '    let total = counter(page).final().first()',
        '    grid(columns: (1fr, auto, 1fr), align(left, [#revision-label #str(publication-revision)]), align(center, [#str(current) / #str(total)]), align(right, publication-title))',
        '  },',
        ')',
        '#set text(lang: "it")',
        f'#set document(title: "{publication["title"].replace(chr(34), chr(39))}")',
        '',
    ]
    for node in nodes:
        node_id = node["id"]; label = f"atlas-{node_id}"; filename = safe_name(node_id) + ".md"
        body = INDEX_RE.sub("", REF_RE.sub(resolve, node["body"])).strip()
        body = re.sub(r"\]\(#([a-z0-9._-]+)\)", lambda match: f"](#atlas-{match.group(1)})", body, flags=re.I)
        (args.nodes_dir / filename).write_text(body + "\n", encoding="utf-8")
        lines.append(f'#metadata("{node_id}") <{label}>')
        if node["kind"] in {"chapter", "section", "subsection"}:
            level = max(1, min(6, int(node["depth"])))
            title = node["title"].replace("[", "(").replace("]", ")")
            lines.append(f'{"=" * level} {numbers[node_id]} {title}')
        elif node["kind"] in {"table", "figure"}:
            lines.append(f'#strong[{"Tabella" if node["kind"] == "table" else "Figura"} {numbers[node_id]}]')
        relative = Path(args.nodes_dir.name) / filename
        lines.append(f'#cmarker.render(read("{relative.as_posix()}"))')
        lines.append('#v(6pt)')
    for path in (args.general_index, args.analytical_index):
        if path and path.is_file():
            relative = Path(path.name)
            target = args.output.parent / relative
            if path.resolve() != target.resolve(): target.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
            lines.extend(['#pagebreak()', f'#cmarker.render(read("{relative.as_posix()}"))'])
args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps({"nodes":len(nodes),"revision":publication["revision"],"running_header":running_header,"revision_label":revision_label,"page_map_build":build_id,"output":str(args.output)},ensure_ascii=False))
