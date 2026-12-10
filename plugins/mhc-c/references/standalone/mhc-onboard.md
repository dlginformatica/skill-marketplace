# /mhc-onboard — MHC-C onboarding (standalone, filesystem-only)

Set up a project to use the MHC-C Core skill set. Detect the project's current state, preserve any pre-existing convention, and apply the appropriate flow.

MHC-C runs **filesystem-only**: no MCP server, no network. The session ID is generated locally (timestamp-based), conversations are kept locally, and everything stays on the user's machine. This skill produces `.mhc-config.json` (the project state file), `adapt.md` (the project adaptation), `CLAUDE.md` (Claude's auto-loaded context), and `methodology.md` (the artifact-model reference).

## Step 1 — Detect case

Check the project root. Signals can co-occur (hybrid). Use this table to classify:

| Condition | Case |
|---|---|
| No `.mhc-config.json`, no `adapt.md`, no CLAUDE.md, no artifact folders, no work files | **Case A: Greenfield** |
| Project content present (work files, folders) but no `.mhc-config.json` and no adapt.md | **Case B: Existing project, no MHC** |
| `CLAUDE.md` contains legacy MHC markers (`router.md`, `MHC-start`, `MHC-W-main`, `agents/`) OR `.claude/settings.local.json` contains MHC-W Python-hook entries OR `.mhc-config.json` version is pre-v5 | **Case C: Legacy MHC migration** |
| `adapt.md` present with substantial prose body (>20 lines) OR custom skills in `.claude/skills/` beyond the MHC-C core set OR non-standard artifact folder layout | **Case D: Pre-adapted project** |

Case A runs inline below. Cases B / C / D run through a unified 5-phase procedure (DETECT → EXTRACT → SYNTHESIZE → VALIDATE → WRITE) documented separately; for the purposes of this skill the high-level flow is: detect what's there, preserve it where preservable, surface the proposed config + adapt.md + CLAUDE.md, validate with the user (Rule 4 — Esdra), then write.

Announce which case was detected (Rule 1 — Gabriele) before proceeding.

---

## Case A — Greenfield

### Step A.1 — Language

Ask in all four languages simultaneously:

> "Which language would you like to use? / Quale lingua vuoi usare? / Quelle langue souhaitez-vous utiliser? / Welche Sprache möchten Sie verwenden?"

Accept the answer in any form ("italiano", "Italian", "it"). Normalize to the ISO code for the config (`en` / `it` / `fr` / `de`).

### Step A.2 — Project name

Ask: *"What's the project name? (used in artifact frontmatter — defaults to folder name)"*

### Step A.2b — Project nature

Ask: *"What is the nature of this project? Choose one (default: `design_workspace`):*
- *`design_workspace` — producing drafts, documents, memos, deliverables (default shape)*
- *`governance_portfolio` — organizational governance; decisions recorded per domain; no rolling drafts*
- *`research_workspace` — academic or applied research; traces and papers are primary*
- *`code_embedded` — methodology artifacts live inside a code repository*
- *`operational_tool` — minimal; Decalogo + CLAUDE.md only, no artifact folders*
- *`hybrid` — multiple sets combined (declare each via adapt.md)*

Record the answer as `project_nature`. This value drives the canonical `adapt.md` frontmatter and the `primary_output_location` default.

### Step A.3 — Create folders

Create core folders. Present the list to the user before creating (Rule 1 — Gabriele).

Use the localized names for the selected language.

**English (default):**
```
notes/
traces/
modlogs/
pdl/
prompts/
drafts/
conversations/
```

**Italian (`language = "it"`):**
```
note/
tracce/
registro_modifiche/
pdl/
prompt/
bozze/
conversazioni/
```

**French (`language = "fr"`):**
```
notes/
traces/
journal_modifications/
pdl/
prompts/
brouillons/
conversations/
```

**German (`language = "de"`):**
```
notizen/
spuren/
aenderungsprotokolle/
pdl/
prompts/
entwuerfe/
gespraeche/
```

Use `Bash mkdir -p` for each. Verify they exist.

