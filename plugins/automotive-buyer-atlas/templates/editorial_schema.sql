PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS publications (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  output_mode TEXT NOT NULL CHECK(output_mode IN ('single_volume','separate_volumes','both')),
  publication_type TEXT NOT NULL DEFAULT 'Buyer Atlas',
  volume_title TEXT,
  revision_label TEXT NOT NULL DEFAULT 'Rev.',
  revision INTEGER NOT NULL DEFAULT 1,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS nodes (
  id TEXT PRIMARY KEY,
  publication_id TEXT NOT NULL REFERENCES publications(id) ON DELETE RESTRICT,
  parent_id TEXT REFERENCES nodes(id) ON DELETE RESTRICT,
  kind TEXT NOT NULL,
  title TEXT,
  body TEXT NOT NULL DEFAULT '',
  ordinal INTEGER NOT NULL,
  depth INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','archived','draft')),
  redirect_node_id TEXT REFERENCES nodes(id) ON DELETE RESTRICT,
  source_path TEXT,
  source_start_line INTEGER,
  source_end_line INTEGER,
  content_sha256 TEXT NOT NULL,
  revision INTEGER NOT NULL DEFAULT 1,
  updated_at TEXT NOT NULL,
  UNIQUE(publication_id, parent_id, ordinal, status)
);

CREATE INDEX IF NOT EXISTS idx_nodes_tree ON nodes(publication_id, parent_id, ordinal);
CREATE INDEX IF NOT EXISTS idx_nodes_status ON nodes(publication_id, status);

CREATE TABLE IF NOT EXISTS cross_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  publication_id TEXT NOT NULL REFERENCES publications(id) ON DELETE CASCADE,
  source_node_id TEXT NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
  target_node_id TEXT NOT NULL REFERENCES nodes(id) ON DELETE RESTRICT,
  display_mode TEXT NOT NULL CHECK(display_mode IN ('number','title','page','full')),
  raw_token TEXT NOT NULL,
  UNIQUE(source_node_id, raw_token)
);

CREATE TABLE IF NOT EXISTS index_terms (
  id TEXT PRIMARY KEY,
  publication_id TEXT NOT NULL REFERENCES publications(id) ON DELETE CASCADE,
  canonical_term TEXT NOT NULL,
  sort_key TEXT NOT NULL,
  see_term_id TEXT REFERENCES index_terms(id) ON DELETE RESTRICT,
  see_also_json TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS index_aliases (
  term_id TEXT NOT NULL REFERENCES index_terms(id) ON DELETE CASCADE,
  alias TEXT NOT NULL,
  PRIMARY KEY(term_id, alias)
);

CREATE TABLE IF NOT EXISTS index_occurrences (
  term_id TEXT NOT NULL REFERENCES index_terms(id) ON DELETE CASCADE,
  node_id TEXT NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
  context TEXT,
  PRIMARY KEY(term_id, node_id)
);

CREATE TABLE IF NOT EXISTS builds (
  id TEXT PRIMARY KEY,
  publication_id TEXT NOT NULL REFERENCES publications(id) ON DELETE CASCADE,
  publication_revision INTEGER NOT NULL,
  source_sha256 TEXT NOT NULL,
  typst_entry TEXT,
  pdf_path TEXT,
  pass_number INTEGER NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS page_map (
  build_id TEXT NOT NULL REFERENCES builds(id) ON DELETE CASCADE,
  node_id TEXT NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
  page_number INTEGER NOT NULL CHECK(page_number > 0),
  PRIMARY KEY(build_id, node_id)
);

CREATE TABLE IF NOT EXISTS mutations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  publication_id TEXT NOT NULL REFERENCES publications(id) ON DELETE CASCADE,
  revision_before INTEGER NOT NULL,
  revision_after INTEGER NOT NULL,
  operation TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  snapshot_path TEXT NOT NULL,
  created_at TEXT NOT NULL
);
