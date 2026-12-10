Create or update a modification log.

## Steps

### Step 0 — Read content_schema from adapt.md (configurable schema, with fallback)

Read `<project_root>/adapt.md`, parse the YAML frontmatter, extract `content_schemas.modlog.fields`.

- **If the block exists**: use those fields as the schema for each modlog entry.
- **If absent**: use the default below (fallback hardcoded).

**Default (fallback):** `[decision, rationale, files_touched, references]`

Rationale: the form of a modlog entry varies by domain. A code modlog wants `files_touched` + commit refs; a paper modlog wants `section_affected` + reasoning chain; a contract modlog wants `clause_id` + risk_impact. The skill is universal; the schema lives in `adapt.md` for the domain.

### Step 0.5 — Mode selection (retrospective vs as-we-go)

Two operational modes coexist:
- **Retrospective (default)** — atomic invocation: read config, assemble entries, validate, write. Use when work is complete.
- **As-we-go (opt-in)** — incremental append mode for mid-session capture.

Triggered ONLY by explicit user request. At skill invocation, before proceeding,
ask the user — phrased in the user's working language — to choose between
retrospective mode (full post-hoc capture, default) or as-we-go mode
(incremental append while working). State the trade-off briefly so the choice
is informed. If the user does not respond or picks no mode, proceed with
retrospective.

If user picks as-we-go:
1. Check `folders.modlogs` for an existing modlog with `status: in-progress` AND
   matching `document:` field AND current SID in `session_id` list.
2. If found → append new MOD-NNN entry (skip per-entry Esdra validation; batched at closure).
3. If not found → create new modlog with `status: in-progress` + `mode: as-we-go`.
4. Closure: when the user signals end of session (e.g. by invoking /mhc-end, or by
   explicitly asking to close the modlog in any phrasing), change
   `status: in-progress` → `status: closed`, present full modlog for batched
   Esdra validation, save on approval.

Constraint: filesystem-only (Read existing → modify in-memory → Write full file with
appended MOD-NNN). No MCP, no network. Idempotency: if last MOD-NNN.decision text
matches the new one, refuse silently (no duplicate).

### Step 0.7 — Method-lemma consent check (read-then-explain-or-apply)

This skill carries one **method lemma**: **`coherence-not-addenda`** — *re-read and rewrite a finished document for coherence instead of patching it with an "Update:" note, a "Revision history" section, or an "Errata" block.* It lives in canon at `mhc-c/method/lemmi/coherence-not-addenda.md` (`consent_class: operational`, `chiedi_modo: chiedi-prima`). A modlog is, by definition, a record of revisions to an existing artifact, so this lemma is in scope every time this skill runs.

Resolve the lemma's consent state from a **filesystem ledger**, exactly as Step 0 resolves the content schema — read the source of truth, derive state, branch on it:

1. **Locate the ledger.** Default path: `notes/methodology/method_consent_log.md`. Override: if `.mhc-config.json` declares the key `method_consent_log_path`, use that instead. **Localize the folder** the same way the rest of the project does — an Italian project uses `note/` rather than `notes/`; resolve `notes/methodology/` to the localized equivalent the project actually uses (mirror the `folders.notes` convention). Do **not** assume the English path.
2. **Read the ledger** with the `Read` tool. If the file does not exist, treat every lemma as **unseen** (the loop below will create the file on first append).
3. **Derive the state of `coherence-not-addenda`.** Each line is one append-only event; **the latest line for a given slug wins** (same derived-view principle as a status file: read the log, last entry per slug is the current state). Recognized states from the line's mode field:
   - `applica-sempre` (apply-always) → **approved**.
   - `no` (refused) → **declined**.
   - `una-volta` (just-this-once) → **not a stable state**: it is pure audit and counts as *not yet decided* on the next check, so re-explain.
   - no line for this slug → **unseen**.
