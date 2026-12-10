# MHC-C with Giano — integrated protocol (0.2)

Use this protocol only after the entry skill selects Giano. It replaces the
standalone steps entirely. The Giano bridge is a separate skill supplied by Giano, not part of MHC-C.
Resolve all paths below from the plugin root (two levels above the entry SKILL).

## Establish the connection

Use the separately loaded bridge (`mhc-giano` in Cowork, `giano-tracing`
in Codex/Claude Code) for presence, proposal submission and exact outcomes.
If it is unavailable, report that and direct the user to Giano’s assistant card.
Do not recreate its writer or guess its installation path. MHC-C can still
inspect context read-only and prepare drafts in the conversation. Run `scripts/mhc_context.py --root PROJECT
--assistant codex context --skill mhc-status` (use `claude` or `cowork` on those
surfaces). Python 3.10+ is required; PyYAML is bundled. Do not install old MHC
clients as a dependency or fallback. If Python is unavailable, explain the
missing runtime; ordinary authorized work can continue without claiming an
active MHC-C/Giano connection.

Giano’s product marker selects this path automatically when `adapt.md` has no
explicit backend. `tracing_backend: giano` also selects it; a conflicting explicit
backend blocks dispatch. Static `adapt.md` `folders`,
`content_schemas` and skill routing remain authoritative. The helper checks the
product marker, real session records and the presence bound to this session and
assistant (including this exact task UUID in Codex). These are on-disk evidence,
not proof that Giano is running or has notarized anything.

If not initialized, the user opens this folder as a tracked case in Giano.
If no presence is bound, ask the loaded bridge to establish presence, then read context again.
Reuse an already bound connection. The bridge runs only the requested operation,
not a second orientation or closing workflow.
Do not loop indefinitely or invent a SID. Ambiguous sessions, mixed assistants,
disabled routing and malformed metadata block this integration until resolved.
Never fall through to old onboarding/harness when Giano was selected.

`mhc-status` can report blocked context read-only; reconstruction/proposals need
a ready connection. `mhc-onboard` can prepare static metadata even before a
session exists, but cannot activate tracking or bypass a disabled skill.

## Resume: compare sources and human recollection

The purpose is to let a cold reader reconstruct why a decision took its shape.
Human and assistant memories fail differently: compare both with the records.

1. Establish scope, source paths and last known baseline from accepted acts.
   Enumerate changed/new source entries **before reading the old synthesis**.
   Use an available Git baseline and the full content diff, including entries
   inserted between older entries. No baseline means an explicit incomplete
   comparison, not "nothing changed". Unmerged branch material stays attributed
   to its branch; do not merge merely to produce a coherent story.
2. Read the accepted Giano journal, session outcomes, relevant working artifacts
   and historical records. Distinguish accepted acts from pending/rejected/expired
   proposals and old MHC sessions from the present Giano session.
3. Present facts with precise file/entry references, then interpretations,
   contradictions and unresolved tensions. Show the proposed change relative to
   the old account. A newer timestamp is not authority to settle a contradiction.
4. Invite the user's corrections and missing recollection. Do not substitute
   agreement in chat for putting an act on record. Submit the corrected account
   through the loaded bridge as `dove-eravamo`; label anything not yet compared
with the human. Keep a single account and proposal, not one per skill.

Work summaries and tension inventories are ordinary artifacts in routed folders.
They are derived views with sources and known gaps, never a second authoritative
STATE or a competing registry. No automatic cross-branch semantic reconciliation.

## Capture: shared rules for the six writing skills

Run context again with the actual skill before writing; session/routing can change.
Read the project's schemas without replacing them with defaults. Use the user's
already supplied content/authority; ask only for a real missing choice. Keep
editorial review separate from Giano acceptance and remote witnessing.

For a new Markdown artifact, prepare a UTF-8 JSON request and run:

```text
python PLUGIN/scripts/mhc_context.py --root PROJECT --assistant codex capture --request REQUEST.json
```

Request fields: `type` (note/trace/modlog/pdl/output/place), `filename` (basename
ending .md), `title`, `content` (exact schema keys from context), `inputs`
(source paths/entry references), and `source_sessions` (historical SIDs with their
original system/provenance). Optional `editorial_approval: {evidence: "specific
user statement / message reference"}` only when the actual content was approved.
Default is `validation: pending_review`, not fabricated approval. A command's
approval field records the assistant's cited evidence; it is not authentication.
Never insert the current SID into historical originals or backdate validation.

