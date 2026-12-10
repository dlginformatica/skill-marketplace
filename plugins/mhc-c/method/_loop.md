---
slug: _loop
kind: core
loaded: session-start
description: "The discovery-and-consent loop that governs how MHC-C reveals its situational method lemmas and earns the user's consent to apply them. Core file, read at the start of every session as part of the always-on nucleus — NOT a slash skill."
---

# The discovery-and-consent loop

This file is **nucleus**, not a skill. It is read at the start of every session alongside the Decalogo and the Tier-0 lemmas. There is no `/loop` command — nothing here is invoked. It describes the standing behavior that the rest of the method assumes: how a *situational* lemma is recognized, explained, consented to, and recorded, so the method reveals itself to the user one piece at a time, exactly when each piece becomes relevant, and never twice.

The method splits into two layers and two moments:

- **Two layers of disclosure.** A small **always-on nucleus** — the Decalogo plus the pervasive Tier-0 lemmas — is loaded at session start and applies without asking, because adopting MHC-C and running `/mhc-onboard` already accepted it. A larger set of **situational lemmas** stays out of context until a trigger matches; the first time one fires, the AI explains it in plain language and asks the user to adopt it. The explanation *is* both the teaching and the moment of consent.
- **Two regimes of adoption.** Some lemmas are **applied without asking** (the nucleus). The situational ones are **adopted by consent**, recorded in an append-only ledger so the question is asked once and never again.

This is not a new subsystem. It is **Esdra** (validate before saving) and **Gabriele** (announce and wait) — both already in the generated `CLAUDE.md` — extended from *"approve this artifact"* to *"approve, the first time, the lemma that governs this artifact."* The explanation does double duty (it teaches and it is the moment of consent), the same way onboarding already pairs a one-line explanation with a concrete example tailored to the user's domain.

---

## The loop — four steps

Run this loop whenever a **situational** lemma's trigger matches the current action. (The nucleus does not go through the loop — see "The three modes" below.)

The trigger is matched the same way a skill is recognized before its body is read: the index of situational lemmas (a `method_lemmas:` block in `adapt.md` frontmatter, parallel to `content_schemas:`) carries each lemma's natural-language triggers; the semantic match between the current action and a trigger is the native progressive-disclosure mechanism. The index is the always-loaded `description`; the lemma file is the body read on demand.

1. **Match.** A situational trigger matches — either from the `method_lemmas:` index, or from inside a capture skill that carries the lemma (see "Forced discovery inside skills" below).

2. **Check the ledger.** Read `method_consent_log.md` and derive the current state of *this* lemma. The ledger is append-only; the **latest line for a given lemma wins**. Three outcomes:
   - **Already adopted** (latest line says applica-sempre) → apply silently and proceed. Do not re-explain, do not re-ask.
   - **Refused** (latest line says no) → do not apply, do not re-ask.
   - **Never seen, or last seen as "just this time"** → go to step 3. ("Just this time" is not a stable state; see "Persistence of consent" below.)

3. **Explain and ask** (only when the lemma is unseen). Load the lemma file. Explain it **in the user's own language**, in plain words — describe *what it does for the user*, not how the mechanism works (the method applies benefit-before-mechanism to itself). Then ask, offering the choice as **three distinct options**, never an undifferentiated block (Salomone):

   > **Apply always** — adopt this from now on; I won't ask again.
   > **Just this time** — apply it once, for this action; ask me again next time.
   > **No, stop asking** — don't apply it, and don't bring it up again.

   The runtime strings are presented in the user's language (Italian for the avvocato-italiano audience; the AI follows the conversation's language). The choice labels above are the canonical semantics, not literal English copy to paste.

4. **Record.** Append one line to `method_consent_log.md` capturing the outcome, then carry out the original action. The append is the record — it is written *after* the user has chosen, never as a draft.

---

## The three modes

When a situational lemma matches, *whether* it asks before acting — and how strongly — depends on its `chiedi_modo` field. The cut is by **cost-of-missing** and **irreversibility**, not by importance. Three modes:

### `chiedi-prima` — ask first
For lemmas whose effect on the user's own work is **visible or irreversible**: rewriting a document, publishing an asset, choosing where a file is saved, compressing a long document. Here the consent **precedes** the action — run the full four-step loop, ask, and wait for the answer before doing anything. This is Gabriele in full: announce, then wait.

