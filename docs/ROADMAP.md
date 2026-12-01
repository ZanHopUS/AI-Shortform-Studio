# Implementation Roadmap V4.1

C01 Music & Emotion is an approved follow-on scope, separate from the existing Knowledge workflow. [Music master specification](music/MUSIC_MASTER_SPEC.md) and [music roadmap](music/MUSIC_IMPLEMENTATION_ROADMAP.md) are authoritative for C01. MH01 is accepted with blockers; MH02–MH06 are being developed as one continuous MVP batch, while MH07–MH08 remain outside that batch. See current evidence before assuming any feature is complete.

Batch 1 (29/11/2026): P1-R/P2/P3 đạt gate kỹ thuật theo [báo cáo](BATCH_01_REPORT.md), chờ nghiệm thu batch. Người dùng cho phép tự chuyển phase trong batch này; P4 trở đi chưa được triển khai.
Each phase: inspect relevant files, plan small change, implement, run checks, report evidence/blockers, stop for user acceptance. No full P1–P8 execution in one session. P1 is the capability gate; dependencies installed only as needed with permission.

| Phase | Deliverable | Acceptance / gate |
|---|---|---|
| P1 Environment & integration | Capability report; Windows paths/versions; HyperFrames official skills and CLI; FFmpeg; Gemini free-only and CapCut probes | Render 5–10s Vietnamese 9:16 clip; decode and inspect; verify Gemini authorized sample JSON or manual fallback; prove CapCut handoff or mark manual; record CPU/RAM/time; no billing |
| P2 Workspace & contracts | Filesystem project initialization, schemas, state transitions, checkpoints, local config and gitignore | Two isolated projects, paths portable within workspace, schema rejects invalid input, resume/rollback, no secrets/media tracked |
| P3 Media intelligence | Lazy adapters for metadata, scene detection, ASR, beat, reference analysis; structured summaries and cache | Real sample Vietnamese transcript/timing, scene and beat checks as applicable; same input cache hit; changed dependency invalidates; Gemini 429 simulation falls back |
| P4 Creative workflow | Master + creative/reference skills; three hooks, style profile, script, storyboard HTML and approvals | One chosen hook, storyboard preview, denied approval prevents full production, claims and licenses tracked |
| P5 Production core | Production skill, HyperFrames scenes, audio/caption mixing, render profiles, optional CapCut handoff | 15–30s faceless video with source, audio/captions, scoped revision and correct final output; route/authority recorded |
| P6 Quality & efficiency | QA skill, technical validator, advisory SQS, usage ledger, cache/recovery | Detect seeded defects, timestamped report, review cap, rollback, manual fallback, final approval; benchmark usage/RAM/render |
| P7 MVP acceptance | Second 30–60s mixed-media video, export package, manual analytics/knowledge skill | E2E both projects, no critical defects, SQS target 80 or documented manual evaluation, user approval, no additional billed usage; reproducibility and fallback evidence |
| P8 Optional extensions | Music/lyrics, product, cinematic, advanced tools only on demand | Separate scope approval and real video tests; no regressions to core |

P1–P7 comprise MVP. P8 is optional, not an MVP dependency. Time/usage thresholds set after P1 and calibrated after P7. Report actual measured results, not fabricated pass statuses.
# Music MVP status update

MH01 accepted with blockers. MH02–MH06 are partial; two prototypes have user Gate C approval, while outstanding capability and regression gaps remain in [Music MVP report](music/MUSIC_MVP_REPORT.md). MH07–MH08 have not started.
