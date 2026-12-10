#!/usr/bin/env python3
import argparse, json
from pathlib import Path
from editorial_database import compute_numbers, connect, latest_page_map, ordered_nodes


def compact_pages(values: list[int]) -> str:
    pages = sorted(set(values))
    if not pages: return "[pagine da compilare]"
    groups: list[str] = []
    start = previous = pages[0]
    for page in pages[1:]:
        if page == previous + 1:
            previous = page; continue
        groups.append(str(start) if start == previous else f"{start}–{previous}")
        start = previous = page
    groups.append(str(start) if start == previous else f"{start}–{previous}")
    return ", ".join(groups)


parser = argparse.ArgumentParser(description="Genera indice generale e analitico dal database editoriale")
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--general", type=Path, required=True)
parser.add_argument("--analytical", type=Path, required=True)
args = parser.parse_args()
with connect(args.db) as conn:
    nodes = ordered_nodes(conn, args.publication_id); numbers = compute_numbers(nodes); pages, build_id = latest_page_map(conn, args.publication_id)
    general = ["# Indice generale", ""]
    for node in nodes:
        if node["kind"] in {"chapter", "section", "subsection"}:
            indent = "  " * max(0, node["depth"] - 1)
            page = f" · p. {pages[node['id']]}" if node["id"] in pages else " · p. [da compilare]"
            general.append(f"{indent}- {numbers[node['id']]} {node['title']}{page}")
    analytical = ["# Indice analitico", ""]
    for term in conn.execute("SELECT * FROM index_terms WHERE publication_id=? ORDER BY sort_key", (args.publication_id,)):
        node_ids = [row[0] for row in conn.execute("SELECT node_id FROM index_occurrences WHERE term_id=?", (term["id"],))]
        suffix = compact_pages([pages[node_id] for node_id in node_ids if node_id in pages])
        see = f"; vedi `{term['see_term_id']}`" if term["see_term_id"] else ""
        see_also = json.loads(term["see_also_json"] or "[]")
        related = f"; vedi anche {', '.join(f'`{item}`' for item in see_also)}" if see_also else ""
        analytical.append(f"- **{term['canonical_term']}**: {suffix}{see}{related}")
args.general.parent.mkdir(parents=True, exist_ok=True); args.analytical.parent.mkdir(parents=True, exist_ok=True)
args.general.write_text("\n".join(general) + "\n", encoding="utf-8")
args.analytical.write_text("\n".join(analytical) + "\n", encoding="utf-8")
print(json.dumps({"general_entries":len(general)-2,"analytical_entries":len(analytical)-2,"page_map_build":build_id},ensure_ascii=False))
