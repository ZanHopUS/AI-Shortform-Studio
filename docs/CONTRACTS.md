# Minimal technical contracts
Create JSON Schemas in P2, not in P0. Use schema_version, stable IDs, relative paths, UTC timestamps. Manifest describes editorial intent and engine references, not a universal editor format. Use rational FPS and integer frame indices (exclusive end), audio sample/time mapping with explicit rounding; validate duration consistency. Each project has a single authoritative final timeline (HyperFrames composition or verified CapCut timeline); manifest and approved revision link to it. Manual changes in editor must be recorded and reconciled, not assumed synchronized.

| File | Required information |
|---|---|
| project.json | ID, schema version, state, current revision, route, timeline authority, approval records, profile, references to outputs |
| creative/hooks.json | 3 candidates, rationale, selected ID, approval |
| creative/style.json | style source, colors/fonts/motion/audio, evidence vs inference, rights |
| production/manifest.json | profile, scenes with ID/start/duration/source/engine/dependencies, audio tracks, captions, asset IDs, revision |
| analysis/summary.json | input hashes, analysis type/tool/model/version, findings, uncertainty, raw result pointer |
| assets.json | ID, path, hash, provenance, license/permission, restrictions |
| reviews/report.json | revision, checker, issues with scene/time/severity/evidence/fix, score rubric or unavailable, status |
| analytics/metrics.json | platform, revision, published date, window, metric definition, value or null |
| usage/ledger.jsonl | task, model if known, timestamps, observed usage/context or null, before/after limit if manually supplied, caveats |

Workspace layout: AGENTS.md, docs/, config/, schemas/, .agents/skills/, tools/{adapters,scripts,validators}/, library/{assets,components,styles,templates}/, knowledge/, projects/, tests/. Project layout: project.json, input/, references/, analysis/, creative/, production/{scenes,audio,captions,hyperframes,capcut}/, preview/, revisions/, reviews/, output/, analytics/, cache/. Store approval snapshots atomically; prevent path escape and unintended overwrite. Cache keys must include content hash, relevant options, tool/model and dependencies. No secrets in manifests.

States: DRAFT → ANALYZING → CREATIVE_REVIEW → STORYBOARD_REVIEW → PRODUCING → REVIEWING ↔ REVISING → APPROVED → EXPORTED → PUBLISHED (manual) → ARCHIVED. Recoverable failure keeps checkpoint; approvals bind to revisions. Final export may be generated for human review before approval, but must not be marked approved/publish-ready prematurely.

Six existing custom skills: video-studio (routing), creative-director (research/hooks/script/storyboard), reference-analyzer (Gemini/local/style), video-production (motion/audio/captions/render), quality-review (QA/revision), knowledge-manager (analytics/lessons/promotion). C01 decision H9 authorizes one additional music-production skill in MH02; it is planned, not yet implemented. Workflow recipes are short reference files, not additional independent agents. Official skills stay upstream; do not duplicate. Use SKILL.md with concise trigger/inputs/outputs/process/fallback and references loaded only as needed.
