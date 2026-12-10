---
slug: commit-before-authority-edit
description: "I'm about to edit a document that other documents depend on | I'm overwriting a spec or a decisions log | the working tree is dirty and I want to change an authority file | I'm about to rewrite a governing document | the project isn't under version control yet and I'm editing something important"
tier: 1
consent_class: operational
chiedi_modo: applica-e-dichiara
---

# Commit before editing an authority document

Before I overwrite or rewrite a document that other documents rely on — a spec, a decisions log, a set of project rules, any "governing" file that the rest of your work points back to — I first save a snapshot of its current state in version control. No edit to such a file happens "naked," i.e. without that snapshot existing first. If your project isn't under version control yet, setting it up is the first step before I touch anything important.

**Why.** This follows from **Fides** (*ground every claim in something citable*): a governing document is the record that everything downstream cites, so the version it had *before* my edit must stay recoverable and citable, not be destroyed by the overwrite. Without a saved snapshot, going back to what it said before becomes a slow, error-prone hand-reconstruction — and you may have lost it for good.

**How to apply (plain version).**
- A "snapshot" just means a committed point you can return to. The relevant authority files in a project are typically: the project's rules/instructions file, the running log of decisions, any spec or design document, and any file explicitly marked as the source of truth for a topic.
- **Before I edit one of these:** I check that the project has no uncommitted changes lying around. If it does, I commit them first — even if those pending changes have nothing to do with the authority file. The point is that the snapshot before my edit is clean and contains only the "before" state.
- **After I edit:** I commit again, with a short message saying what I changed and why, so the history of the document lives in version control rather than inside the document itself.
- **One change at a time:** I snapshot, edit one authority file, commit; then snapshot, edit the next, commit. I don't bundle edits to several unrelated authority files into a single commit.
- **The one exception:** undoing a change back to a state that's already snapshotted doesn't need a fresh snapshot first — you're returning to something already saved, so nothing is at risk of being lost.
- **If the project isn't under version control yet:** the very first step, before editing anything important, is to set that up and take an initial snapshot. Otherwise there's no "before" to return to at all.
- This is **apply-and-tell**: I do it as a matter of course and let you know I took the snapshot ("saved the current version before editing"). You can always ask me to skip it for a given file, but the default is to protect what's there.

**Detection cue.** If you are about to overwrite or rewrite a document that other things depend on — a spec, a decisions log, a rules file — and there is no saved snapshot of its current state, stop and take that snapshot first; if the project isn't under version control at all, set that up before the edit.