4. **Branch on the state.**

   - **Unseen (or `una-volta` / no ledger):** run the four-step discovery loop **before** doing the revision (this lemma is `chiedi-prima` — it changes a document the user already has, so consent precedes the action):
     1. **Load** the lemma file `mhc-c/method/lemmi/coherence-not-addenda.md` (`Read`).
     2. **Explain it in plain language**, in the user's working language, leading with what it does *for* them, not the mechanism: e.g. *"Before I fix this, one thing about how I'll do it — when a finished document needs a correction I re-read the whole thing and rewrite the parts that need it, so it reads as one coherent piece, instead of tacking an 'Update:' note onto the end. The change-history lives in version control, not inside the document. It keeps what you're left with clean and unambiguous."*
     3. **Ask**, surfacing three distinct choices (Salomone — never an undifferentiated block): **Apply always / Just this once / No, don't ask again.**
     4. **Register** the outcome by appending one line to the ledger (create the file with the header below if absent; `Bash mkdir -p` the folder first if it is missing), then proceed with the revision.
   - **Approved (`applica-sempre`):** apply the lemma without re-explaining — but because this lemma is `chiedi-prima` and its effect is hard to undo (it rewrites the user's document), **name the rule as you apply it**, leaving a window to object: e.g. *"I'll re-read the whole document and rewrite the affected parts for coherence, the way we agreed — flag me if you'd rather I keep it minimal this time."* This guards against a stale `applica-sempre` outlasting a change of mind.
   - **Declined (`no`):** do not apply the lemma and do not re-ask. Proceed with the revision the way the user prefers.

**Ledger header** (write once, only if creating the file — append-only thereafter, never rewrite existing lines):

```yaml
---
artifact_type: method_consent_log
purpose: "Append-only log of method-lemma consent. Written by capture skills + the discovery loop at first trigger. Current state = read the log, latest line per slug wins."
schema_version: 1
created: <ISO date>
created_in_session: <SID>
---
# Method consent log — append-only. One line per event.
```

**Line format — `consent:`** (one phrase per field, pipe-separated):

```
consent: <YYYY-MM-DD> <SID> | <lemma-slug> | <applica-sempre | una-volta | no> | scope:lemma | mhc-modlog | "<user's words, verbatim if short>"
```

**Harness join (dormant — do not build here).** This consent record is filesystem-only and stands on its own. A future MHC-H integration may seal each appended line server-side; until then there is no tamper-evidence — this is the standalone boundary, stated honestly, not a gap to patch in this skill. Reuse the same dormant try-import pattern already shipped in `mhc-place` Step 6 (`from mhc_harness_client import ...` → `except ImportError:` → silent filesystem-only): attempt it on append, skip silently if absent, never mention a server when the library is not installed. **What MHC-H aims to provide when available** (a signed, append-only consent chain) is a trajectory, **not** a capability that exists today — never tell the user "MHC-H guarantees this." Do not write `mhc_harness_client` or any harness code in this skill; the join is a sleeping hook only.

### Step 1 — adapt.md routing check

- **If `adapt.md` absent or no frontmatter:** proceed with defaults (write to `modlogs/` or `registro_modifiche/`).
- **If `skills.mhc-modlog: disabled` or `artifact_types.modlogs: absent`:** refuse with routing suggestion. Stop.
- **If `skills.mhc-modlog: redirected`:** use the redirected target path.
- **If frontmatter schema-invalid:** stop and surface; suggest `/mhc-onboard`.

### Step 2 — Read config

1. Read `.mhc-config.json` → `current_session.id`, `project_name`, `folders.modlogs`.
2. If existing modlog being updated, **read it first** (Read tool). Convert `session_id` to a list including both the original SID and the current one. Note which entries are from which session.

### Step 3 — Assemble content (Rule 2 — Salomone)

Surface choices about what changed and why. For each modification entry, capture:
- Fields from the active schema (Step 0). Default: `decision, rationale, files_touched, references`.
- Plus standard entry metadata: `entry_id` (next sequential `MOD-NNN`), `date`, `type` (categorical — see categories below).

**Type categories (suggested, free-text label allowed):**
- *For text documents (papers, drafts, specs, prompts):* Conceptual Restructure, Epistemic Calibration, Scope Adjustment, Strategic Reorientation, Clarification, Evidence Update
- *For software artifacts (scripts, configs, skill files, templates):* Bug Fix, Logic Correction, Behavioral Change, Interface Change, Scope Trim

### Step 4 — Build the artifact

Frontmatter:

```yaml
---
artifact_type: modlog
document: <what is being revised>
output_file: <path to the file being modified>
project: <project_name>
created: <original creation date if updating, else today>
last_updated: <today ISO>
session_id: <SID or list of SIDs if updating>
inputs: <list>
validated: <ISO timestamp>
validation: <approved | approved_with_edits>
status: <in-progress | closed>     # only when mode: as-we-go
mode: <retrospective | as-we-go>    # default retrospective; absent = retrospective
---
```

Body: a numbered list of `MOD-NNN` entries. Each entry renders the fields from the active schema as a small block.

For default schema `[decision, rationale, files_touched, references]`:

```markdown
# Modification Log — <document>

## MOD-001
| Field | Value |
|-------|-------|
| Date | <YYYY-MM-DD> |
| Type | <category> |

**Decision:** <what was decided>

**Rationale:** <why — the intellectual decision, not the mechanical edit>

**Files touched:** <list>

**References:** <list of related artifacts: traces, PDLs, other modlogs>

---
```

For multi-session modlogs, label entries with their session SID if it differs from creation.

### Step 5 — Validate (Rule 4 — Esdra)

Present the assembled markdown to the user. Ask: **Approve / Edit / Cancel**. Only save on explicit approval.

### Step 6 — Write

On approval, write to `<folders.modlogs>/<YYYYMMDD>_modlog_<descriptive-slug>.md`. For multi-session modlogs, **keep the original creation date in the filename**, not the current date.

### Step 7 — Confirm

One-line: *"Modlog saved: `<folder>/<filename>` — entry `MOD-NNN`."*

## Recognizable patterns

Offer this skill when you see an existing artifact being revised with intellectual decisions behind the changes:

- Document or draft reworked across rounds (reordering sections, changing argument, adjusting claims)
- Spec updated to add, remove, or change a mechanism
- Script or config edited with intent changes (not a rewrite from scratch)
- Prompt template adjusted after testing revealed drift or failure
- Skill file updated with changed instructions, triggers, or steps

Do **not** offer for: first-draft creation, pure reformatting with no intellectual decision, trivial typo fixes.

## Rules

- **Capture the decision, not the order.** Write the modlog when the capture is most useful — before, during, or after the edit. What matters is that the decision rationale is captured; the temporal order relative to the edit is a tool choice, not a rule. After-the-fact capture (post-hoc, while the rationale is still clear in mind) is fully legitimate.
- **Decalogo intact.** Apollo (surface the assumption that drove this change), Minerva (state the cons of the chosen direction), Esdra (validate before saving).
- **As-we-go append discipline**: in as-we-go mode, each MOD-NNN is appended
  without per-entry validation; batched validation at closure is mandatory.
  An as-we-go modlog left unclosed at session end is a debt.

---

*MHC-C `/mhc-modlog` — modification log, filesystem-only. Originally part of MHC-A framework (`MHC-A/skills/mhc-modlog/SKILL.md`), extracted + retrofitted to MHC-C 2026-05-27 (removed MCP dependencies, added content_schemas Step 0 with fallback default preserved).*
