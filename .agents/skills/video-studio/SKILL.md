---
name: video-studio
description: Orchestrate this local Windows video studio from brief through approved production using filesystem project state and existing adapters.
---

Read `project.json`, the active creative/production document and the relevant skill only. Use `tools.scripts.workspace.Project`; checkpoints and schemas are authoritative. Work on dev. Default Balanced, one render worker, no billing or automatic publishing.

- Brief/three hooks and human Gate A: use creative-director.
- Multiple references: use reference-analyzer, reuse analysis cache and separate measured/inferred observations.
- Storyboard/script/style and human Gate B: creative-director. Show local storyboard HTML before requesting approval.
- Approved production: video-production plus official HyperFrames skills. Render files for final human review; never manufacture Gate C.

Record exact user approval with actor/revision/content scope. Changes to brief/hook invalidate A/B/C; storyboard/script/style changes invalidate B/C; implementation-only scene changes invalidate C. A preserved approval must retain original provenance and pass scope hash checks. If uncertain whether the story changes, ask rather than downgrading its impact. Missing approval blocks dependent production while independent technical work may continue.

Keep private media, cache, installed tools and raw provider output local. Do not commit/push unless requested. Use docs/BATCH_02_USAGE.md for commands when available; no new server/editor/agent runtime.
