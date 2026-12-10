#!/usr/bin/env python3
"""Fixture end-to-end del database editoriale, inclusa page-map Typst."""

import argparse, json, sqlite3, subprocess, sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))
from editorial_database import initialize, ordered_nodes, render, sync_publication  # noqa: E402


def run(*parts: str) -> None:
    subprocess.run(list(parts), check=True)


def write_typst(db: Path, publication_id: str, output: Path) -> None:
    conn = sqlite3.connect(db); conn.row_factory = sqlite3.Row
    nodes = ordered_nodes(conn, publication_id); conn.close()
    lines = ['#set page(paper: "a4")', '#set heading(numbering: "1.")']
    for node in nodes:
        if node["kind"] == "chapter" and len(lines) > 2:
            lines.append("#pagebreak()")
        lines.append(f'#metadata("{node["id"]}") <atlas-{node["id"]}>')
        if node["kind"] == "chapter":
            lines.append(f'= {node["title"]}')
        elif node["kind"] in {"section", "subsection"}:
            lines.append(f'== {node["title"]}')
        elif node["kind"] == "table":
            lines.append(f'#table(columns: 2, [ID], [{node["id"]}])')
        else:
            lines.append(f'[{node["body"][:180]}]')
        lines.append("#v(8pt)")
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def compile_map(root: Path, db: Path, publication_id: str, stem: str) -> None:
    typ = root / f"{stem}.typ"; pdf = root / f"{stem}.pdf"; page_map = root / f"{stem}-page-map.json"
    write_typst(db, publication_id, typ)
    run("typst", "compile", str(typ), str(pdf), "--root", str(root))
    run(sys.executable, str(SCRIPT_DIR / "extract_typst_page_map.py"), "--db", str(db), "--publication-id", publication_id, "--typst-entry", str(typ), "--pdf", str(pdf), "--output", str(page_map), "--status", "stable")


parser = argparse.ArgumentParser(description="Genera e valida la fixture database editoriale")
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
root = args.output; root.mkdir(parents=True, exist_ok=True)
db = root / "editorial.db"; publication_id = "fixture-atlas"
source = root / "source.md"; terms = root / "terms.json"
source.write_text((SKILL_DIR / "templates/editorial_seed.example.md").read_text(encoding="utf-8"), encoding="utf-8")
terms.write_text((SKILL_DIR / "templates/analytical_index_terms.example.json").read_text(encoding="utf-8").replace("automotive-buyer-atlas-main", publication_id), encoding="utf-8")
initialize(db, SKILL_DIR / "templates/editorial_schema.sql")
sync_publication(db, publication_id, "Fixture Atlas", "single_volume", [source], terms)
compile_map(root, db, publication_id, "before")
before_text, before_meta = render(publication_id, db)
(root / "before-render.md").write_text(before_text, encoding="utf-8")
run(sys.executable, str(SCRIPT_DIR / "generate_editorial_indexes.py"), "--db", str(db), "--publication-id", publication_id, "--general", str(root / "before-general-index.md"), "--analytical", str(root / "before-analytical-index.md"))
before_audit = root / "before-audit.json"
run(sys.executable, str(SCRIPT_DIR / "audit_editorial_database.py"), "--db", str(db), "--publication-id", publication_id, "--source", str(source), "--general-index", str(root / "before-general-index.md"), "--analytical-index", str(root / "before-analytical-index.md"), "--report", str(root / "before-audit.md"), "--json", str(before_audit))
if "2 — Model year e riconoscimento" not in before_text or "p. 2" not in before_text:
    raise SystemExit("Rimando iniziale non risolto correttamente")

new_node = root / "new-node.json"
new_node.write_text(json.dumps({"id":"chapter-safety","kind":"chapter","title":"Sicurezza e ADAS","body":"Analisi verificata dei sistemi di assistenza e dei relativi limiti.","parent_id":None,"ordinal":2,"depth":1},ensure_ascii=False,indent=2),encoding="utf-8")
run(sys.executable, str(SCRIPT_DIR / "editorial_transaction.py"), "--db", str(db), "--publication-id", publication_id, "--operation", "add", "--node-json", str(new_node), "--snapshot-dir", str(root / "snapshots"))

