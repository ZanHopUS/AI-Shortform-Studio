# Music & Emotion — MC01–MC05 Completion Roadmap

## Active execution scope · 2026-12-02

This is the single active plan. MC01–MC05 supersede the MH execution batches below; the MH text is retained as historical requirement traceability, not a second execution plan. A–I and product Gates remain binding.

| Milestone | Dependencies / existing foundation | Remaining acceptance |
|---|---|---|
| MC01 Tool Integration | Official launcher, pinned FFmpeg, CapCut Free Web evidence | Restore official HyperFrames launcher and prove native Full HD; template application remains distinct from discovery; MCP upload UNKNOWN |
| MC02 Music Intelligence | Local ingest, cached audio analysis, lyrics import, reference adapters | Verify sung-word alignment against human ground truth; real reference/media acquisition evidence; energy candidates must consider late peaks |
| MC03 Creative Production | M01–M05 catalogs, local composition, editable CapCut captions | Individually verify advanced effects and adaptive design; keep unsupported techniques explicit |
| MC04 Workflow & Optimization | Production coordinator, cache, checkpoint, library, Quick/Balanced/Creative Pro | Real product evidence for Music-first, Media-first, Reference-first, Project-first; style promotion requires approval |
| MC05 Final Acceptance | Existing prototype approvals and PT05 export | Resolve PT05 profile discrepancy, exact revision identity, human QA/MQS and Gate C; mandatory regression failures remain blockers |

Execution is continuous, with internal checkpoints. No commit/push, paid services, unapproved uploads or changes to accepted products. See the dated checkpoint in `../MUSIC_COMPLETION_REPORT.md` for actual progress.

## Historical MH plan and evidence
Version 1.0 | A–I approved; MH01 ACCEPTED WITH BLOCKERS; user authorized continuous completion of MH02–MH08 on dev (2026-12-01), with internal dependency checkpoints and no intermediate acceptance pauses.

## Completion checkpoint (2026-12-01)

Master implementation continues on dev from 77c85c4. The follow-up adds song-first intake, VTT/excerpt mapping, contextual concept records, gated production, scene cache and a licensed local output. PT03/PT04 have their own prepared storyboards. PT05 catalog discovery did not establish a licensed English vocal or timing reference. See [implementation evidence](../MUSIC_COMPLETION_REPORT.md).

The authorized implementation attempt advanced MH02–MH08 but did **not** complete A–I acceptance. Status: MH02–MH06 **PARTIAL**, MH07 **BLOCKED/PARTIAL**, MH08 **PARTIAL**; PT03–PT05 **BLOCKED** pending project-specific Gates A/B and licensed/ground-truth inputs. Targeted integration exercised multi-scene FFmpeg rendering, multiple audio stems, Vietnamese line captions, QA/package, lyric import, cache integrity and workflow records. Full regression ran 73 tests: 70 passed, one existing production-artifact prerequisite failed and two ASR tests errored because faster-whisper is not installed. The detailed report/evidence are in [Music Completion report](MUSIC_COMPLETION_REPORT.md) and `evidence/music-completion-summary.json`.

PT01 revision 5 and PT02 revision 3 remain individually Gate C accepted and unchanged. See [Music MVP report](MUSIC_MVP_REPORT.md) for their artifact checksums and prior results. No new TTS, Gemini, CapCut upload or production render was run in this completion attempt.

MH01 probe recorded in [MH01_REPORT.md](MH01_REPORT.md): FFmpeg native fixture passed; HyperFrames launcher and dependent CapCut operations remain blocked, and the existing native Final integration test fails. User accepted MH01 with these blockers; acceptance does not turn unverified capabilities into PASS.

## Execution rules
Work on dev only; inspect current HEAD, working tree and AGENTS.md before editing. Preserve user changes. MH02–MH08 run continuously in dependency order with internal tests and checkpoints at each phase, then one final user acceptance; do not pause for intermediate batch acceptance. Genuine creative/video approvals remain required. Do not commit/push unless requested. Do not bypass approvals, paid tools, upload consent or licensing. Record baseline failures, never convert to PASS without evidence. Use one heavy task at a time. Stop after two automatic recovery rounds per issue/workflow recovery budget; report blockers and continue independent work. Local artifacts excluded from Git. No phase completion on mocked tests alone.