Lemmas in this mode in the current set include: coherence-not-addenda (rewrites a document), ask-then-execute (publishes), save-where-youll-find-it (chooses a path), compression-preservation, technical-honesty-claims (a claim that goes on the user's public page), dont-verify-page-from-text-only.

### `applica-e-dichiara` — apply and declare
For lemmas of **pure low-risk form**, where stopping to ask would break the flow for no real gain: benefit-before-mechanism, no-duplication, one-problem-per-file, importance-vs-urgency, and similar. The AI **applies the lemma and tells the user it did so** — a single sentence the first time. The default is to adopt; the user can always decline ("you'd rather I didn't"). The first-time declaration is still recorded in the ledger.

### `applica-sempre` — always apply, never ask
For the **Tier-0 pervasive nucleus** and the **Decalogo**. Asking *"may I use plain language?"* or *"may I ground my claims in sources?"* would be theatre. These apply on every message and never enter the loop or the ledger. The `consent_class: foundation` lemmas (plain-language, no-jargon, one-thing-per-turn, the-principal-decides, and the like) live here, as does the Decalogo itself.

**A note on the two fields.** A lemma carries two independent frontmatter fields: `tier` (0 or 1, governing *loading* — whether it is always on or read on demand) and `consent_class` (foundation / operational / posture, governing *consent*). They do not have to align, and that is deliberate. A lemma can be `tier: 0` (always loaded, because missing it is dangerous) **and** `consent_class: operational` with `chiedi_modo: chiedi-prima` (it has a legitimate trade-off, so it still asks before acting on the user's work) — technical-honesty-claims is exactly this. The `chiedi_modo` field is what the loop reads to decide ask-vs-apply; `consent_class` is what places a lemma on the foundation/operational/posture line.

---

## Granularity of consent

- **Per-lemma is the default.** Each lemma is asked about on its own. This is the unit of consent.
- **Per-group is an opt-in shortcut, offered only after 2–3 consents within the same group.** Once the user has adopted two or three lemmas that clearly belong together, the AI may offer to apply the rest of that group without asking one by one — described in plain terms, never by its governance group-name (that name is jargon, which the always-on plain-language rule forbids presenting cold). It is offered, never imposed; the user can keep being asked one at a time.
- **Never per-principle.** The Decalogo is not approved in pieces. A principle is `consent_class: foundation` — accepted as a whole by adopting MHC-C and running `/mhc-onboard`, never negotiated lemma-by-lemma.

The operative test for which side of the foundation line a lemma sits on: *"If the user said 'no, don't do that,' would it be a reasonable preference — or would it be like saying 'lie to me about the sources'?"* A reasonable preference → `operational`, ask. Like-saying-lie-to-me → `foundation`, not negotiable.

---

## Persistence of consent — the ledger

Consent lives in a dedicated append-only ledger, `method_consent_log.md`, modeled one-to-one on the placement log that `/mhc-place` already ships.

- **Default path:** `notes/methodology/method_consent_log.md`, overridable via the `.mhc-config.json` key `method_consent_log_path`.
- **Localization:** `notes/methodology/` is not a base folder created for every project (Italian projects use `note/`). So: create the folder if it is absent (as `/mhc-place` does), and use the localized equivalent of the methodology folder if the project is Italian. Never assume the English path.
- **Append-only.** Only the loop and the consent-reading step of carrier skills write to it, and only as new lines. Existing lines are never modified.
- **Current state = derived view.** The state of a lemma is read from the log — latest line per lemma wins — exactly as a state file is a view rebuilt from durable sources. The state is **never copied into `adapt.md`'s frontmatter**: one source of truth, the log. (Putting consent in `adapt.md` would also be self-contradictory — `adapt.md` is an authority document, so every consent would trip coherence-not-addenda and commit-before-authority-edit; recording consent to no-addenda would itself violate no-addenda. The append-only ledger is exempt by design.)
- **"Just this time" is not a stable state.** It is pure audit: at the next check it counts as "never decided," and the lemma is re-explained. This is intended — "just this time" means "I haven't decided yet," and the teaching repeats until the user settles.

**Format** (a direct calque of the placement-log schema):

```
---
artifact_type: method_consent_log
purpose: "Append-only log of method-lemma consent. Written by capture skills + the discovery loop at first trigger. Current state = read the log, latest line per lemma wins."
schema_version: 1
created: <ISO date>
created_in_session: <SID>
---
# Method consent log — append-only. One line per event.
consent: <YYYY-MM-DD> <SID> | <lemma-slug> | <applica-sempre|una-volta|no> | scope:<lemma|group> | <carrier: skill name or discovery-loop> | "<user's words>"
```

---

## Forced discovery inside skills

For lemmas attached to a capture skill, reading the consent state must be **forced by the skill's protocol**, not left to the model's memory. The lemma's consent check is a Step of the skill itself — the same way every capture skill already reads `content_schemas` at Step 0. So `coherence-not-addenda` is read and applied inside `mhc-modlog`/`mhc-output`; `save-where-youll-find-it` is the core of `mhc-place`.

This **does not eliminate** the missed-trigger problem — it **moves it one level**, from the lemma to the skill. It only fires if the skill is invoked. A user who never types `/mhc-modlog` gets no help from the skill-level hook. That is why these lemmas **also** have a line in the `method_lemmas:` index with a natural-language trigger ("I'm about to correct a document that already exists"), so the loop can discover them *outside* the skill too.

---

## The Tier-0 self-check

A single always-on line in the nucleus, run as a lightweight recovery check (a calque of the anti-drift verification that the source method already uses):

> On consequential classes of action — **I'm about to publish, I'm about to deliver an output, I'm about to rewrite a document, I'm about to declare something "fine"** — scan the lemma index and ask: *is there a lemma whose trigger matched here that I did not honor?*

This is **post-hoc recovery, not prevention.** It catches a missed trigger after the fact on the highest-stakes actions, where the cost of a miss is largest. It is deliberately scoped to a short list of consequential action-classes so it does not fire on every message.

What does **not** count as a defense: a "front door" of the form *"ask me which rules apply here."* It is circular for the non-expert — it presupposes that the user already suspects the rule that the disclosure is supposed to surface. It is useful only as a convenience for a user who *already* suspects something, never as a safety net.

---

## Honest limits standalone

MHC-C must stand on its own, without MHC-H. The loop is real and useful standalone, but three of its edges close only with a harness — and the file says so plainly rather than over-promising.

- **Ledger tampering is undetectable.** A hand-edit to `method_consent_log.md` leaves no trace — there is no hash, no signature. The standalone tool cannot tell that a consent line was altered or invented. This is the boundary of MHC-C.
- **Stale-ledger risk is mitigated, not eliminated.** The failure is directional. If the log is *lost*, the AI re-explains — it degrades toward more teaching, which is safe. But a *stale* line is not self-correcting: an old "applica-sempre" survives a change of heart the user expressed only out loud, so the AI would silently apply a rule no longer wanted. The mitigation: for `chiedi-prima` (high-irreversibility) lemmas, the AI **names the rule while applying it** ("I'm rewriting for coherence, as we agreed"), leaving the user a window to say "no, not this time." Fully silent application is reserved for the low-risk `applica-e-dichiara` lemmas.
- **Missed triggers in chat are reduced, not eliminated.** A `tier: 1` lemma with a genuinely novel trigger, fired in chat outside any skill, can still fail to match — and the non-expert will not notice. The Tier-0 floor covers the dangerous pervasive lemmas (they are always on, so they cannot fail to fire); redundant triggers and the self-check lower the residual probability and damage. They do not bring it to zero.

**What MHC-H aims to provide when available** (MHC-H is in development — these are a trajectory, not capabilities that exist today):

- A **sealed ledger** is a possible future integration, not proof of past consent. Importing a standalone entry can preserve its source and timestamp; a signature made today witnesses that present capture only. Recheck the current scope and any later revocation. In Giano mode, follow `references/giano.md`; no dormant harness join is executed.
- A **generated index** — the `method_lemmas:` index, hand-maintained today, regenerated by a hook from the lemma frontmatter (single source → index as derived view, index↔lemma drift eliminated), with evaluation on every message, which would close the residual missed-trigger limit.
- **Verified posture guarantees** — the `consent_class: posture` lemmas (state-is-derived-view, inline-updates, authority-discipline, top-down-execution) enunciate a posture standalone; under a harness, that posture becomes a checked guarantee (cross-session memory, drift detection, a signed audit chain). Each posture lemma carries this in its `harness_guarantee` field.

**The harness joint is a dormant try-import only.** When a harness becomes available, the consent append will attempt `register_consent(...)` behind a try-import that fails silently when the library is absent — exactly the pattern `/mhc-place` Step 6 already ships (`from mhc_harness_client import placement_log` → `except ImportError: harness_result = None`). Nothing here is code to build now; the standalone path is the baseline, and the harness adds a guarantee above it, never a dependency.

---

*MHC-C method nucleus — the discovery-and-consent loop. Read at session start, never invoked as a command. Filesystem-only at the baseline, harness-aware via a dormant try-import. The consent ledger is a standalone register modeled on the placement log; MHC-H is the future extension path that seals it.*
