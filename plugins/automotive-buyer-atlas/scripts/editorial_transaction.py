#!/usr/bin/env python3
"""Transazioni strutturali reversibili sul database editoriale."""

import argparse, hashlib, json, shutil, sqlite3
from datetime import datetime, timezone
from pathlib import Path


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def digest(kind: str, title: str, body: str) -> str:
    return hashlib.sha256(f"{kind}\n{title}\n{body}".encode()).hexdigest()


def bump_siblings(conn: sqlite3.Connection, publication_id: str, parent_id: str | None, ordinal: int, exclude: str | None = None) -> None:
    sql = "UPDATE nodes SET ordinal=ordinal+1 WHERE publication_id=? AND parent_id IS ? AND status='active' AND ordinal>=?"
    params: list = [publication_id, parent_id, ordinal]
    if exclude:
        sql += " AND id<>?"; params.append(exclude)
    conn.execute(sql, params)


parser = argparse.ArgumentParser(description="Modifica atomica del database editoriale con snapshot e journal")
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--operation", choices=["add", "move", "archive", "restore", "split", "merge"], required=True)
parser.add_argument("--node-id")
parser.add_argument("--node-json", type=Path)
parser.add_argument("--parent-id")
parser.add_argument("--ordinal", type=int)
parser.add_argument("--redirect-node-id")
parser.add_argument("--new-node-id")
parser.add_argument("--delimiter")
parser.add_argument("--target-node-id")
parser.add_argument("--snapshot-dir", type=Path)
args = parser.parse_args()

snapshot_dir = args.snapshot_dir or args.db.parent / "snapshots"
snapshot_dir.mkdir(parents=True, exist_ok=True)
conn = sqlite3.connect(args.db)
conn.row_factory = sqlite3.Row
conn.execute("PRAGMA foreign_keys = ON")
publication = conn.execute("SELECT revision FROM publications WHERE id=?", (args.publication_id,)).fetchone()
if not publication:
    raise SystemExit("Pubblicazione inesistente")
before = publication["revision"]
snapshot = snapshot_dir / f"{args.publication_id}-r{before}-{datetime.now().strftime('%Y%m%dT%H%M%S%f')}.db"
conn.commit(); shutil.copy2(args.db, snapshot)
payload = {key: value for key, value in vars(args).items() if key not in {"db", "snapshot_dir"} and value is not None}
timestamp = now()

