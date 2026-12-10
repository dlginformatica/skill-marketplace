# /mhc-place — Guided placement for non-canonical artifacts

Help the user decide **where to save an artifact that does not have a canonical type** — everything outside the capture skill ontology (note, trace, modlog, pdl, output). The canonical capture skills already resolve the *"dove lo salvo?"* question for their artifact type: mhc-note → `notes/`, mhc-trace → `notes/traces/`, and so on. This skill covers the frontier: operational knowledge, infrastructure pointers, cross-domain facts, ad-hoc configuration, anything without a predetermined folder.

**Core mechanic — the self-reflecting loop.** Before proposing a path, the skill simulates the *retrieval* question: *"where would I look for this in a future session?"*. The answer to the retrieval question is the answer to the placement question. This is not a new heuristic — it is the same routing convention already in use, applied explicitly when the path is not obvious. The skill surfaces the assumption before acting (Apollo — *assumpta patefiant*).

**Standalone value.** The skill's value — explicit placement reflection + auditable log — is complete in itself. The log accumulates a record of placement decisions that is useful for reviewing routing conventions over time. A future MHC-H integration may add automated retrieval-failure measurement against this log, but that is a future extension; the skill is fully useful without it.

**User-facing runtime strings policy.** All blocks presented to the user at runtime (proposed placements, confirmation lines, choice prompts) MUST be in Italian — the MHC-C audience is the Italian-speaking lawyer (avvocato italiano). The skill instructions in this file are in English for developers reading the spec; the runtime UX is Italian.

## Boundary — what `/mhc-place` does NOT do

- **Does NOT activate for canonical-type artifacts.** If the artifact is recognizable as a nota rapida, traccia epistemica, log di revisione, log di sviluppo prompt, or output primario, stop: redirect the user to the appropriate capture skill. Detection step is Step 1.
- **Does NOT invent new folder hierarchies.** Before proposing a new path, the skill verifies whether the artifact fits a path that already exists in the project. Creating new structure requires explicit justification — Ockham (*entia non sunt multiplicanda praeter necessitatem*).
- **Does NOT write the artifact itself.** This skill determines *where* to save; the user (or another skill) does the actual writing.
- **Does NOT modify decision_log or STATE.md autonomously.** If the placement decision implies promoting a pointer to a higher-visibility tier (e.g., a line in STATE.md for a frequently-needed reference), the skill proposes it — the user approves.

## Tier model (visibility scale — how easy a file is to find)

The project's information landscape has three tiers of retrieval ease:

| Tier | What it contains | Recovery speed |
|------|-----------------|----------------|
| **Tier 1 — permanent** | `STATE.md`, `CLAUDE.md`, `adapt.md`, `_org/decision_log.md`, agent specs | ~10 seconds cold |
| **Tier 1 — ephemeral** | Latest handoff brief, synthesis index | ~10 seconds, but disappears across sessions |
| **Tier 2 — on-demand** | `_org/infrastructure/`, `notes/traces/`, `notes/methodology/`, `briefs/` | ~1-3 minutes with orientation |
| **Tier 3 — last resort** | Exported conversation archives, raw session logs | 10+ minutes, brute-force grep |

The tier model comes from the canonical traces (`notes/traces/trace_agente_auto_riflessivo_skill_salva_leggi_20260530.md` §"Conceptual Map"). The skill does not introduce new structure — it makes the existing model explicit at decision time.

