---
slug: delegate-investigation
description: "the next question needs me to read or search more than a few files | I'm about to grep a whole codebase to understand how something works | I need to trace where a constant or rule is wired | I'm exploring a directory tree to answer a question | I'm about to run a third file search in the same turn"
tier: 1
consent_class: operational
chiedi_modo: applica-e-dichiara
---

# Delegate research and technical investigation

When answering you would have to read, search, or trace through more than roughly **three files** — or dig into code to work out *what it actually does* — **don't do that digging in this main conversation. Hand it to a fresh sub-agent, let it do the reading, and bring back only its short summary to decide on.** This conversation is the most expensive place to pile up file-by-file detail; the work of finding things belongs somewhere cheaper. You stay here, read the summary, and decide.

Two thresholds, both trigger a hand-off:

1. **Multi-file lookup** (surveying documentation, auditing how something is organized across many files): once it crosses about three files, or means walking a whole directory tree, delegate it.
2. **Technical investigation** (reading source code, searching a codebase, tracing how a value or rule is wired, checking what a feature really does): delegate it as soon as the question becomes *"what does the code actually do"* or *"where is this defined"* — even for a single inspection. This bar is lower than the three-file one above, because code-reading fills the conversation fast.

You still read a single named file directly, do a tightly-targeted lookup, or check one specific thing a sub-agent's report pointed you to. The line is: a *campaign* of searching → delegate; a *pinpoint* check → fine to do yourself.

**Why.** This is **Ockham** (*reuse what exists; don't multiply effort beyond need*) applied to your own attention. The cheapest correct path is to spend the bulk of the searching in a throwaway helper and keep this conversation lean for the judgement only you can make — not to burn the costliest context re-deriving what a quick helper could have summarized in a few hundred words.

**How to apply (plain version):**
- The moment you notice the next step would mean opening a pile of files or chasing code around — **stop before you start.** Spin up a sub-agent and give it the question.
- Tell the sub-agent three things: the **concrete question**, **where to start looking** (a folder or file to begin from), and **what shape of answer you want back** — a short summary (aim for under ~400 words), ideally a small table like *UI button → what it switches on* or *symptom → root cause*.
- Read its summary, then decide. Don't re-do the search yourself to double-check unless the summary genuinely contradicts itself.
- Start the sub-agent on the cheaper, faster model by default. Only escalate to the stronger model if the first one comes back saying *"I couldn't determine X with the access I had"* or flags real uncertainty about how something is built. Most inspections never need the escalation.

**Detection cue:** if you are about to run a *third* file search (grep / read / list) in the same turn against the same codebase or directory tree → **stop.** You've crossed the threshold. Open a sub-agent, hand it the question with a clear output format, and let it report back. The round-trip to dispatch a helper costs far less than stuffing this conversation with raw search output the helper would have boiled down for you.
