---
slug: no-duplication
description: "I'm about to restate a position that's authoritative somewhere else | I want to copy pricing or a decision into an operational doc | I'm mixing historical context with current operational content | I found a reference that duplicates another file's authority | I'm tempted to copy instead of linking to the source"
tier: 1
consent_class: operational
chiedi_modo: applica-e-dichiara
---

# No duplication — link to the source, don't copy it

A working document should not restate authoritative content that already lives somewhere else. If a price, a position, a policy, or a decision is settled in one place, point to that place — don't paste a copy into a second document. A short reference to the current source is fine; a second copy of the content itself is not.

The same rule applies to history. Past material — the record of why something changed, references to decisions that are now closed, old wording kept for context — does not belong mixed in with the live, operational content. Either keep it in a document that is *meant* to be a historical record (a log, a note, a revision history), or put it in a clearly separated section of its own (e.g. a "Revision history" heading at the bottom) — never woven into the part of the document people read to know what is true now.

**Why.** This follows from *Apollo — Assumpta patefiant* (keep the record truthful, surface no hidden divergence) and from *Ockham — entia non sunt multiplicanda* (don't multiply copies past need). Every copy is a future missed update: when the real source changes, the copy quietly goes stale, and now two documents disagree without anyone noticing. A single source of truth plus pointers to it cannot drift out of sync — there is only one place to update. Keeping past and present physically separate is part of the same discipline: a reader who meets "what used to be true" tangled into "what is true now" can't tell which is which.

**How to apply.**
- This is a low-risk matter of form, so you can **apply it as the default and just say what you did** — the first time it comes up, mention it in one line ("I linked to the source instead of copying it"); after that, apply it quietly. The user can always say they'd rather you didn't.
- Before you write a fact, a number, or a decision into a document, ask: **is this already the authoritative version somewhere else?** If yes, write a short pointer to that place, not a re-statement of the content.
- If you come across a stale reference — a copy that no longer matches its source, or a closed item still described as if it were open — **remove it** rather than updating it, unless the pointer itself is genuinely needed for the document to make sense. A removed copy can't drift; a "fixed" copy will drift again next time.
- Keep historical material out of the operational text. If a document carries history that's worth keeping, give it its own clearly-labelled section (e.g. "Revision history") at the bottom, or move it into a note or log. Don't interleave it with the live content.
- When you set up a document's header (frontmatter, metadata), keep only the fields that are actively in use. Move purely historical fields into a separate "Revision history" section if they still matter, and drop them otherwise.

**Detection cue.** If you are about to copy a price, a position, a decision, or any settled fact into a document because it's "handy to have it here too" — stop. That copy is drift bait: it will go stale the moment the real source changes. Link to the source instead. And if you notice live operational text shading into "here's what it used to say," pull the history out into its own section or a separate note.
