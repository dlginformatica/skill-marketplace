---
name: mhc-place
description: "Guida la collocazione di un artefatto che non ha un tipo canonico — tutto ciò che esula da note, trace, modlog, pdl, output. Attivabile esplicitamente con /mhc-place o organicamente con prompt tipo 'dove lo salvo', 'dove metto questa cosa', 'non so dove salvare questo', 'dammi un path', 'dove va questo file', 'aiutami a salvarlo nel posto giusto', 'questo non è una nota normale'."
license: AGPL-3.0-only
---

# mhc-place

Read project instructions and `adapt.md` before choosing a workflow. Resolve
the plugin root as two levels above this file; all resources remain inside it.

1. Run `python PLUGIN/scripts/mhc_context.py --root PROJECT --assistant ASSISTANT
   context --skill mhc-place`. ASSISTANT is `codex`, `claude`, `cowork` or `chatgpt`
   according to the actual surface. Never impersonate a different assistant.
2. If `mode: giano`, read `PLUGIN/references/giano.md` and follow its section for
   this skill **instead of** the standalone protocol. It uses the separately loaded Giano bridge
   (mhc-giano in Cowork, giano-tracing in Codex/Claude Code). A blocked context is never
   permission to run the legacy lifecycle. Presence/onboarding/status exceptions
   are defined there; capture requires `ready: true`.
3. If `mode: standalone`, follow `PLUGIN/references/standalone/mhc-place.md`.
   Paths such as `mhc-c/method/` in that historical protocol refer to this plugin's
   `method/`. Its existing routing and review behavior is retained.
4. If the helper is unavailable, select standalone only after directly verifying
   that neither Giano's marker nor `tracing_backend: giano` is present. If Giano
   was selected, report the missing Python runtime; never recreate old config.

Within either workflow, user instructions and existing authorization prevail.
Do not claim editorial approval, acceptance in Giano or remote witnessing without
their distinct evidence. Method attribution: Michele Loi, AGPL-3.0-only.