**For `governance_portfolio` and `research_workspace`** (or `hybrid` opting in): MHC-C standalone does **not** create the governance triad (`STATE.md`, `decision_log.md`, `synthesis/`). That value-prop — cross-session memory + decision_log surfacing + open-tension tracking + audit chain — is the **MHC-H added value** (the git-native harness: the registry lives in the user's own workspace, a notary server witnesses its integrity by fingerprints alone). MHC-C Core can be used on a governance-nature project; the user is welcome to manually create `STATE.md` + `decision_log.md` + `synthesis/` and reference them, but the MHC-C skills will not automatically read, write, or surface those files (boundary: `mhc-status` does **not** read decision_log or synthesis even if they exist locally — see `MicheleLoi/MHC-H` for the full governance-aware experience).

### Step A.4 — Generate SID and write config

MHC-C uses a **local timestamp-based SID** — no server, no API call. Format: `SID-YYYYMMDD-HHMMSS` (e.g., `SID-20260527-102449`).

Compute the SID from the current local time (ISO format, no timezone — implementation: read system clock, strftime).

Build `.mhc-config.json`:

```json
{
  "project_name": "<project name>",
  "project_nature": "<nature>",
  "language": "<en|it|fr|de>",
  "transport": "filesystem",
  "current_session": {
    "id": "<SID>",
    "sid": "<SID>",
    "started_at": "<ISO timestamp>",
    "goal": "",
    "inputs": [],
    "artifacts_produced": []
  },
  "session_history": [],
  "folders": {
    "notes": "<notes/ | note/ | ...>",
    "traces": "<traces/ | tracce/ | ...>",
    "modlogs": "<modlogs/ | registro_modifiche/ | ...>",
    "pdl": "<pdl/>",
    "prompts": "<prompts/ | prompt/>",
    "drafts": "<drafts/ | bozze/ | ...>",
    "conversations": "<conversations/ | conversazioni/ | ...>"
  },
  "onboarding": {
    "completed": true,
    "completed_at": "<ISO timestamp>",
    "case": "A",
    "mhc_version": "MHC-C v0.1",
    "transport": "filesystem"
  }
}
```

Use the `Write` tool to create the file.

Also generate `session_topology.yaml` at the project root:

```yaml
current_session: <SID>
sessions:
  <SID>:
    started_at: <ISO timestamp>
    goal: ""
    inputs: []
    artifacts_produced: []
```

### Step A.5 — Create adapt.md (canonical form with content_schemas)

Write `adapt.md` (Write tool) with the canonical template. **This is the load-bearing piece for MHC-C: the `content_schemas:` block in the frontmatter is where the user's domain declares the form of each artifact type.** The defaults below preserve backward compatibility — they are the fields hardcoded as fallback in each capture skill.

Substitute values from Steps A.1 / A.2 / A.2b / A.4.

```markdown
---
artifact_type: project_adaptation
project_name: <project name>
project_nature: <project_nature from A.2b>
language: <language code>
primary_output_location: <drafts/ | bozze/ | _org/ | ...>   # derived from project_nature
schema_version: 1
artifact_types:
  drafts: <present|absent>     # present for design_workspace; absent for governance_portfolio / operational_tool
  notes: present
  traces: present
  modlogs: present
  pdl: <present|absent>
  prompts: <present|absent>
  conversations: present
skills:
  mhc-status: enabled
  mhc-trace: enabled
  mhc-note: enabled
  mhc-pdl: <enabled|disabled>
  mhc-modlog: enabled
  mhc-output: <enabled|disabled>    # disabled when primary output folder: absent
  mhc-onboard: enabled
  mhc-place: disabled    # opt-in via Step A.7 collaborative personalization
content_schemas:
  trace:
    fields: [insights, conceptual_map, formulations, open_questions, context_forward, warnings]
  note:
    fields: [topic, content, references]
  modlog:
    fields: [decision, rationale, files_touched, references]
  pdl:
    fields: [goal, audience, constraints, draft_outline]
  output:
    fields: [type, references, metadata]
  onboard:
    fields: [project_name, project_nature, language]
migration_provenance:
  from_case: A
  source_files_processed: []
  source_files_preserved: []
  source_files_archived: []
  source_files_discarded: []
  migration_timestamp: <ISO now>
  backup_location: null
---

# Project Adaptation — <project name>

## Language

Language: <user's choice>

## File Locations

| File | Path |
|------|------|
| Config | `.mhc-config.json` |
| Topology | `session_topology.yaml` |

## Folder Mappings

| Artifact type | Folder |
|---------------|--------|
| Notes | `<notes/ | note/ | ...>` |
| Traces | `<traces/ | tracce/ | ...>` |
| Modification logs | `<modlogs/ | registro_modifiche/ | ...>` |
| PDLs | `<pdl/>` |
| Prompts | `<prompts/ | prompt/>` |
| Drafts | `<drafts/ | bozze/ | ...>` |
| Conversations | `<conversations/ | conversazioni/ | ...>` |

## Content schemas — how to customize

The `content_schemas:` block in the frontmatter above declares, for each artifact type, the list of fields that the capture skill assembles. These are the **defaults shipped with MHC-C** (the same fields each capture skill uses as fallback when no `content_schemas` block is present).

You can **edit** the fields for any type in this project — the matching skill will read your override and use it. For example, to make `trace` clinical instead of dialectical:

```yaml
content_schemas:
  trace:
    fields: [presenting_problem, history, examination, assessment, plan]
```

The skill protocol stays universal; the schema belongs to the domain.

## Methodology

See `methodology.md` for the artifact-model reference (how traces, PDLs, drafts, modlogs, and notes relate).

---
*MHC-C — Project adaptation v0.1 — generated <today's ISO date>*
```

For non-default project natures (`governance_portfolio`, `research_workspace`, etc.): omit folder rows that don't apply on disk; set the matching `artifact_types.<key>: absent` and `skills.mhc-<skill>: disabled` in the frontmatter; set `primary_output_location` to the correct folder.

### Step A.5.5 — Seed the situational-lemma index (`method_lemmas:`)

The method splits into an always-on nucleus (the Decalogo + the Tier-0 lemmas, written into `CLAUDE.md` at Step A.6) and a larger set of **situational lemmas** that stay out of context until a trigger matches. The discovery-and-consent loop (`mhc-c/method/_loop.md`) needs an **index** of those situational lemmas — the always-loaded catalog that says, for each one, *what its triggers are* and *where its full text lives* — so it can recognize a lemma before reading its body, the same way a skill is recognized from its `description` before its `SKILL.md` body is read. That index is a `method_lemmas:` block in `adapt.md` frontmatter, parallel to `content_schemas:`.

Build it from the canon, do **not** hand-author it:

1. List the lemma files in `mhc-c/method/lemmi/` (use `Glob` / `Bash ls`).
2. For each file, read **only its frontmatter** and keep the ones with `tier: 1`. (The `tier: 0` lemmas are the always-on nucleus — they go into `CLAUDE.md` at Step A.6, not into this index.)
3. For each `tier: 1` lemma, emit one entry under `method_lemmas:` carrying: its `slug`; its `triggers` (verbatim from the lemma's `description:` field — these are the natural-language triggers the loop matches against); the relative `lemma` path to the file; and an empty `consent:` field (the running consent state is derived from the consent ledger, not stored here — the index only records that the lemma *exists* and how to recognize it).

Add the assembled block to the generated `adapt.md` frontmatter, immediately after `content_schemas:` and before `migration_provenance:`. Shape (the 14 `tier: 1` lemmas shipped today — re-derive the list from the files at write time, don't trust this enumeration if the canon has changed):

```yaml
method_lemmas:
  ask-then-execute:
    triggers: "I'm about to publish to a live, user-visible asset | the changes are ready and I want to push them live | I'm tempted to auto-publish without explicit permission | I want to ask the user to click publish themselves | I'm sending an email, posting publicly, or updating a live page"
    lemma: mhc-c/method/lemmi/ask-then-execute.md
    consent:
  coherence-not-addenda:
    triggers: "I need to correct a document that's already written | I'm tempted to add an 'Update:' note or a revision-history block | the user asked me to fix one point in a longer document | I'm about to append an errata instead of rewriting | a framing change in one section affects others"
    lemma: mhc-c/method/lemmi/coherence-not-addenda.md
    consent:
  commit-before-authority-edit:
    triggers: "I'm about to edit a document that other documents depend on | I'm overwriting a spec or a decisions log | the working tree is dirty and I want to change an authority file | I'm about to rewrite a governing document | the project isn't under version control yet and I'm editing something important"
    lemma: mhc-c/method/lemmi/commit-before-authority-edit.md
    consent:
  compression-preservation:
    triggers: "I'm about to compress a long document to make it readable | the user asked me to trim a file that's gotten too long | I'm removing detail that only lives in raw sources | I'm shortening a diagnostic line that points to a specific cause | I want to drop historical detail from a living document"
    lemma: mhc-c/method/lemmi/compression-preservation.md
    consent:
  decalogo-canon-language:
    triggers: "I'm writing or restating the Decalogo in another language | I'm changing the canonical text of a principle | I'm creating a translated version of the Three Principles or Seven Rules | I'm unsure which language version is the source of truth | I'm propagating a Decalogo change to a translated surface"
    lemma: mhc-c/method/lemmi/decalogo-canon-language.md
    consent:
  delegate-investigation:
    triggers: "the next question needs me to read or search more than a few files | I'm about to grep a whole codebase to understand how something works | I need to trace where a constant or rule is wired | I'm exploring a directory tree to answer a question | I'm about to run a third file search in the same turn"
    lemma: mhc-c/method/lemmi/delegate-investigation.md
    consent:
  dont-import-superseded-constraints:
    triggers: "I'm reconsidering a major structural or strategic choice | I'm tempted to cite an old plan's rule as binding in a new discussion | a constraint comes from the very pivot we're now rethinking | I'm framing a question as 'X violates rule Y from doc Z' | I'm deciding whether a past constraint still applies"
    lemma: mhc-c/method/lemmi/dont-import-superseded-constraints.md
    consent:
  dont-verify-page-from-text-only:
    triggers: "I need to check whether a web page looks right or is unstyled | I'm about to declare a page 'fine' based on a text fetch | the question is about colors, layout, or whether an element rendered | I fetched the page as markdown and want to judge its appearance | I can't open a rendered browser view of the page"
    lemma: mhc-c/method/lemmi/dont-verify-page-from-text-only.md
    consent:
  inline-updates:
    triggers: "I just noticed a document references a file that was deleted | I found a spec that contradicts itself mid-work | a behavior changed but a doc still describes the old behavior | I'm tempted to flag a cleanup item for later instead of fixing it | I spotted a stale reference while doing something else"
    lemma: mhc-c/method/lemmi/inline-updates.md
    consent:
  no-duplication:
    triggers: "I'm about to restate a position that's authoritative somewhere else | I want to copy pricing or a decision into an operational doc | I'm mixing historical context with current operational content | I found a reference that duplicates another file's authority | I'm tempted to copy instead of linking to the source"
    lemma: mhc-c/method/lemmi/no-duplication.md
    consent:
  one-problem-per-file:
    triggers: "I'm working through an open tension or dialectical question | a related but distinct tension surfaced while working on one | I'm tempted to resolve two topics in the same file | I'm opening a synthesis or tension document | the discussion is drifting into a second problem"
    lemma: mhc-c/method/lemmi/one-problem-per-file.md
    consent:
  principle-not-operationalization:
    triggers: "I'm citing or restating a Decalogo principle in copy or a doc | I'm tempted to bake an operational cadence into a principle's definition | I'm about to paraphrase a principle instead of quoting it | I want to fold a corollary of one principle into another's text | I'm writing a procedural rule that belongs outside the principle's prose"
    lemma: mhc-c/method/lemmi/principle-not-operationalization.md
    consent:
  save-where-youll-find-it:
    triggers: "I'm about to save a durable artifact and need to pick a location | I'm choosing a folder or path for a file | the user said 'where should I save this' | I'm tempted to dump this somewhere I'll have to grep for later | I'm deciding where a piece of important knowledge should live"
    lemma: mhc-c/method/lemmi/save-where-youll-find-it.md
    consent:
  state-is-derived-view:
    triggers: "the user asked me to keep a file with the project's current state | I'm starting a session and need to figure out where things stand | I'm tempted to keep a status doc in sync mid-session | I'm wrapping up and want to update the state file from memory | I need to reconstruct what's true now from the durable records"
    lemma: mhc-c/method/lemmi/state-is-derived-view.md
    consent:
```

The block is the always-loaded catalog the discovery loop reads at session start; the lemma bodies are read on demand only when a trigger matches. Leaving `consent:` empty is correct — the live consent state is derived from the append-only consent ledger (latest line per lemma wins), never duplicated into this authority file.

### Step A.6 — Create CLAUDE.md (read-from-canon — do NOT hand-write the Decalogo)

Assemble the generated `CLAUDE.md` from the method canon. The Decalogo and the always-on lemmas are **not** hardcoded here — read them from `mhc-c/method/` and copy them in, so there is a single source of truth and no inline duplication to drift.

Before writing, read:

1. **`mhc-c/method/decalogo.md`** — the single source for the Three Principles + Seven Rules. Copy the Decalogo text from there into the generated `CLAUDE.md` (the two heading sections and the ten entries, verbatim). Do not paraphrase, do not re-author from memory — `decalogo.md` is canon, `CLAUDE.md` is a downstream copy.
2. **The `tier: 0` lemma files in `mhc-c/method/lemmi/`** — read each one's frontmatter (keep `tier: 0`) and its H1 title line. These are the always-on nucleus: the rules that apply at every message and cannot wait for a trigger. Render them in a new `## How I work with you` section, **one line each** — the lemma's statement plus its cue, taken from the H1 title line (e.g. `# Plain language — speak to the user in plain words`). **No** Why / How / detection-cue prose: the full text stays in the lemma file, on demand. Re-derive the list from the files at write time.

Then write `CLAUDE.md` (Write tool) — but do not write yet: the write is gated (see Step A.6.2 below). The assembled content has this shape:

```markdown
# <project_name>

## Session start

After opening Claude Code on this project, type `/mhc-status` to orient yourself — see SID, goal, recent session history, current adaptation. Triggered organically when you ask "cosa facciamo oggi" / "a che punto siamo" / "dove eravamo rimasti" / "stato del progetto" / "what is the state" / "where were we" / "orient me".

After orientation, read `adapt.md` if not already loaded — it is this project's behavioural-rules authority and declares the content_schemas the capture skills use, plus the `method_lemmas:` index of situational rules.

Read the method nucleus in `mhc-c/method/` — start with **`mhc-c/method/_loop.md`** (the discovery-and-consent loop: how situational rules are recognized, explained, consented to once, and applied thereafter). `_loop.md`, the Decalogo, and the always-on lemmas below are the always-on nucleus; the situational lemmas indexed in `adapt.md` (`method_lemmas:`) are read on demand from `mhc-c/method/lemmi/` when their trigger matches.

## The Decalogo — Three Principles + Seven Rules

<Copy the Decalogo here verbatim from `mhc-c/method/decalogo.md` — the lead sentence, the `### The Three Principles (epistemic foundations)` list, and the `### The Seven Rules (operational discipline)` list. Source of truth is decalogo.md; this is a downstream copy.>

## How I work with you

The Decalogo is the foundation; these are the always-on working rules that follow from it. They apply at every message — I don't ask permission for them (adopting MHC-C accepted them). Other, situational rules reveal themselves one at a time when they become relevant — the loop in `mhc-c/method/_loop.md` explains and asks the first time each one fires. The lines below come from the `tier: 0` lemma files in `mhc-c/method/lemmi/`; their full text (the why and the how) lives there, read on demand.

<One line per `tier: 0` lemma — the statement + cue from each lemma's H1 title line, e.g.:>
- **Plain language** — speak to the user in plain words.
- **No internal shorthand** — name the thing before any label, code, or ID.
- **One thing per turn** — one decision in front of the user at a time.
- **Never approve an unseen artifact** — don't ask the user to sign off on something they haven't looked at.
- **Benefit before mechanism** — say what the reader gets, then how it works.
- **Importance vs urgency** — keep them separate; never collapse them into one word.
- **The principal decides** — hand real open questions back to the user, don't close them yourself.
- **Don't take purely technical questions to the user** — choose sensible defaults; surface only product/UX/privacy/business trade-offs.
- **Translate sub-agent reports** — don't pass another agent's jargon through to the user.
- **Authority discipline** — work from the source, not from memory or from the code.
- **Top-down execution** — settle the source of truth first, then cascade downward.
- **Technical honesty** — every claim must match what the thing actually does.
- **Minimal construction cost** — don't over-prepare; build on reversible assumptions with a known fallback.

(The exact set and wording above is illustrative — re-derive it from the `tier: 0` lemma files at write time. Posture lemmas in this set — authority-discipline, top-down-execution — carry a standalone-vs-harness honesty note in their full text; the one-liner here states the behavior, the lemma file states the limit.)

## Methodology

The artifact model — how traces, PDLs, drafts, modlogs, and notes relate — lives in `methodology.md`. Read it once; refer back when creating or editing any artifact. **The `SKILL.md` for each artifact type is its authoritative specification** — read it directly, don't infer format from existing files.

## Available skills

`/mhc-status`, `/mhc-trace`, `/mhc-note`, `/mhc-pdl`, `/mhc-output`, `/mhc-modlog`, `/mhc-onboard`, `/mhc-place` *(opzionale — si attiva in onboarding, Step A.7)*

---
*MHC-C — Core skills for Claude Code (filesystem-only, no MCP server)*
```

### Step A.6.2 — Consent gate on the foundation (Rule 4 — Esdra) — Greenfield

**Do not `Write` the assembled `CLAUDE.md` yet.** The Decalogo plus the always-on lemmas are the foundation the whole method rests on — accepting them is a real act of consent, not a silent default. A user must not "adopt ten principles" without a conscious gate. So, exactly as Cases B / C / D gate the proposed `adapt.md` at their VALIDATE phase, Case A gates the generated foundation here.

Show the user the assembled `CLAUDE.md` — in particular the Decalogo and the `## How I work with you` section — and present an **Approve / Edit / Cancel** choice (Rule 4 — Esdra; Rule 2 — Salomone: three distinct options, not a block). Plain-language framing, localized to the language picked at A.1, for example:

> "Before I save it: here's the foundation this project will run on — ten principles I'll always follow, and a short list of working rules that follow from them. Take a look. Other rules will introduce themselves one at a time, later, only when they're relevant — and I'll ask you each first time. But these always-on ones I'd like you to see and accept now.
> **Approve** — save it as is.
> **Edit** — tell me what to change first.
> **Cancel** — don't set this up."

Wait for an explicit response (Rule 1 — Gabriele). Then:

- **Approve** → `Write` the `CLAUDE.md`.
- **Edit** → apply the requested change, show the result again, re-ask. (Do not edit `mhc-c/method/decalogo.md` or the lemma canon — those are the shared source; a project-specific framing change lives only in this project's generated `CLAUDE.md`.)
- **Cancel** → leave the project untouched; do not write `CLAUDE.md`. Report that setup was stopped at the foundation gate.

Only after Approve does the skill proceed to write `CLAUDE.md` and continue to Step A.6.5.

### Step A.6.5 — Create methodology.md

Write `methodology.md` (Write tool) with the MHC-C artifact-model reference:

```markdown
---
artifact_type: methodology
document: MHC-C — Methodology and Artifact Model
project: <project_name>
describes: The mental model for MHC-C artifact types; the authoritative-spec status of SKILL.md files
created: <today's ISO date>
---

# MHC-C — Methodology

## The mental model

MHC-C artifacts are a **chain of reasoning that makes a project auditable back to its origin**.

The deliverable alone isn't enough. For work that matters — legal, consulting, engineering, research — what counts is that a future reader (you next month, a colleague, an auditor) can walk back from the output and reconstruct *why it looks the way it does*. Each artifact type captures a moment in that reconstruction.

## The artifact types

### Primary outputs — what you are making

**`<drafts/ | bozze/>`** — the primary outputs of the project: whatever you are producing. Domain-dependent: memos, briefs, opinions in legal work; scripts, READMEs, design docs, config files in engineering; papers and reports in research; articles and chapters in writing. Use `/mhc-output` to save one with structured metadata; never `Write` directly into the primary output folder.

### Exploration and specification — what feeds a primary output

**`<notes/ | note/>`** — quick captures, research, reference material. Use `/mhc-note`.

**`<traces/ | tracce/>`** — crystallized thinking after exploratory sessions. Use `/mhc-trace`.

**`<pdl/>`** — PDLs documenting **what** a draft should contain. Use `/mhc-pdl` — while drafting the prompt, or retrospectively.

**`<prompts/ | prompt/>`** — finished AI prompts derived from a PDL.

### Revision — what records changes to a primary output

**`<modlogs/ | registro_modifiche/>`** — revision decision logs for edits to drafts or prompts. Use `/mhc-modlog`. Drafts do not change silently.

### Auto-managed

**`<conversations/ | conversazioni/>`** — exported session conversations.

## How the artifact types relate

- A *trace* explores a question; it may lead to a *PDL* that specifies what to generate; the PDL produces a *prompt*; the prompt yields a *draft* (primary output).
- A *note* is lightweight — reference material, an idea, a discovery. It may become any of the above, or stay as-is.
- A *modlog* documents what changed in a draft and why. It can be written before, during, or after the edit — the capture matters, the order doesn't.

Not every draft has a trace and a PDL upstream. Ad-hoc drafts are fine. But the chain exists when you need it, and making it explicit in the `references:` field keeps the provenance auditable.

## The single question this model answers

*Can a cold reader, opening the project six months from now, reconstruct why the deliverable looks the way it does?*

If yes, the methodology is working. If no, something in the chain is missing or broken — that is where to look.

## Skills are the specifications

The `SKILL.md` for each artifact type is the **authoritative specification** for that type. Before creating or editing a trace, PDL, note, draft, modlog, or prompt, read the relevant `SKILL.md` directly. Do not infer the format from existing files — they may be incorrect.

## Emergent capture skills

MHC-C ships a small core: it does not anticipate every artifact type a domain might need. As your work accumulates, you may notice recurring patterns the core skills don't capture — recurring revision motifs across modlogs, reusable guidance crystallizing from traces, structured input formats your prompts keep using.

When that happens, you can ask the assistant: *"write me a [topic] skill"* — and the assistant will scaffold a domain-specific capture skill into this project's `.claude/skills/`. The scaffolded skill follows the same protocol as the core ones:

- **Frontmatter**: `name`, `description`, `when_to_use`, `allowed-tools`
- **Source**: which artifact type(s) the skill reads (e.g., modlogs, traces, PDLs)
- **Output schema**: a `content_schemas`-compatible field list the skill assembles, declared in `adapt.md` under `content_schemas.<new_type>`
- **Feeds into**: when applicable, an explicit `feeds_into` field declaring downstream artifacts the new capture informs (other PDLs, guidance documents, drafts) — not every domain will need this
- **Validation flow**: Apollo + Esdra — surface the assembled artifact to the user, validate before saving

The scaffolded skill is **yours, not MHC-C's** — it lives in your project's `.claude/skills/`, not in the MHC-C repo. The same logic applies to other emergent needs: if you find yourself manually shaping a repeated artifact, ask the assistant to formalize it into a skill.

This pattern is the deliberate counterpart to MHC-C's minimalism: the Core stays small, the domain grows the skill set organically.

## Content schemas — universality + configurability

Each capture skill (`mhc-note`, `mhc-trace`, `mhc-modlog`, `mhc-pdl`, `mhc-output`) reads `content_schemas.<type>.fields` from `adapt.md` frontmatter. If declared, the skill uses those fields. If absent, the skill falls back to its hardcoded default (preserving backward compatibility).

This pattern lets you reshape the **content** of each artifact type per project without forking the skill itself. The skill is universal — the protocol is invariant (read config, surface choices, assemble typed object, validate with user, write). The schema is domain-owned — the fields belong to the way of thinking of *this* project's work.

To customize: edit the `content_schemas:` block in this project's `adapt.md`. To roll back to defaults: delete the block (the fallback hardcoded in each skill takes over).

## Boundaries of MHC-C (vs MHC-H)

MHC-C is the **standalone Core**: capture skills (note, trace, modlog, pdl, output, onboard) + light orientation (status) + filesystem-only operation. No server, no network, no cross-session memory beyond what `.mhc-config.json` records locally, no audit chain, no decision_log surfacing, no open-tension tracking.

For the **governance value-prop** — cross-session memory, append-only audit chain, surfacing of open contradictions, drift detection against immutable sources, external tamper-evidence — see `MicheleLoi/MHC-H` (in development). MHC-H is git-native: the governance memory lives as a git registry in the user's OWN workspace (append-only decision journal, one file per session, STATE reconstructed at each opening, tension registry); only fingerprints reach a notary server that witnesses the registry's integrity — never the content. It ships the two loop skills `/mhc-start` and `/mhc-end`; the capture skills stay in MHC-C.

If a project needs **governance triad** (STATE.md + decision_log + synthesis), it can scaffold those files manually and use MHC-C's capture skills to write into them. But MHC-C's `mhc-status` does **not** read or surface decision_log / synthesis content — that surfacing is the unlock of MHC-H.
```

### Step A.7 — Collaborative methodology personalization (opt-in)

After the static `methodology.md` is written, propose a brief structured conversation that personalizes it and activates the placement skill `mhc-place`. The personalization is **opt-in** — the user can defer and start capturing immediately.

#### Announce (Rule 1 — Gabriele)

Say (localized to the language picked at A.1):

> "Setup base completato. Ho 3 brevi domande sul tuo lavoro reale (~10 min): personalizzo la metodologia e attivo la skill di placement nelle scelte che ti tornano. Vuoi farle adesso, o cominciamo a catturare e le facciamo dopo? (Quando vuoi, puoi dirmi *'personalizza la metodologia'*.)"

EN equivalent: *"Base setup done. I have 3 short questions about your actual work (~10 min): I'll personalize the methodology and activate the placement skill based on your answers. Want to do it now, or shall we start capturing and do it later? (Anytime, you can say 'personalize the methodology'.)"*

FR/DE equivalents at runtime.

Wait for user response.

#### Path "defer" (user skip)

Triggers: any of `no`, `dopo`, `skip`, `later`, `non adesso`, `no thanks`, `non maintenant`, `nicht jetzt`, equivalents.

Action:
- Append a single line to `adapt.md` `migration_provenance.notes` (or create the field if absent): `"Step A.7 deferred at onboarding — user opted to start capturing first. mhc-place left disabled."`
- Proceed directly to Step A.8 (the renumbered backup step).

#### Path "accept" (user agrees)

Triggers: any of `sì`, `si`, `yes`, `oui`, `ja`, `fai`, `vai`, `ok`, `go`, equivalents.

Proceed through A.7.1 → A.7.5.

##### A.7.1 — Domain framing

Ask: *"In una frase, che tipo di lavoro vai a fare in questo progetto? (un caso legale, un paper accademico, un design tecnico, un memo strategico, una ricerca, altro)"*

EN: *"In one sentence, what kind of work are you doing in this project? (a legal case, an academic paper, a technical design, a strategic memo, research, other)"*

Record the user's domain string verbatim (will go into the methodology.md addendum).

##### A.7.2 — Capture explanations with contextual examples

Walk through the enabled capture skills (read `adapt.md` `skills:` block → only present skills marked `enabled`). For each, give a 1-line explanation AND ONE concrete example tailored to the user's domain. Examples for the 7 core skills (translate at runtime):

- `/mhc-note` — quick capture of an idea, fact, or reference
  - Domain example legale: una sentenza utile trovata scorrendo gli atti del caso
  - Domain example ricerca: un paper rilevante incrociato in lettura
  - Domain example tecnico: un'osservazione su un bug visto in produzione
- `/mhc-trace` — crystallize thinking after exploratory conversation
  - Domain example legale: l'idea di una linea difensiva emersa parlando con il modello
  - Domain example ricerca: l'argomento centrale di un paper dopo brainstorming
  - Domain example tecnico: l'architettura di una feature emersa dopo design dialogue
- `/mhc-modlog` — revision decision log
  - Domain example legale: motivazioni di edit a un atto procedurale
  - Domain example ricerca: motivazioni di rewrite di una sezione
  - Domain example tecnico: motivazioni di refactor di un modulo
- `/mhc-pdl` — what to generate (before the prompt)
  - Domain example legale: brief che descrive cosa l'atto deve contenere
  - Domain example ricerca: brief che descrive cosa la sezione X deve contenere
  - Domain example tecnico: spec che descrive cosa il modulo X deve fare
- `/mhc-output` — primary deliverable with metadata + references upstream
  - Domain example legale: l'atto consegnato al cliente
  - Domain example ricerca: il paper consegnato al journal
  - Domain example tecnico: il modulo deployato in produzione
- `/mhc-status` — orient at session start
- `/mhc-onboard` — questo, lo stai facendo ora

Skip skills disabled in adapt.md for this project_nature (es. `mhc-output` per `governance_portfolio`).

Adapt the examples to the user's actual domain string from A.7.1. If the domain is unfamiliar/idiosyncratic, give generic examples but make them concrete (not abstract).

##### A.7.3 — Propose emergent-pattern skills

Based on the domain declared in A.7.1, propose 1-2 emergent-pattern skill candidates the user might want LATER when their captures accumulate enough material. Be explicit that these skills are NOT scaffolded now — they are emergent (write them when modlogs show recurring motifs, not cold).

Examples per domain:

- **legale**: *"Quando i tuoi modlog di un caso reale mostreranno motivi ricorrenti, potrei scriverti una skill `/mhc-case-summary` che li distilli in linee guida riusabili per casi futuri simili. Te la ricordo via tip in Step A.9 — chiedimi tu quando il momento è maturo."*

- **ricerca / accademico / paper**: *"Quando i tuoi modlog di revisione di paper mostreranno pattern ricorrenti, potrei scriverti una skill `/mhc-pattern-summary` che li distilli in section guidance per i prossimi paper. Idem — skill emergente, te la scrivo quando dirai."*

- **engineering / tecnico / code**: *"Quando i tuoi modlog di refactor mostreranno pattern ricorrenti, potrei scriverti una skill `/mhc-refactor-pattern` che li distilli in design principle riusabili. Skill emergente — su tua richiesta."*

- **altro / non specificato / hybrid**: *"Quando i tuoi modlog mostreranno motivi ricorrenti, posso scriverti una skill capture su misura del tuo dominio. Te la ricordo via tip in Step A.9."*

This is a conversation, not a script. If the user has a different idea or wants to riff on the proposal, follow their lead. Record what was proposed (will go into the methodology.md addendum).

##### A.7.4 — Placement choices (mhc-place activation + threshold)

Explain `mhc-place` in 2-3 sentences:

> *"C'è una skill `mhc-place` (di default disattivata) che applica il loop 'salva dove lo cercherai'. Al momento di salvare un artefatto senza tipo canonico (es. una nota di workflow operativo, un riferimento a credenziali, un'osservazione che esula da note/trace/modlog), simula 'dove cercherei IO questo nelle prossime sessioni?', propone il percorso più visibile che lo conterrebbe, e logga la previsione in `placement_log.md`. Quando ti accorgi di aver cercato con grep o export per ritrovare qualcosa di importante, è un fallimento di recupero — la skill lo segnala come segnale di rumore della routing rule."*

Ask: *"Vuoi attivarla? (sì/no/dopo)"*

- **no/dopo** → record "deferred" in addendum, skip A.7.5 activation portion.
- **sì** → proceed to threshold parametrization:

  *"Una scelta sul comportamento della skill: quando il tier previsto è Tier 2, vuoi che ti proponga **sempre** anche un pointer Tier 1 (riga in `STATE.md` o equivalente authority file)? — più cauto, non perdi nulla, qualche pointer in più. **Oppure solo quando l'artefatto Tier 2 ha urgenza Tier 1** — più Ockham, zero rumore, accetti che alcuni artefatti vivano solo in tier 2.*
  
  *Default raccomandato: 'sempre quando ≥2' per i primi 3 mesi (impari quando hai davvero bisogno del pointer); poi puoi cambiare in 'contestualmente' editando il config."*
  
  Record threshold = `always_when_geq_2` | `contextual_only`.

##### A.7.5 — Write personalized addendum + activate

Operations to perform (in this order):

1. **Append addendum to `methodology.md`**, before the trailing `---` line. Format:

   ```markdown
   ---
   
   ## Personalizzazione — <today's ISO date> SID-<current SID>
   
   **Dominio dichiarato**: <user's domain string from A.7.1>
   
   **Pattern skill emergenti candidate** (da scrivere quando i modlog mostrano ricorrenze, non a freddo):
   - `/mhc-<proposed-skill-name-1>` — <one-line description from A.7.3>
   - `/mhc-<proposed-skill-name-2>` — <one-line description from A.7.3 if 2nd was proposed>
   
   **mhc-place attivata**: <sì | no (deferred)>
   
   **mhc-place — soglia pointer Tier 1**: <always_when_geq_2 | contextual_only | n/a (skill not activated)>
   ```

   Localize the section title + field names to the language picked at A.1 (`## Personalisierung`, `## Personnalisation`, `## Personalization`, etc.).

2. **If `mhc-place` activated**: edit `adapt.md` `skills:` block to flip `mhc-place: disabled` → `mhc-place: enabled`. Append at the same indentation level the comment `# enabled via Step A.7 SID-<current SID>` after the value, optional.

3. **If `mhc-place` activated**: edit the project's `CLAUDE.md` `## Available skills` line — remove the `*(opzionale — si attiva in onboarding, Step A.7)*` marker after `/mhc-place` (or its localized equivalent), so the loaded-context file reflects that the skill is now active in this project. If the marker text was localized at A.6 write-time, match and strip whatever optional-marker was actually written.

4. **If `mhc-place` activated**: add to `adapt.md` after the `content_schemas:` block:

   ```yaml
   mhc_place_config:
     pointer_tier1_threshold: <always_when_geq_2 | contextual_only>
   ```

5. **If `mhc-place` activated**: create `placement_log.md` at the project root (or in `notes/methodology/` if that folder exists per project layout — match the convention used by the staging skill).

   Initial content:
   ```markdown
   # Placement log
   
   Append-only log of mhc-place predictions. Each line: `placement: <artifact-path> tier:<N> pointer:<yes|no> rationale:<one-line>`
   
   ---
   ```

6. **Confirm to user**:
   - mhc-place attivata: *"Methodology personalizzata + mhc-place attivata + placement_log.md creato. Puoi usare `/mhc-place` per qualunque artefatto senza tipo canonico."*
   - mhc-place deferred: *"Methodology personalizzata. Per attivare la skill di placement quando vuoi, dimmi 'attiva mhc-place'."*

Proceed to Step A.8 (backup).

### Step A.8 — Safe-overwrite backup (optional)

Ask: *"Should I keep a backup of every file before I change it? (uses local git — backups stay on your computer, no network)"*

On yes:
1. `Bash git -C "<project root>" init`
2. Create `.gitignore` in the project root (include `.mhc-config.json` and any sensitive folders)
3. `Bash git -C "<project root>" config user.name "Project User"`
4. `Bash git -C "<project root>" config user.email "user@local"`
5. `Bash git -C "<project root>" add -A`
6. `Bash git -C "<project root>" commit -m "Initial commit: MHC-C onboarding"`

On no: add `"git_repo": false` to config.

Skip silently if `.git` already exists at the project root.

### Step A.9 — Confirm

Tell the user:
- Folders created
- SID assigned (`<SID>`)
- `.mhc-config.json` + `adapt.md` + `CLAUDE.md` + `methodology.md` written
- 7 core MHC-C skills enabled by default — invoke any of them with `/mhc-<skill>`. mhc-place is opt-in (activated via Step A.7 conversation; ask anytime to activate it)
- To customize artifact content: edit `content_schemas:` in `adapt.md`
- To orient at next session: type `/mhc-status`, or just say "cosa facciamo oggi" / "where were we"

Then add this reminder:

> **Tip — browse your artifacts:** [Obsidian](https://obsidian.md) is a free markdown viewer and knowledge base app. All MHC-C artifacts are plain markdown — open your project folder in Obsidian and every note, trace, and conversation becomes navigable and linkable. Download free at obsidian.md.

> **Tip — emergent capture skills:** when your modlogs start to show recurring revision motifs you'd want to distill into reusable guidance, ask me at any time *"write me a pattern-summary skill"* and I'll scaffold one for your domain (lightweight, fits your existing artifact types). MHC-C ships small intentionally; domain-specific capture skills emerge from your work, not before it.

---

## Cases B / C / D — unified procedure (5-phase)

These cases (and any hybrid combination) run a 5-phase unified procedure:

1. **DETECT** — build a detection state YAML block (scan `.mhc-config.json`, `adapt.md`, `CLAUDE.md`, `.claude/skills/`, artifact folders, legacy markers). Surface the YAML verbatim. Classify case(s). Infer `project_nature` with rationale. Ask the user to confirm or edit.

2. **EXTRACT** — per source, preserve usable content / mark discardable. Build the `extracted` structure.

3. **SYNTHESIZE** — build the canonical `adapt.md` from preserved content + defaults. Populate frontmatter from detection + extraction + inferred project_nature. Populate body from preserved prose sections. **For Cases B / C / D where `content_schemas:` is not already declared, write the defaults block** (same as Step A.5) so the capture skills work out of the box.

4. **VALIDATE** — present (a) proposed `adapt.md`, (b) source→destination diff, (c) discarded list, (d) **Approve / Edit / Cancel** prompt. **Rule 4 — Esdra.** Do not write without explicit approval.

5. **WRITE** — after approval, in strict order:
   - Create `.adapt-migration-backup-<YYYY-MM-DD>/` (append `-N` if exists)
   - Move archivable sources into the backup
   - Write `adapt.md`
   - Update `.mhc-config.json` onboarding block (`case`, `project_nature`, `migrated_at`, `backup_location`)
   - Regenerate `CLAUDE.md` from Step A.6 template if legacy / missing
   - Write `methodology.md` if absent (Step A.6.5)
   - Consistency-check the written adapt.md (YAML parses, paths exist, `project_nature` valid)
   - Report to user: cases, files archived, skills enabled, primary output location.

### Case-specific notes inside the unified flow

- **Case B (no prior MHC):** typically no backup needed (no MHC-era sources to archive). Existing project content (drafts/, README.md, folder layout) still drives project_nature inference. `migration_provenance.from_case: B`, `backup_location: null` if nothing archived.

- **Case C (legacy MHC):** always archives the legacy `CLAUDE.md`, the legacy `.claude/settings.local.json` (or relevant excerpt), and any pre-v5 `.mhc-config.json` fields. Clean MHC-W Python hooks out of `settings.local.json`. Regenerate `CLAUDE.md` from the current template. `migration_provenance.from_case: C`.

- **Case D (pre-adapted):** preserve `.claude/skills/<custom_skill>/SKILL.md` directories untouched — do NOT archive, do NOT overwrite. List them in the canonical `adapt.md` body under `## Custom skills`. Archive only the old `adapt.md` (after extracting its prose into the new canonical form). `migration_provenance.from_case: D`.

- **Hybrid:** run extraction for every applicable source; produce a single canonical `adapt.md`; `migration_provenance.from_case: "B+D"` (or similar concatenation).

### Failure modes

- **User declines at VALIDATE:** leave project untouched. No backup created. No changes.
- **WRITE fails partway after archive:** report to user. Backup folder contains archived sources — recovery is manual. Do not attempt auto-rollback.
- **Consistency check after WRITE reports problems:** report to user; suggest `/mhc-onboard` re-run or manual correction.

---

## After onboarding

Hand back to normal session work. Remind the user once more: **type `/mhc-status` at the beginning of every future Claude Code session** (or just say "cosa facciamo oggi" — the skill is triggered organically by orientation prompts).

---

*MHC-C `/mhc-onboard` — project bootstrap, filesystem-only. Originally part of MHC-A framework (`MHC-A/skills/mhc-onboard/SKILL.md`), extracted + retrofitted to MHC-C 2026-05-27 (removed MCP `mhc_start_session` dependency in favour of local timestamp-based SID; added `content_schemas:` defaults block to generated adapt.md per founder directive SID-20260527-102449; rebranded MHC-A → MHC-C in generated CLAUDE.md and methodology.md templates; Decalogo intact).*
