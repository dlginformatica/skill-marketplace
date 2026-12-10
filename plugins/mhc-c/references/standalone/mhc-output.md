# /mhc-output — Save a primary output with structured metadata

A **draft** in MHC-C terms is a primary output — *whatever you are producing*. That is domain-dependent:

- Legal work: memos, briefs, contracts, opinions, pleadings.
- Engineering: Python scripts, READMEs, config files, design docs, API specs.
- Research: papers, reports, proposals, literature reviews.
- Writing: articles, chapters, pitches, essays.

The shared property: *it is the thing this project is trying to make.*

Everything else in the artifact chain supports the primary output:

- **Traces** explore; they may lead to a draft.
- **PDLs (prompt development logs)** specify what a draft should contain (captured while drafting the prompt, or retrospectively).
- **Prompts** are finished specifications derived from a PDL.
- **Notes** capture lightweight material that may feed any of the above.
- **Modlogs** record revisions *to* a draft after the fact.

This skill saves a draft with frontmatter that makes those relationships explicit and machine-readable. Do not use a plain `Write` to create a primary output — it loses provenance.

---

## Steps

### Step 0 — Read content_schema from adapt.md (configurable schema, with fallback)

Read `<project_root>/adapt.md`, parse the YAML frontmatter, extract `content_schemas.output.fields`.

- **If the block exists**: use those fields as the metadata schema for the output frontmatter.
- **If absent**: use the default below.

**Default (fallback):** `[type, references, metadata]`

Rationale: outputs vary wildly in form (memo, script, paper) but always have a *kind* (`type`), often a *provenance chain* (`references`), and sometimes domain-specific *metadata* (jurisdiction, audience, license, etc.). The default captures the universal triad; domains can extend via `adapt.md`.

### Step 0.5 — Method-lemma consent check (read-then-explain-or-apply)

This skill carries one **method lemma**: **`ask-then-execute`** — *when a primary output is destined for a live, user-visible surface (a public web page, an email to send, a public repository, anything other people will see), ask for explicit permission before going live, then do the publishing yourself — never auto-publish, never hand the publish click to the user.* It lives in canon at `mhc-c/method/lemmi/ask-then-execute.md` (`consent_class: operational`, `chiedi_modo: chiedi-prima`).

**In scope only when the output will go live.** A draft saved into the project's primary-output folder is not itself a publish — it is the precursor. This lemma engages when the deliverable's destination is a live/public surface (the user says "publish it", "send it", "push it public", or the output is plainly headed there). If the output is staying as a local draft, this lemma does not fire — skip to Step 1.

When it is in scope, resolve the lemma's consent state from a **filesystem ledger**, exactly as Step 0 resolves the content schema — read the source of truth, derive state, branch on it:

1. **Locate the ledger.** Default path: `notes/methodology/method_consent_log.md`. Override: if `.mhc-config.json` declares the key `method_consent_log_path`, use that instead. **Localize the folder** the same way the rest of the project does — an Italian project uses `bozze/` and `note/` rather than `drafts/` and `notes/`; resolve `notes/methodology/` to the localized equivalent the project actually uses (mirror the `folders.notes` convention). Do **not** assume the English path.
2. **Read the ledger** with the `Read` tool. If the file does not exist, treat the lemma as **unseen** (the loop below will create the file on first append).
3. **Derive the state of `ask-then-execute`.** Each line is one append-only event; **the latest line for a given slug wins** (same derived-view principle as a status file: read the log, last entry per slug is the current state). Recognized states from the line's mode field:
   - `applica-sempre` (apply-always) → **approved**.
   - `no` (refused) → **declined**.
   - `una-volta` (just-this-once) → **not a stable state**: pure audit, counts as *not yet decided* on the next check, so re-explain.
   - no line for this slug → **unseen**.