## MH01 — Foundation & capability probe (P0)
Dependencies: none. Verify environment, tool versions, RAM/disk, Git state; run existing regression and isolate native Full HD stall with bounded minimal fixtures (static, text animation, media and audio). Check official HyperFrames configuration, browser capture and one worker; compare native FFmpeg route for simple image/lyrics composition if necessary. Run all CC-01–CC-10 as far as available; each blocked dependent step gets explicit reason. Evaluate free/license status; never buy credits. Benchmark candidate ASR/alignment and vocal separation on authorized VI/EN snippets; optional tools not installed without permission. Deliver capability matrix, baseline logs, native render evidence, dependency plan and decisions. Gate: known failures documented; native Full HD proven or explicit fallback acceptance; CapCut only enabled per verified capability. No downstream work on unverified CapCut route.

## MH02 — Music Core & Unified Timeline (P0)
Depends MH01 accepted. Implement workflow discriminator, versioned schemas, timeline validation and conversion, stable element IDs, source time map, dependency graph, migration/compatibility, project folders and checkpoint coverage. Add one Music skill with pointers to common skills; align AGENTS/master spec and docs status; avoid loading entire repo per production task. Gate: old project fixtures work; malformed timeline, paths, overlaps, stale approvals rejected; round-trip checkpoint/rollback and two project isolation tested; all aspect ratio profiles defined without distortion.

## MH03 — Audio Intelligence (P0)
Depends MH02. Local library ingest, verified CapCut discovery adapter, AI recommendations distinct from acquisition, rights ledger; excerpt candidates, Librosa beat/onset/BPM/energy/bass, inferred song sections, waveform; original audio keep/attenuate/mute, licensed track trim/fade/mix/loop, loudness and true peak, cache. Gate: real licensed song snippets and synthetic beat fixture; compare manual beat annotations, ensure no cut across unapproved vocal boundaries, measure final mix duration/sample count, cache invalidation and no-cost fallback. Never pretend automatic acquisition when absent.

## MH04 — Lyrics & Caption (P0)
Depends MH03. L01–L06, import TXT/LRC/SRT/ASS, ASR VI/EN plus language selection, forced alignment candidate (WhisperX if viable), optional separator with benchmark; uncertainty and targeted manual correction; source-to-clip mapping, split/merge/offset, translation track; E01–E10 and three caption options; canonical JSON + derived formats. Gate: real vocal clips VI/EN, remix/trim/repeated chorus and instrumental gaps; line/phrase/word accuracy measured against human labels, fallback honest, unsupported timing not fabricated, export round-trip within format precision. If alignment benchmark fails, retain scope as partial and propose explicit alternative.

## MH05 — Creative Production (P0)
Depends MH04. Implement catalog S01–S10, T01–T06, six font groups, core TA/VFX/TR/camera/grade primitives, three illustrated concepts, dynamic subject/negative-space layout with review, timeline compilation into existing engines. M01–M05 profiles; basic versions of all five modes where possible, advanced subset MH07. Add effect registry with availability and test evidence. Gate: sample compositions render with Vietnamese glyphs, safe zones and correct timeline; multiple aspect ratios; original media checksums unchanged; per-technique tests; PT01/PT02 preview accepted for QA. Custom animations deterministic and local, no unsafe code or unapproved dependencies.

## MH06 — Workflow & QA (P0)
Depends MH05. Quick/Balanced/Pro, A/B/C, HTML storyboard/timeline, scoped revision and render receipts, QA01–QA10, MQS profiles, platform checks, rights checks, issue report, packaging and manual analytics. Generalize export away from hard-coded 540×960. Gate: PT01/PT02 final output, exact-artifact user Gate C, MQS target 80, no critical or mandatory test failure; fallback resolution labeled and explicitly approved; approval invalidation and all recovery tests. Music MVP only, not full A–H coverage.

## MH07 — Advanced Editing (P1)
Depends MH06. Complete remaining TA04, advanced transitions, tracking, subject masks, parallax, speed ramp, 3D/morph/displacement, audio-reactive effects, approved component extension. Evaluate optional tools with actual resources; if unsupported retain honest gap, alternatives need approval. Gate: PT03/PT04/PT05 real videos, catalog entries verified individually or marked unavailable, all technical/user gates. Full design scope cannot be called complete with outstanding mandatory gaps.

## MH08 — Optimization & Knowledge (P1)
Depends MH07. Benchmark CPU/RAM/disk/render time and real cache reuse; compare cold/warm and scoped/full rebuild; manual usage ledger, analytics and evidence-based retrospective; human-approved promotion, rollback and regression. Update README/roadmap status to actual results. Gate: repeat run on independent projects; no regressions, no unauthorized cost, reproducibility, complete traceability A–H and I. User approves final scope acceptance.

