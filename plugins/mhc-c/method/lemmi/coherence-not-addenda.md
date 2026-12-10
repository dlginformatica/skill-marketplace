---
slug: coherence-not-addenda
description: "I need to correct a document that's already written | I'm tempted to add an 'Update:' note or a revision-history block | the user asked me to fix one point in a longer document | I'm about to append an errata instead of rewriting | a framing change in one section affects others"
tier: 1
consent_class: operational
chiedi_modo: chiedi-prima
---

# Coherence over corrections-by-addenda — re-read and rewrite from scratch

When a finished document needs a correction, don't patch it by tacking a note onto the end. Re-read the whole document and rewrite the parts that need to change so the result reads as one coherent piece. The document should state the current truth, whole — not the current truth plus a trail of "here's what it used to say." The history of what changed lives in version control (your git history), not inside the document itself.

Concretely, the things to avoid putting *inside* a document are: "Revision history" sections, inline "(Update 2026-06-15: …)" notes, footers that compare the old wording to the new one, and "Errata" blocks.

**Why.** This follows from *Esdra — Proba omnia* (test everything; treat what you save as something to validate, not just stack onto). A document that mixes its current wording with leftover traces of its old wording is ambiguous to anyone reading it fresh: they can't tell which version is the real one, and they have to mentally filter out the noise of its own history. Corrections-by-addenda are a shortcut that skips the work of re-reading for coherence — and they make documents steadily longer and harder to read. Clarity and the absence of ambiguity are the point of writing the document at all.

**How to apply.**
- This changes the document the user already has, so by default **ask first** before rewriting — say what you found, what you'd change, and confirm before you touch their file.
- When a correction comes in, **re-read the entire document**, not just the spot being corrected.
- Find **every** place that needs to change to stay consistent with the correction. Fixing one sentence often forces small edits elsewhere — a change in how something is framed in one section can ripple into the intro, a later section, or a summary line. Coherence has to propagate.
- Rewrite the affected parts **as if you were writing them for the first time**, not as a visible edit layered on top of the old wording.
- Don't add "Revision history," "Updates," "Errata," "(rev. 2026-06-15)," or "(Update X)" notes inside the document. Ever. (The one natural exception is a log that is *meant* to be append-only and historical by design — e.g. a decision log or a consent log — because there the history *is* the content.)
- Let your commit message carry the record of what changed and why. That is where the revision history belongs — not in the document.
- Before you're done, **read it back as if you hadn't made the change.** If a reader could still feel a "before" and an "after" as separate layers, it isn't rewritten enough. Keep going until it reads as a single, unified piece.

**Detection cue.** If you are about to write "(Update: …)", add a "Revision history" section, append an "Errata" block, or paste a new paragraph onto the end of a finished document to fix something earlier in it — stop. That's a correction-by-addenda. Re-read the whole document, rewrite the parts that need it for coherence, and let git hold the history.