**Dual-placement discipline (parametrized).** For artifacts that belong to Tier 2 by nature (e.g., an operational procedure in `_org/infrastructure/`), the skill may ask whether a pointer or authority-line should also be added at Tier 1 (e.g., a line in STATE.md's "Authority files" table). Whether the question is asked *always* or *only when contextual signals indicate urgency* is governed by the project's `mhc_place_config.pointer_tier1_threshold` setting — see Step 2 and Step 4.4 below. A fact that must be findable quickly — like a VPN/Tailscale access workflow — belongs in its canonical location *and* has a retrieval cue at Tier 1. The two placements are complementary, not redundant.

## Steps

### Step 0 — Method-lemma consent check (read-then-explain-or-apply)

This skill carries one **method lemma**: **`save-where-youll-find-it`** — *before saving a durable artifact, ask "where would I go looking for this in a future session?" and put it in the most visible place that would naturally hold it, working from most-visible to least-visible.* It lives in canon at `mhc-c/method/lemmi/save-where-youll-find-it.md` (`consent_class: operational`, `chiedi_modo: chiedi-prima`). It is the very thing this skill performs — choosing a retrievable home is a small but real commitment to the user's filing — so it is in scope every time this skill runs.

Resolve the lemma's consent state from a **filesystem ledger**, with the same read-then-branch shape every capture skill uses to resolve its config:

1. **Locate the ledger.** Default path: `notes/methodology/method_consent_log.md` — the same folder where this skill already writes `placement_log.md`. Override: if `.mhc-config.json` declares the key `method_consent_log_path`, use that instead (parallel to `placement_log_path`). **Localize the folder** the way the rest of the project does — an Italian project uses `note/` rather than `notes/`; resolve `notes/methodology/` to the localized equivalent the project actually uses. The skill **creates the folder if absent** (it already may do so for the placement log). Do **not** assume the English path.
2. **Read the ledger** with the `Read` tool. If the file does not exist, treat the lemma as **unseen** (the loop below creates the file on first append).
3. **Derive the state of `save-where-youll-find-it`.** Each line is one append-only event; **the latest line for a given slug wins** (the same derived-view principle this skill's own tier model rests on: read the log, last entry per slug is the current state). Recognized states from the line's mode field:
   - `applica-sempre` (apply-always) → **approved**.
   - `no` (refused) → **declined**.
   - `una-volta` (just-this-once) → **not a stable state**: pure audit, counts as *not yet decided* on the next check, so re-explain.
   - no line for this slug → **unseen**.
4. **Branch on the state.** (Runtime strings shown to the user are in Italian, per this skill's user-facing-runtime-strings policy; the skill instructions here are English for the developer.)

   - **Unseen (or `una-volta` / no ledger):** run the four-step discovery loop **before** proposing a placement (this lemma is `chiedi-prima` — choosing a path commits the user's filing, so consent precedes the proposal):
     1. **Load** the lemma file `mhc-c/method/lemmi/save-where-youll-find-it.md` (`Read`).
     2. **Explain it in plain language** (Italian, user-facing), leading with what it does *for* the user, not the mechanism: e.g. *"Prima di proporti dove salvarlo, una cosa su come scelgo il posto: mi chiedo dove andresti a cercarlo fra qualche settimana e lo metto nel punto più visibile che lo conterrebbe naturalmente — non in una cartella a caso da cui poi dovresti scavare. Così quando ti serve lo ritrovi subito."*
     3. **Ask** (Italian, user-facing), surfacing three distinct choices (Salomone — never an undifferentiated block): **Applica sempre / Solo stavolta / No, non chiedermelo più.**
     4. **Register** the outcome by appending one line to the ledger (create the file with the header below if absent; the skill creates the folder first if missing), then continue to Step 1.
   - **Approved (`applica-sempre`):** apply the lemma without re-explaining the principle — but because it is `chiedi-prima` and a placement steers where the user's knowledge lives, **name it as you propose** the location (Italian), leaving room to object: e.g. *"Come d'accordo, ho scelto il posto pensando a dove lo cercheresti a freddo — dimmi se preferisci un'altra collocazione."* This guards against a stale `applica-sempre` outlasting a change of mind. (The Approve/Edit/Cancel gate at Step 5–7 already gives the user the final say on the path.)
   - **Declined (`no`):** do not run the explicit reflection prompt and do not re-ask. Still propose a sensible path per the user's own preference.

**Ledger header** (write once, only if creating the file — append-only thereafter, never rewrite existing lines; note this is the same append-only discipline as `placement_log.md`, and `coherence-not-addenda` explicitly exempts logs that are historical-by-design):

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
consent: <YYYY-MM-DD> <SID> | <lemma-slug> | <applica-sempre | una-volta | no> | scope:lemma | mhc-place | "<user's words, verbatim if short>"
```

**Harness join (dormant — do not build here).** This consent record is filesystem-only and stands on its own — exactly like the `placement_log.md` baseline. The same dormant try-import already in Step 6 (`from mhc_harness_client import ...` → `except ImportError:` → silent filesystem-only) is the join: a future MHC-H integration may seal each appended consent line server-side, but until then there is no tamper-evidence — the standalone boundary, stated honestly. Never mention a server when the library is absent. **What MHC-H aims to provide when available** (a signed, append-only consent chain) is a trajectory, **not** a capability that exists today — never tell the user "MHC-H guarantees this." Do not write `mhc_harness_client` or any harness code here; the join is a sleeping hook only.

### Step 1 — Canonical-type detection (boundary gate)

Before proceeding, determine whether the artifact is actually a non-canonical type.

Ask (or infer from context) the nature of the artifact:

- Is it a brief, rapid thought, observation, or factual note → `mhc-note`
- Is it a crystallization of an in-progress conversation, insight, or conceptual map → `mhc-trace`
- Is it a revision log or change record for an existing document → `mhc-modlog`
- Is it a prompt development log → `mhc-pdl`
- Is it a primary deliverable or output → `mhc-output`

**If any of the above match:** stop this skill. Redirect the user (Italian, user-facing):

> *"Questo artefatto rientra nel tipo [nome tipo canonico]. Per salvarlo nel posto giusto, usa `/mhc-[nome skill]`."*

**If none match:** continue with Step 2. The artifact is genuinely on the frontier.

### Step 2 — Read project configuration and routing context

Read `.mhc-config.json` from the project root. Extract:

- `project_name`
- `folders.*` declared (notes, traces, infrastructure, briefs, etc.) — these define what paths already exist for this project
- `current_session.id` or `last_session.id` → current SID for log entry

Read the routing rules from `adapt.md` (frontmatter + body §"Routing rules" if present). Extract the canonical table of what-goes-where for this project.

**Read the per-project pointer-Tier-1 threshold.** Resolve `mhc_place_config.pointer_tier1_threshold` in this order of precedence:

1. **`methodology.md`** at the project root (preferred location — the methodology document declares per-project doctrine, including how this skill's pointer discipline applies in this project). Look for a `mhc_place_config:` block in the frontmatter, or an `mhc_place_config.pointer_tier1_threshold:` key in the body if the project uses inline-key declarations.
2. **`adapt.md`** frontmatter — fallback location. Same key: `mhc_place_config.pointer_tier1_threshold`.
3. **Default `always_when_geq_2`** if neither file declares it.

The two recognized values are:

- **`always_when_geq_2`** — propose a Tier 1 pointer whenever the predicted recovery tier is ≥ 2 (i.e., Tier 2 or Tier 3). More cautious: nothing important is lost behind on-demand-only retrieval; some extra pointers accumulate in `STATE.md`. Default — recommended for the first ~3 months of project use, while the routing convention is being learned.
- **`contextual_only`** — propose a Tier 1 pointer **only** when the specific Tier 2 artifact has Tier 1 urgency (a contextual judgment: the artifact will need to be retrieved quickly, even if it lives on-demand). More Ockham: zero unnecessary pointer noise; accepts that some Tier 2 artifacts live only at Tier 2.

Record the resolved value for use in Step 4.4 and Step 5.

**Graceful degrade:** if `.mhc-config.json` does not exist, continue using the project's conventional folder structure (the skill infers from what it can Glob). Surface a note to the user (Italian): *"Non trovo `.mhc-config.json` — uso la struttura di cartelle rilevata dal progetto."*

If `methodology.md` and `adapt.md` are both absent or neither declares `mhc_place_config.pointer_tier1_threshold`, apply the `always_when_geq_2` default silently — no need to surface this to the user.

### Step 3 — Collect the artifact description

Ask the user to describe the artifact in one or two sentences if not already clear from context:

- What is it? (operational procedure, configuration record, infrastructure pointer, cross-domain fact, etc.)
- Will it need to be found quickly (Tier 1 urgency) or only when the domain is active (Tier 2 is fine)?
- Does it belong to a specific dossier, product, or domain, or is it cross-cutting?

This step may be skipped if the artifact description is already fully provided in the invocation context.

### Step 4 — Self-reflecting placement prediction

**The core of the skill.** Apply the self-reflecting loop:

1. **Simulate the retrieval question:** *"In a future session, when I need this, what would I look for first? What folder, what file, what domain?"*
2. **Apply the routing convention** from Step 2. The answer to the retrieval question is almost always a path already established by the project's routing rules — not a creative invention.
3. **Check whether the path exists:** use Glob to verify the candidate folder or file exists on disk.
4. **Score the placement against the tier model** (Step 0 above), then decide whether to propose a Tier 1 pointer based on the `pointer_tier1_threshold` resolved in Step 2:
   - Does the artifact need Tier-1-permanent retrieval (the canonical path itself is at Tier 1)? → consider STATE.md authority-line or `_org/decision_log.md` entry. Pointer question does not apply (the artifact already lives at Tier 1).
   - Does the artifact belong in Tier 2 by nature?
     - Under **`always_when_geq_2`** (default): **always propose a Tier 1 pointer** in Step 5 (canonical Tier 2 path + Tier 1 pointer proposal).
     - Under **`contextual_only`**: propose a Tier 1 pointer **only** if the artifact has contextual Tier 1 urgency. Contextual signals: the user described it as "needs to be found quickly", the artifact is operational/safety-critical (e.g., emergency procedures, recovery credentials), or the description includes language like "ricordarmi", "non devo dimenticare", "trovarlo subito". Absent these signals: omit the pointer proposal and propose canonical Tier 2 path standalone.
   - Does the artifact land in Tier 3 (export / archive)? → that is a placement failure signal — re-check whether the artifact belongs at a higher tier first.
5. **If the routing convention does not cover the case** (no existing path matches): propose the most natural new path, citing why the convention does not apply and what the new path would be named.

**Detection cue for over-invention:** if you are deliberating more than a moment on a path for what should be a routine artifact, stop and re-check the existing routing rules. The convention covers most cases — invention is the exception, not the default.

### Step 5 — Build the placement proposal

Construct a concise placement proposal for the user. Format (Italian, user-facing):

```markdown
## Proposta di collocazione — <nome artefatto>

**Percorso canonico:**
`<path/to/canonical/location/nome-file.md>`

**Motivo:** <1-2 righe che spiegano perché questo path, citando la routing rule o il tier che guida la scelta>

**Tier di recupero previsto:** Tier <1|2|3> — <descrizione: "trovabile in ~10 secondi" / "trovabile in ~1-3 minuti" / ecc.>

**Pointer aggiuntivo (opzionale):**
Se vuoi che questa informazione sia trovabile rapidamente senza navigare a `<path>`, ti propongo di aggiungere una riga di riferimento in `STATE.md` (sezione "Authority files") che punta a questo file.
→ Proposta riga: `<nome concetto>` → `<path/to/canonical/location/nome-file.md>`

---

Come vuoi procedere?

- **Approve** — salviamo nel percorso proposto (e aggiungiamo il pointer se indicato)
- **Edit** — modifica il percorso o il nome del file
- **Cancel** — non salvo nulla, decidi tu dove metterlo
```

**Whether the "Pointer aggiuntivo" block appears** is governed by Step 4.4's decision under the resolved `pointer_tier1_threshold`:

- **`always_when_geq_2`** (default): the block appears for every Tier 2 (or Tier 3) artifact.
- **`contextual_only`**: the block appears only when Step 4.4 detected contextual Tier 1 urgency. Otherwise omit the entire "Pointer aggiuntivo" section — do not mention it.

If the artifact lives at Tier 1 by canonical path (it is itself a Tier 1 artifact), the pointer block does not apply — omit it.

### Step 6 — Optional harness registration (try-import-fail-silently)

**Dormant conditional block.** Attempt to import the `mhc-harness-client` library and call `placement_log`. If the library does not exist, skip silently — no mention in the output. This is the future MHC-H integration path for automated retrieval-failure measurement; it is dormant by design until MHC-H is available.

Logical pattern (pseudocode, reflecting the call the skill instructs Claude to execute via Bash if available):

```python
try:
    from mhc_harness_client import placement_log
    harness_result = placement_log(
        artifact_description=<description_from_step_3>,
        proposed_path=<canonical_path_from_step_5>,
        predicted_tier=<tier_from_step_5>,
        session_id=<current_sid>
    )
except ImportError:
    harness_result = None
```

**Handling of `harness_result`:**

- **`harness_result is None`** (library not installed → MHC-H not present): skip silently. Only `filesystem` appears in the footer signature.
- **`harness_result["status"] == "ok"`**: the server has registered the placement prediction. No visible output to the user (the registration is background bookkeeping, not user-facing at this point). Add `+harness` to the footer signature.
- **`harness_result["status"] == "unreachable"`**: append a soft note (Italian, user-facing): *"Server cross-check non disponibile (server MHC-H non raggiungibile). Il log sarà solo filesystem."* Add `+harness` to the footer signature (library was present, even if server was unreachable).

**Expected library contract** (implicit spec for a future MHC-H work item — design-by-usage):

```python
{
    "schema_version": "1",
    "entry_id": str,         # server-assigned unique ID for this prediction
    "status": "ok" | "unreachable",
    "fallback_reason": str   # present only if status == "unreachable"
}
```

The skill silently ignores fields it does not know about (forward compatibility).

### Step 7 — User chooses

#### Approve

1. Log the placement to `notes/methodology/placement_log.md` (path may be overridden by `.mhc-config.json` key `placement_log_path` if declared). Append a single line in the format:

   ```
   placement: <YYYY-MM-DD> <SID> | <artifact description (one phrase)> | path: <proposed path> | tier: <1|2|3> | pointer: <yes/no>
   ```

   If the file does not exist, create it with the header defined in "Placement log schema" below.

2. If a Tier-1 pointer was proposed and the user approved it, use `Edit` to add the authority-line to `STATE.md`.

3. Confirm in one line (Italian, user-facing): *"Percorso registrato. Salva il file in `<path>`."* + (if pointer was added) *"Aggiunta riga di riferimento in `STATE.md`."*

**Note:** this skill registers the placement and the pointer — it does **not** write the artifact itself. The user (or another skill) does the actual `Write`.

#### Edit

Dialog with the user: adjust the path, the filename, the tier assessment, or the pointer decision. Propose a revised placement block and return to the Approve/Edit/Cancel choice.

#### Cancel

Stop. Do not log anything. Confirm in one line (Italian, user-facing): *"Nessuna collocazione registrata. Decidi tu dove salvarlo."*

## Placement log schema

The placement log at `notes/methodology/placement_log.md` is an **append-only** file written by `/mhc-place`. Each line records a placement decision at save time.

**File header** (written once on creation, by the first `/mhc-place` invocation that creates the file):

```markdown
---
artifact_type: placement_log
purpose: "Append-only log of placement decisions for non-canonical artifacts. Written by /mhc-place at save time. Used to review routing convention quality over time: recurring placements in unexpected locations signal gaps in the routing rules worth amending."
schema_version: 1
created: <ISO date>
created_in_session: <SID>
---

# Placement log

Append-only. One line type:

- `placement:` — written by `/mhc-place` at save time. Fields: date, SID, artifact description, path chosen, predicted tier, pointer (yes/no).

## Log entries

```

**Line format — `placement:`:**
```
placement: <YYYY-MM-DD> <SID> | <artifact description> | path: <path chosen> | tier: <1|2|3> | pointer: <yes/no>
```

**Governance:** `/mhc-place` writes only `placement:` lines — append-only discipline. Neither this skill nor any other modifies existing lines.

The log is **not STATE.md**: it is a diagnostic instrument. It accumulates signal over time; recurring placements at unexpected tiers are candidates for a routing convention review, not triggers for immediate action.

## Default technical decisions

- **Log file location:** `notes/methodology/placement_log.md` default; overridable via `.mhc-config.json` key `placement_log_path`. Rationale: `notes/methodology/` is the canonical location for "how the system works" methodology documents (`adapt.md §"Routing rules"` row "Methodology cross-product → `notes/methodology/`"), consistent with where the design memo and related methodology docs live.
- **Pointer Tier 1 threshold:** `mhc_place_config.pointer_tier1_threshold`, declared per project in `methodology.md` (preferred) or `adapt.md` (fallback). Recognized values: `always_when_geq_2` (default — propose a Tier 1 pointer for every Tier 2/Tier 3 artifact) and `contextual_only` (propose only when contextual signals indicate Tier 1 urgency). Rationale: the cost/benefit of pointer noise is project-specific; a project with mature routing conventions may prefer Ockham, a project still learning where things go may prefer caution. See Step 2 (resolution) and Step 4.4 (branching).
- **Pointer target in STATE.md:** the "Authority files (per dominio)" table in STATE.md (or equivalent section declared in `.mhc-config.json`). If the table does not exist, propose creating it; do not silently invent structure.
- **Artifact naming:** follow the existing convention of the target folder. If `_org/infrastructure/` is the target and existing files use `YYYYMMDD_snake_case.md`, follow that convention. Do not invent a naming scheme.
- **No network calls without harness:** the skill performs no autonomous network requests. The harness block in Step 6 is an opt-in extension, dormant by default.
- **Path format in output:** relative to project root (e.g. `notes/methodology/nome-file.md`), not absolute. Consistent with other placement-aware skills in this project.

## Footer signature

Always end the skill output with a signature line:

```
— @mhc-place [filesystem|+harness] — SID-<sid>
```

Convention:

- `filesystem` when Step 6 skipped silently (`mhc-harness-client` library absent).
- `+harness` when Step 6 produced a `harness_result` (either `ok` or `unreachable` — the library is installed).

The `<sid>` is the SID of the current session (from `.mhc-config.json` `current_session.id`), or `last_session.id` if no session is active.

## Rules

- **Decalogo intact.** Apollo (make the tier assumption explicit before placing), Themis (map authority — the user approves every write, especially the STATE.md pointer), Fides (cite routing rules — every proposal cites the routing convention that grounds it), Gabriele (propose before writing — the log line is written only after Approve, the STATE.md pointer only on explicit approval), Salomone (surface the canonical/non-canonical choice at Step 1 before proceeding), Esdra (validate before saving — Step 7 asks for explicit approval for every write).
- **Never write a log entry without Approve.** The `placement_log.md` entry is written only on user confirmation — it is a record, not a draft. An unconfirmed prediction that disappears is less harmful than a phantom log entry that skews the review.
- **Never invent routing rules.** If the project's routing convention does not cover the artifact type, say so explicitly — do not fabricate a rationale that sounds canonical but is not. Propose a new path + explain why the convention does not apply (it may signal a gap worth reviewing).
- **Never surface the harness when absent.** If `mhc-harness-client` is not installed, the skill is mute about server capabilities. The user sees filesystem-only behavior, with no suggestions to install anything.

---

*MHC-C `/mhc-place` — guided placement for non-canonical artifacts, filesystem-only at the baseline, harness-aware from commit one (Pattern A.2). Designed 2026-06-02 for the self-reflecting placement loop (source: `notes/methodology/self_reflecting_placement_loop_research_20260602.md` + `notes/traces/trace_agente_auto_riflessivo_skill_salva_leggi_20260530.md` + `notes/traces/trace_auto_riflessivo_file_placement_20260531.md`). The placement log is a standalone diagnostic register — standalone-useful, with MHC-H as future extension path. Promoted from staging 2026-06-05 with `pointer_tier1_threshold` parametrization (per-project choice between `always_when_geq_2` and `contextual_only`) per `_org/decision_log.md` 2026-06-05 §"MHC-C onboarding pivot Step A.7".*