try:
    conn.execute("BEGIN IMMEDIATE")
    base_changes = conn.total_changes
    if args.operation == "add":
        if not args.node_json: raise ValueError("--node-json obbligatorio")
        node = json.loads(args.node_json.read_text(encoding="utf-8"))
        required = {"id", "kind", "body", "ordinal"}
        if missing := required - set(node): raise ValueError(f"Campi mancanti: {sorted(missing)}")
        bump_siblings(conn, args.publication_id, node.get("parent_id"), int(node["ordinal"]))
        conn.execute("INSERT INTO nodes(id,publication_id,parent_id,kind,title,body,ordinal,depth,status,source_path,content_sha256,revision,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (node["id"],args.publication_id,node.get("parent_id"),node["kind"],node.get("title", ""),node["body"],int(node["ordinal"]),int(node.get("depth", 1)),"active",node.get("source_path"),digest(node["kind"],node.get("title", ""),node["body"]),1,timestamp))
    elif args.operation == "move":
        if not args.node_id or args.ordinal is None: raise ValueError("--node-id e --ordinal obbligatori")
        current = conn.execute("SELECT parent_id,ordinal FROM nodes WHERE id=? AND publication_id=? AND status='active'", (args.node_id,args.publication_id)).fetchone()
        if not current: raise ValueError("Nodo da spostare non attivo")
        conn.execute("UPDATE nodes SET ordinal=ordinal-1 WHERE publication_id=? AND parent_id IS ? AND status='active' AND ordinal>? AND id<>?", (args.publication_id,current["parent_id"],current["ordinal"],args.node_id))
        bump_siblings(conn, args.publication_id, args.parent_id, args.ordinal, args.node_id)
        conn.execute("UPDATE nodes SET parent_id=?,ordinal=?,revision=revision+1,updated_at=? WHERE id=? AND publication_id=? AND status='active'", (args.parent_id,args.ordinal,timestamp,args.node_id,args.publication_id))
    elif args.operation == "archive":
        if not args.node_id: raise ValueError("--node-id obbligatorio")
        current = conn.execute("SELECT parent_id,ordinal FROM nodes WHERE id=? AND publication_id=? AND status='active'", (args.node_id,args.publication_id)).fetchone()
        if not current: raise ValueError("Nodo da archiviare non attivo")
        inbound = conn.execute("SELECT COUNT(*) FROM cross_references WHERE target_node_id=?", (args.node_id,)).fetchone()[0]
        if inbound and not args.redirect_node_id: raise ValueError("Il nodo ha riferimenti entranti: specificare --redirect-node-id")
        if args.redirect_node_id and not conn.execute("SELECT 1 FROM nodes WHERE id=? AND status='active'", (args.redirect_node_id,)).fetchone(): raise ValueError("Redirect non attivo")
        conn.execute("UPDATE nodes SET status='archived',redirect_node_id=?,revision=revision+1,updated_at=? WHERE id=? AND publication_id=?", (args.redirect_node_id,timestamp,args.node_id,args.publication_id))
        conn.execute("UPDATE nodes SET ordinal=ordinal-1 WHERE publication_id=? AND parent_id IS ? AND status='active' AND ordinal>?", (args.publication_id,current["parent_id"],current["ordinal"]))
    elif args.operation == "restore":
        if not args.node_id or args.ordinal is None: raise ValueError("--node-id e --ordinal obbligatori")
        bump_siblings(conn, args.publication_id, args.parent_id, args.ordinal, args.node_id)
        conn.execute("UPDATE nodes SET status='active',redirect_node_id=NULL,parent_id=?,ordinal=?,revision=revision+1,updated_at=? WHERE id=? AND publication_id=?", (args.parent_id,args.ordinal,timestamp,args.node_id,args.publication_id))
    elif args.operation == "split":
        if not args.node_id or not args.new_node_id or not args.delimiter: raise ValueError("--node-id, --new-node-id e --delimiter obbligatori")
        node = conn.execute("SELECT * FROM nodes WHERE id=? AND publication_id=? AND status='active'", (args.node_id,args.publication_id)).fetchone()
        if not node or args.delimiter not in node["body"]: raise ValueError("Nodo/delimitatore non valido")
        first, second = node["body"].split(args.delimiter, 1)
        conn.execute("UPDATE nodes SET body=?,content_sha256=?,revision=revision+1,updated_at=? WHERE id=?", (first.strip(),digest(node["kind"],node["title"] or "",first.strip()),timestamp,args.node_id))
        bump_siblings(conn,args.publication_id,node["parent_id"],node["ordinal"]+1,args.node_id)
        conn.execute("INSERT INTO nodes(id,publication_id,parent_id,kind,title,body,ordinal,depth,status,source_path,content_sha256,revision,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (args.new_node_id,args.publication_id,node["parent_id"],node["kind"],"",second.strip(),node["ordinal"]+1,node["depth"],"active",node["source_path"],digest(node["kind"],"",second.strip()),1,timestamp))
    elif args.operation == "merge":
        if not args.node_id or not args.target_node_id: raise ValueError("--node-id sorgente e --target-node-id obbligatori")
        source = conn.execute("SELECT * FROM nodes WHERE id=? AND publication_id=? AND status='active'", (args.node_id,args.publication_id)).fetchone()
        target = conn.execute("SELECT * FROM nodes WHERE id=? AND publication_id=? AND status='active'", (args.target_node_id,args.publication_id)).fetchone()
        if not source or not target: raise ValueError("Nodo sorgente/target non attivo")
        merged = (target["body"].rstrip() + "\n\n" + source["body"].lstrip()).strip()
        conn.execute("UPDATE nodes SET body=?,content_sha256=?,revision=revision+1,updated_at=? WHERE id=?", (merged,digest(target["kind"],target["title"] or "",merged),timestamp,args.target_node_id))
        conn.execute("UPDATE nodes SET status='archived',redirect_node_id=?,revision=revision+1,updated_at=? WHERE id=?", (args.target_node_id,timestamp,args.node_id))
        conn.execute("UPDATE index_occurrences SET node_id=? WHERE node_id=?", (args.target_node_id,args.node_id))
    changed = conn.total_changes - base_changes
    if not changed: raise ValueError("Nessuna riga modificata")
    after = before + 1
    conn.execute("UPDATE publications SET revision=?,updated_at=? WHERE id=?", (after,timestamp,args.publication_id))
    conn.execute("INSERT INTO mutations(publication_id,revision_before,revision_after,operation,payload_json,snapshot_path,created_at) VALUES(?,?,?,?,?,?,?)", (args.publication_id,before,after,args.operation,json.dumps(payload,ensure_ascii=False,default=str),str(snapshot),timestamp))
    conn.commit()
    print(json.dumps({"status":"committed","operation":args.operation,"revision_before":before,"revision_after":after,"snapshot":str(snapshot)},ensure_ascii=False))
except Exception:
    conn.rollback(); conn.close(); shutil.copy2(snapshot,args.db); raise
finally:
    try: conn.close()
    except Exception: pass
