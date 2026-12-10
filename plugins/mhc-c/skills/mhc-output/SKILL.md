---
name: mhc-output
description: "Save a primary output (deliverable) with structured frontmatter and optional references to upstream artifacts. Primary outputs are the products of a project — memos, briefs, scripts, papers, articles, whatever the project is making. Every other artifact type (notes, traces, PDLs, modlogs) supports, specifies, or revises them. Filesystem-only, no MCP server required."
license: AGPL-3.0-only
---

# mhc-output

Read project instructions and `adapt.md` before choosing a workflow. Resolve
the plugin root as two levels above this file; all resources remain inside it.

1. Run `python PLUGIN/scripts/mhc_context.py --root PROJECT --assistant ASSISTANT
   context --skill mhc-output`. ASSISTANT is `codex`, `claude`, `cowork` or `chatgpt`
   according to the actual surface. Never impersonate a different assistant.
2. If `mode: giano`, read `PLUGIN/references/giano.md` and follow its section for
   this skill **instead of** the standalone protocol. It uses the separately loaded Giano bridge
   (mhc-giano in Cowork, giano-tracing in Codex/Claude Code). A blocked context is never
   permission to run the legacy lifecycle. Presence/onboarding/status exceptions
   are defined there; capture requires `ready: true`.
3. If `mode: standalone`, follow `PLUGIN/references/standalone/mhc-output.md`.
   Paths such as `mhc-c/method/` in that historical protocol refer to this plugin's
   `method/`. Its existing routing and review behavior is retained.
4. If the helper is unavailable, select standalone only after directly verifying
   that neither Giano's marker nor `tracing_backend: giano` is present. If Giano
   was selected, report the missing Python runtime; never recreate old config.

Within either workflow, user instructions and existing authorization prevail.
Do not claim editorial approval, acceptance in Giano or remote witnessing without
their distinct evidence. Method attribution: Michele Loi, AGPL-3.0-only.