4. **Branch on the state.**

   - **Unseen (or `una-volta` / no ledger):** run the four-step discovery loop **before** anything goes live (this lemma is `chiedi-prima` — consent precedes the publish):
     1. **Load** the lemma file `mhc-c/method/lemmi/ask-then-execute.md` (`Read`).
     2. **Explain it in plain language**, in the user's working language, leading with what it does *for* them: e.g. *"This is going on something other people will see, so before it goes live I'll show you what's ready and ask your go-ahead — I won't publish on my own. And once you say yes, I'll do the publishing myself rather than send you to press the button; then I'll check the live result. That way nothing reaches the public without your say-so, and you're not left doing the mechanical step."*
     3. **Ask**, surfacing three distinct choices (Salomone — never an undifferentiated block): **Apply always / Just this once / No, don't ask again.**
     4. **Register** the outcome by appending one line to the ledger (create the file with the header below if absent; `Bash mkdir -p` the folder first if it is missing), then proceed: save the draft, and follow the ask-then-publish flow when the user moves to go live.
   - **Approved (`applica-sempre`):** apply the lemma without re-explaining the principle — but because it is `chiedi-prima` and going live is hard to undo, **name the step as you reach it**, leaving the window open: e.g. *"This is ready and headed live, as we set up — here's the preview; may I publish it?"* This guards against a stale `applica-sempre` outlasting a change of mind.
   - **Declined (`no`):** do not impose the ask-then-publish gate and do not re-ask. Proceed the way the user prefers.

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
consent: <YYYY-MM-DD> <SID> | <lemma-slug> | <applica-sempre | una-volta | no> | scope:lemma | mhc-output | "<user's words, verbatim if short>"
```

**Harness join (dormant — do not build here).** This consent record is filesystem-only and stands on its own. A future MHC-H integration may seal each appended line server-side; until then there is no tamper-evidence — this is the standalone boundary, stated honestly, not a gap to patch in this skill. Reuse the same dormant try-import pattern already shipped in `mhc-place` Step 6 (`from mhc_harness_client import ...` → `except ImportError:` → silent filesystem-only): attempt it on append, skip silently if absent, never mention a server when the library is not installed. **What MHC-H aims to provide when available** (a signed, append-only consent chain) is a trajectory, **not** a capability that exists today — never tell the user "MHC-H guarantees this." Do not write `mhc_harness_client` or any harness code in this skill; the join is a sleeping hook only.

### Step 1 — adapt.md routing check (artifact skill contract, schema v1)

Read `adapt.md` frontmatter:

- **If absent or no frontmatter:** proceed with defaults (this skill enabled; writes to `drafts/` or `bozze/`).
- **If `skills.mhc-output: disabled`:** **refuse**. *"This project's `adapt.md` has disabled `/mhc-output` — primary outputs go to `<primary_output_location>`. Capture the work there instead, or use a different skill if appropriate."* Stop.
- **If `artifact_types.drafts: absent`:** refuse with the same routing pointer.
- **If `skills.mhc-output: redirected`:** use the redirected target path (declared in `routing_rules` or `.mhc-config.json` `folders.drafts`).
- **If frontmatter parses but validation fails:** stop, surface the error, suggest `/mhc-onboard`.

### Step 2 — Locate the content

The content is normally produced in conversation just before this skill is invoked. If the user invokes `/mhc-output` cold, ask: *"What content should go in the draft? (paste it, or describe what to include)"*

### Step 3 — Collect the metadata

Ask for each (accept concise answers):

- **Title:** short, describes the deliverable.
- **Draft type (`type` field in schema):** a short free-text label. Whatever fits the domain; one word when possible, hyphenate if needed. Examples:
  - Legal: `memo`, `brief`, `contract`, `opinion`, `pleading`
  - Engineering: `python-script`, `readme`, `config`, `claude-md`, `design-doc`, `api-spec`
  - Research: `paper`, `report`, `proposal`, `literature-review`
  - Writing: `article`, `chapter`, `pitch`, `essay`
  - Any other label that conveys meaning in the project's domain.
- **Upstream references (optional):** relative paths to the artifacts this draft flows from. Examples:
  - a PDL: `decision_log/prompt_development_logs/<date>_pdl_memo_<topic>.md`
  - a trace: `traces/<date>_trace_<topic>.md`
  - a prompt: `prompts/prompt_<topic>.md`
  - a note: `notes/<date>_note_<topic>.md`
  - If no upstream artifact exists, leave the field empty.

If the conversation already shows a PDL or trace that clearly led to this draft, propose it as a default and confirm with the user.

### Step 4 — Generate the filename

Slug format: `<YYYYMMDD>_draft_<short-slug>.md`. Example: `20260527_draft_memo_art13_<topic>.md`. Ask the user to confirm or edit.

### Step 5 — Assemble the file

Frontmatter (default schema):

```yaml
---
artifact_type: draft
type: <free-text label — see Step 3 examples>
title: <title>
project: <from .mhc-config.json project_name>
created: <today's ISO date>
session_id: <current SID>
references: <list, or [] if none>
metadata: <optional domain-specific map, or {} if none>
---
```

Followed by the content provided in Step 2.

If `adapt.md` declares a custom `content_schemas.output.fields`, render those fields in the frontmatter instead.

### Step 6 — Write to the primary-output folder

Use the path from `.mhc-config.json` `folders.drafts` (default: `drafts/` or `bozze/`). If the folder does not exist, create it with `Bash mkdir -p`. Use the `Write` tool to create the file.

### Step 7 — Confirm to the user

One-line confirmation: *"Draft saved: `drafts/<filename>` — referenced from <N> upstream artifact(s)."* (Or *"no upstream references"* if none.)

### Step 8 — Remind about the next link in the chain

If the draft is likely to be revised later, mention once: *"When you revise this, use `/mhc-modlog` so the revision decisions are recorded alongside the draft."*

---

## Rules

- **Never write to the primary-output folder except through this skill.** A plain `Write` into `drafts/` loses the frontmatter, the session link, and the upstream provenance. If you catch yourself about to `Write` into `drafts/`, invoke this skill instead.
- **Do not fabricate references.** Only list upstream artifacts the user names, or ones visible in the current conversation where the link is unambiguous.
- **Do not silently revise a draft.** If the user asks to edit an existing draft, use `/mhc-modlog` to capture the revision rationale. The capture can happen before, during, or after the edit — what matters is that it happens.
- **Decalogo intact.** Apollo (surface what the output assumes), Themis (name the authority that legitimates the output), Esdra (validate before saving).

---

*MHC-C `/mhc-output` — primary output capture, filesystem-only. Originally part of MHC-A framework (`MHC-A/skills/mhc-output/SKILL.md`), extracted + retrofitted to MHC-C 2026-05-27 (added content_schemas Step 0 with fallback default preserved; reframing MHC-A → MHC-C wording; no MCP changes — was already filesystem-only).*