def assert_stale(stem: str, general: Path, analytical: Path) -> None:
    result = subprocess.run([sys.executable,str(SCRIPT_DIR / "audit_editorial_database.py"),"--db",str(db),"--publication-id",publication_id,"--source",str(source),"--general-index",str(general),"--analytical-index",str(analytical),"--report",str(root / f"{stem}-stale-audit.md"),"--json",str(root / f"{stem}-stale-audit.json")])
    if result.returncode == 0:
        raise SystemExit(f"La modifica {stem} non ha invalidato la page-map")


def compile_render_audit(stem: str) -> tuple[str, dict]:
    compile_map(root, db, publication_id, stem)
    text, metadata = render(publication_id, db)
    (root / f"{stem}-render.md").write_text(text, encoding="utf-8")
    general, analytical = root / f"{stem}-general-index.md", root / f"{stem}-analytical-index.md"
    run(sys.executable, str(SCRIPT_DIR / "generate_editorial_indexes.py"), "--db", str(db), "--publication-id", publication_id, "--general", str(general), "--analytical", str(analytical))
    run(sys.executable, str(SCRIPT_DIR / "audit_editorial_database.py"), "--db", str(db), "--publication-id", publication_id, "--source", str(source), "--general-index", str(general), "--analytical-index", str(analytical), "--report", str(root / f"{stem}-audit.md"), "--json", str(root / f"{stem}-audit.json"))
    return text, metadata


assert_stale("add", root / "before-general-index.md", root / "before-analytical-index.md")
add_text, add_meta = compile_render_audit("after-add")
if "3 — Model year e riconoscimento" not in add_text:
    raise SystemExit("L'inserimento non ha rinumerato il capitolo target da 2 a 3")

run(sys.executable, str(SCRIPT_DIR / "editorial_transaction.py"), "--db", str(db), "--publication-id", publication_id, "--operation", "move", "--node-id", "chapter-safety", "--ordinal", "3", "--snapshot-dir", str(root / "snapshots"))
assert_stale("move", root / "after-add-general-index.md", root / "after-add-analytical-index.md")
move_text, move_meta = compile_render_audit("after-move")
if "2 — Model year e riconoscimento" not in move_text:
    raise SystemExit("Lo spostamento non ha rimappato il capitolo target a 2")

run(sys.executable, str(SCRIPT_DIR / "editorial_transaction.py"), "--db", str(db), "--publication-id", publication_id, "--operation", "archive", "--node-id", "chapter-safety", "--snapshot-dir", str(root / "snapshots"))
assert_stale("archive", root / "after-move-general-index.md", root / "after-move-analytical-index.md")
archive_text, archive_meta = compile_render_audit("after-archive")
if "Sicurezza e ADAS" in archive_text or archive_meta["nodes"] != before_meta["nodes"]:
    raise SystemExit("L'archiviazione reversibile non ha rimosso il nodo dalla vista corrente")

run(sys.executable, str(SCRIPT_DIR / "editorial_transaction.py"), "--db", str(db), "--publication-id", publication_id, "--operation", "restore", "--node-id", "chapter-safety", "--ordinal", "2", "--snapshot-dir", str(root / "snapshots"))
assert_stale("restore", root / "after-archive-general-index.md", root / "after-archive-analytical-index.md")
after_text, after_meta = compile_render_audit("after-restore")
if "3 — Model year e riconoscimento" not in after_text:
    raise SystemExit("Il ripristino non ha rimappato il capitolo target a 3")
if "[RIFERIMENTO ORFANO" in after_text or "{{ref:" in after_text:
    raise SystemExit("Riferimenti irrisolti dopo la ricompilazione")
summary = {"passed":True,"publication_id":publication_id,"revision_before":before_meta["revision"],"revision_after":after_meta["revision"],"nodes_before":before_meta["nodes"],"nodes_after":after_meta["nodes"],"number_before":"2","number_after_add":"3","number_after_move":"2","number_after_restore":"3","page_maps":[before_meta["page_map_build"],add_meta["page_map_build"],move_meta["page_map_build"],archive_meta["page_map_build"],after_meta["page_map_build"]],"snapshots":len(list((root / "snapshots").glob("*.db")))}
(root / "FIXTURE_RESULT.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False))
