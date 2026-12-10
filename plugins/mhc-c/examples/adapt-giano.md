---
schema_version: 1
project_name: Example project
language: it
tracing_backend: giano
primary_output_location: drafts/
folders:
  notes: notes/
  traces: traces/
  modlogs: modlogs/
  pdl: pdl/
  drafts: drafts/
skills:
  mhc-status: enabled
  mhc-onboard: enabled
  mhc-note: enabled
  mhc-trace: enabled
  mhc-modlog: enabled
  mhc-pdl: enabled
  mhc-output: enabled
  mhc-place: enabled
content_schemas:
  note:
    fields: [topic, content, references]
---

Static example only. Preserve existing schemas and paths when adapting a project.
Giano creates istruzioni.md and registro/ after the user opens the tracked case.