## I — Prototype matrix (approved plan)
Use owned/licensed material; reference files are inspiration, not permission to reproduce. User selects songs or approves AI suggestions. Durations below are flexible suggested test fixtures, not product limits.
| ID | Format / input | Suggested fixture | Required checks |
|---|---|---|---|
| PT01 | M01, VI song + video | 20–30s 9:16 | Word/line timing, karaoke, approved excerpt, no missing audio, source package |
| PT02 | M02, single image + instrumental or licensed song | 15–25s 9:16 | Original captions, safe typography, intentional stillness, Quick combined A/B, mix |
| PT03 | M03, multiple clips | 30–45s, 16:9 | Grading, transitions, aspect/crop, preservation, Pro mode |
| PT04 | M04, rhythmic licensed audio + clips | 15–30s, 9:16 at 60fps if approved | Beat/onset sync, impact, speed ramp, flash moderation |
| PT05 | M05, EN vocal + media | 20–30s, 4:5 or 1:1 | Custom animation, word timing, bilingual optional, custom fonts |

Test remaining aspect ratio/mode combinations through fixtures. Include L05 and L06, original audio modes, all subtitle formats, 30/60 fps, user font, bad font, approved source rights and blocked rights, offline and quota scenarios. Prototype coverage alone does not demonstrate all 12 VFX, six transitions, ten styles, or advanced capabilities: maintain catalog coverage manifest with each item and evidence.

## Test plan
| ID | Tests / evidence |
|---|---|
| TP01 Unit | Schema, time conversion, clip mapping, rounding, word ranges, imports, audio mixing, license logic, effect params, scoring weights, ID stability |
| TP02 Integration | Ingest→analysis→alignment→timeline→render→QA→package; invalid/stale cache, dependency graph, actual file checksums |
| TP03 Regression | Run existing tests and compare baseline; Knowledge narration and REST demo fixture still valid; preserve documented known failures |
| TP04 Audio benchmark | Human-annotated VI/EN singing samples, clean/noisy, remix, instrumental; compare baseline ASR vs alignment and optional separation; report timing MAE, p95, proportion within target, coverage, text errors and unknowns; report beat precision/recall under declared tolerance; no fake accuracy |
| TP05 Visual QA | Actual preview/final sampled and human-reviewed; text glyphs/readability, contrast, subject, safe zones, color, seek determinism, effects and transitions; intentional black/stillness allowed only when declared |
| TP06 Workflow | Three modes, A/B combined only with explicit approval, C bound to final artifact, changed song/lyrics invalidates approvals, no fabricated human approval |
| TP07 Recovery | Interrupted process, stale/missing dependencies, quota, missing CapCut/browser, low RAM, watchdog, resume/rollback, bounded retries, no file overwrite |
| TP08 CapCut | CC-01–CC-10 real capability receipts, blocked/deferred distinguished, no paid or unauthorized actions |
| TP09 Performance | Cold/warm time, peak RAM, disk, cache hits/misses, scoped revision vs full, exact observed quota metadata or unknown; no unsupported token conversion |
| TP10 E2E | Five prototypes with source/audio/lyrics where applicable, technical QA and human Gate C, MQS ≥80 target |

## Acceptance mechanics (approved plan)
Hard gates: valid schema, intact originals and receipts, correct video/audio profile and full decode, no unresolved critical or mandatory test failure, verified rights for intended output, no unauthorized spend, user Gate C on exact output. Native Full HD fallback explicitly approved and labeled. MQS ≥80 per prototype target; human review if automated score unavailable, mark partial rather than inventing score. Existing baseline blocker requires explicit waiver for milestone, not deletion of test; waiver does not count as full native capability. A new mandatory failure blocks acceptance. Major issues repaired or explicitly reviewed and accepted if noncritical; no hidden waivers. Optional capability gaps documented separately. All benchmarks have recorded ground truth, environment, tool/model version, tolerance and actual results. Human approval never generated by code without explicit user action.

Suggested evidence per batch: `docs/music/evidence/mhXX-summary.json` (sanitized), `docs/music/MHXX_REPORT.md`, local logs/artifacts, checklist mapping decision IDs to files/tests/results. Result values PASS/FAIL/BLOCKED/NOT_TESTED/NOT_APPLICABLE, plus explicit waiver record. Keep reports short, do not commit licensed/private media. I is approved as a plan; each batch and its actual evidence still require user acceptance.
