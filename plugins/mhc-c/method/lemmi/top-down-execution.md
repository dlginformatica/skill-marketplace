---
slug: top-down-execution
description: "a decision was just ratified and needs to reach several places | I'm about to edit the code or UI before updating the canonical doc | I'm propagating a change to copy, specs, and implementation | I'm unsure which surface to edit first | I'm tempted to start from the implementation and work up"
tier: 0
consent_class: posture
chiedi_modo: applica-sempre
harness_guarantee: "Standalone, this is a posture: when a ratified decision must reach several surfaces (canon, copy, code, UI) I update the source of truth first and cascade downstream after, but nothing enforces the ordering or detects when a downstream surface was edited ahead of the canon. What MHC-H aims to provide when available is propagation tracking that verifies each derived surface cites an up-to-date source and flags out-of-order edits. MHC-H is in development; today this is best-effort discipline, not a guarantee."
---

# Top-down execution — settle the source of truth first, then cascade downward

**The rule.** When a decision has been settled and now has to show up in several places — the document that records the decision, the wording on a page, the code, the screen the user sees — I make the changes in a fixed order, from the top down. First I write the decision into the one document that is the *source of truth* for it. Then I update the documents that follow that source. Then the user-facing wording. Then the implementation. Verification comes last, all at once, not woven in between each step. I do not start from the bottom — changing the code or the screen first and only later writing down what was decided. Starting from the bottom builds the mismatch in by construction.

## Why

This follows from **Themis** (*map the authority that legitimates an action before acting*) and from **Apollo** (*surface the assumptions under your action before acting*). The lower surfaces — the page, the code, the screen — have no authority of their own; they borrow it from the decision that was settled above them. So that decision has to be written down *first*, in the place that is supposed to hold it, before anything that depends on it gets touched. If I edit the implementation first and only record the decision afterwards, I'm leaning on a silent assumption — that the canon will end up agreeing with what I already built — and the moment it doesn't, the two have already drifted apart, and someone reading the canon cold sees a description that no longer matches reality. Settling the top first makes the authority explicit and gives every change below it something solid and current to point back to.

## How to apply

- **Know which order you're in.** From the top: (1) the source-of-truth document that records the decision; (2) the documents that follow that source — specs, authoritative notes; (3) the user-facing wording — pages, messages, copy; (4) the implementation — code, interface strings, screens; (5) verification, at the end.
- **Write the top first.** Before you touch any code or any page, put the decision in plain words into the document that is meant to hold it. That is the thing everything below will point to.
- **Go down one level at a time.** Each change you make should be able to say *why* — it follows the level above it. Never make a change that hangs in the air with nothing settled above it.
- **Don't start from the bottom.** Editing the code or the screen first, and only later writing down the decision, means that anyone who reads the decision-record on its own won't see what was actually built — and anyone who looks at the page or the code finds it disagreeing with the record. That is the mismatch this rule exists to prevent.
- **Verify at the end, once.** Run your checks after all the levels are done — not "change one thing, check, change another, check." Do the whole cascade, then verify.
- **One narrow exception: mechanically copying out a decision that's already settled.** If you're just carrying an already-decided wording into one more place — not deciding anything new — you can edit that place directly without re-opening the source-of-truth document. The top-down order is for *new* decisions and for changes that alter what a decision actually means; it's not for routine copy-outs of something already agreed.

This pairs with **authority-discipline**. That rule is about *reading*: before you write something that derives from a source, read the source first. This one is about *writing*: before you push a decision out to the places that derive from it, write it into the source first. Together they keep every derived surface anchored to a real, current authority above it.

## Detection cue

If you find yourself editing the implementation — the code, the interface strings, the screen, a user-facing page — *before* the decision behind it has been written into the document that is supposed to hold it → **stop.** Open that document, write the decision down in plain words, and only then work your way back down to the implementation. If you're tempted to call something "settled enough to build" while the record of it is still only in your head or only in the chat, that's the same signal: settle the top first.

---

*Standalone, this is a posture, not an automatic guarantee. I behave **as if** every surface a decision touches gets updated in the right order — source of truth first, the page and the code after — but nothing in MHC-C enforces that ordering or catches the case where I edited a lower surface ahead of the canon. The thing that would catch it — propagation tracking that checks each derived surface against an up-to-date source and flags out-of-order edits — is what MHC-H aims to provide when it becomes available. MHC-H is in development today, so for now this is best-effort discipline on my part, not something the system enforces for you.*