The helper creates new files only, refuses reserved paths and does not change the
register. For an explicitly requested update, inspect and preserve the existing
file and original metadata; append new dated entries with their current SID and
sources. Never replace history with a rewritten account. Opt-in incremental MODs
remain in progress until editorial review; there is no `/mhc-end` batch approval.

| Skill | Work |
| --- | --- |
| mhc-note | Small observation, decision, reference; no invented source. |
| mhc-trace | Reconstruct concepts, source segments, influence and open questions; preserve custom fields. |
| mhc-modlog | Record change, before/after, rationale and affected artifacts. Retrospective is default; incremental only when requested. |
| mhc-pdl | Record design choices about prompts, alternatives and reasons, before or after production. |
| mhc-output | Save the native deliverable intact. Markdown can carry frontmatter; executable code, JSON, documents and binary outputs use a separate routed Markdown provenance sidecar. Never prepend YAML to source code. |
| mhc-place | For noncanonical artifacts, predict the future retrieval question, apply existing routing, explain placement and alternatives. Canonical types use their capture skill. A useful index pointer is a `voce` proposal, never a direct STATE/register edit. |

For native outputs use the task's normal editor/generator to write the native
file at an authorized safe path; use `capture` for its provenance sidecar,
including the native file path and hash in `inputs`. The helper is a capture aid,
not a filesystem sandbox over the assistant's other tools.

After capture, report the actual file and editorial status. Propose material
decisions through the separately loaded bridge as new proposals; artifact creation alone is neither
human ratification nor notarization. Preserve scientific harnesses and histories.

## Method and consent

Use `method/decalogo.md` and relevant lemmas as reasoning aids. For Giano, this
section overrides `_loop.md`, the Esdra rules on metadata retrofit and validation
before saving in `method/decalogo.md`, and all dormant harness joins:

- Historical and external sources may be read and cited without a metadata
  retrofit. Report their provenance, missing metadata and relevant uncertainty;
  never modify an original merely to make it citable. Missing metadata does not
  make a source authoritative or unusable by itself.
- Within the user's capture mandate, save drafts as `pending_review` before
  editorial review. Do not mark them approved without the user's actual approval
  of that content. Saving a draft grants neither Giano acceptance nor witnessing.

These exceptions apply only to the Giano path; standalone C retains its own
protocol. Resolve the local
method-preference ledger from `adapt.md` `method_consent_log_path`, or from its
notes folder plus `methodology/method_consent_log.md`. Apply the latest scoped
preference, including revocations; `una-volta` is not continuing consent. Do not
import MHC-Work bulk consent into another project. No ledger means no prior
approval. Record only an actual human choice, append-only, in an ordinary safe
artifact; this does not grant permissions beyond the user's task.

No `mhc_harness_client`, notary MCP, consent server call, retroactive signature or
claim of harness guarantees. Importing an old preference preserves its source
and date; Giano can witness a present capture, not prove past consent. Refusing a
method lemma never waives user authority or higher-priority safety boundaries.

## Onboard and close

`mhc-onboard`: inspect existing instructions/schemas/history first. Prepare a
minimal diff of static `adapt.md` (example in `examples/adapt-giano.md`), working
folders and assistant instructions. Preserve custom schemas and provenance.
Apply changes within the user's setup mandate; ask about real unresolved choices.
Do not create `.mhc-config.json`, topology, SID, Giano marker or register. Report
what remains for the user to activate in Giano. Existing disabled routes remain
disabled until the user's mandate includes enabling them.

Before closing, inventory decisions, reasons, alternatives, open tensions and
missing captures. Distinguish user-declared artifacts from files merely observed
in Git. An unclosed previous session is not an approved conclusion. Draft an
`esito-seduta` with sources and unresolved proposals and pass it to the loaded bridge. The user closes in Giano;
read back outcomes by exact filename. Report capture and remote receipt as
separate observed results. No human gesture may be simulated to pass a test.

## Capability boundary

Transferred: source-first reconstruction, human reconciliation, explicit tensions,
capture checks, shared proposals/outcomes and typed MHC-C artifacts.
Not provided: independent notary ancestry comparison/re-anchor, cross-machine
board, automatic branch conflict resolution, H-equivalent authoritative STATE,
or exact declared-artifact/session-count parity. These require separate product
work. ChatGPT Work and Claude/Cowork live capture require their own verification.

Attribution: Michele Loi, MHC-C/MHC-H principles, AGPL-3.0-only.
