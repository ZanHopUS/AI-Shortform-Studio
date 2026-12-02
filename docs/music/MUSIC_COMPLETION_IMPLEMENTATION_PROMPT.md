# Music Completion — capability-aware implementation prompt

The active execution plan is MC01–MC05 in MUSIC_IMPLEMENTATION_ROADMAP.md (2026-12-02). It consolidates the unfinished MH02–MH08 requirements, preserves A–I and product Gates, and runs continuously with internal checkpoints. Historical audit limits are scoped evidence, not an instruction to repeat the audit. Only probe additional capabilities when a concrete production task requires them.

## Mission

Complete all remaining approved A–I scope across MH02–MH08 continuously, checkpointing and testing internally by dependency without stopping for intermediate batch acceptance. Work only on `dev`. Read `AGENTS.md`, `docs/music/MUSIC_MASTER_SPEC.md`, `MUSIC_IMPLEMENTATION_ROADMAP.md`, `MUSIC_MVP_REPORT.md`, the final capability report/matrix, and only relevant project/skill files. Check branch and dirty state first. Preserve Knowledge behavior and approved PT01 revision 5 / PT02 revision 3 artifacts and Gate C receipts exactly. Do not rerender, regenerate TTS, call Gemini, upload media, spend credits, publish, commit or push; if required inputs/rights are missing, continue independent implementation and document the blocker.

## Implement only what evidence supports

For song-first requests, resolve the title and recording, then prefer authorized creator or stock downloads. Use the isolated workspace Python at .tools/python-env. Prepare a context-specific brief, three treatments and a reviewable timeline from licensed assets. Use timed SRT/VTT first and optional offline ASR as a draft. Run the gated production coordinator and record separate evidence for CapCut discovery, application, collaborative editing and export.

1. Reuse Unified Timeline, workspace contracts, schemas, checkpoints, cache, approvals, creative and QA scripts. Do not add a database, server, framework, agent, editor, render engine, or duplicate skill.
2. Keep Studio as the single source of truth before external handoff. Make all time mapping explicit and deterministic. Export MP4/WAV/SRT and editable source. A flattened MP4 must never be presented as a CapCut layer-preserving project.
3. Use FFmpeg/FFprobe 7.1 / 2023 pinned project executables by absolute path. Never call bare `ffmpeg`/`ffprobe` in this environment. Validate metadata, exact frame count/profile, full decode, audio non-silence/peak and output checksum. Record source resolution truthfully; no implicit upscale.
4. HyperFrames CLI is version/help verified but latest Chrome capture is BLOCKED. Do not retry the same launcher, Chrome or machine conditions. Only after a concrete environment/config change, run one bounded minimal smoke test with progress watchdog. If blocked, render supported deterministic compositions with the verified FFmpeg route and label that renderer honestly.
5. Use faster-whisper only as a transcript draft. Sung lyrics need human-corrected exact words and timestamps. Never claim lyric accuracy or word karaoke from ASR alone. Do not install WhisperX, Demucs, Audio Separator, whisper.cpp or Kokoro without checking pinned compatibility, model license, RAM/time and an authorized labeled sample; benchmark before adopting.
6. Librosa cache keys must include input hash, options and dependency/tool version. Existing cache is reused only when checksum/integrity validates. No unnecessary decode/ASR or Gemini. Treat onset peaks as candidate beats, not ground truth BPM.
7. Gemini uses the existing REST adapter only with task-specific media permission and a fresh check of official model price, project usage and limits. The app quota guard is not provider quota. Do not assume prior Free Tier confirmation still guarantees future zero cost; do not retry 429. Local deterministic/human fallback is preferred.
8. CapCut 0.3.3: use search/preview for discovery only unless material cost, region/platform rights are verified. Text-only sequential snapshot editing has evidence; general media upload is UNKNOWN and must not be retried for the same files. No assumption of video/audio segment round-trip, Auto Lyrics Web generation, Desktop access, effects application, export resolution/FPS/watermark, or two-way format conversion. For native finishing, user imports the handoff into CapCut and reviews manually. Stop on credits/Pro/purchase prompts.

## Scope and gates

- Complete MH02–MH08: Music Intelligence, lyric alignment/captions/audio processing, creative workflow, typography/motion/effects/transitions, route integration, Quick/Balanced/Creative Pro, QA/MQS/cache/checkpoint/Knowledge Library, and PT03–PT05 where authorized media and ground truth are available. Keep M01–M05 profiles, all A–I decisions, 100-point MQS sum (M02 creativity weight 5), asset rights per destination, and human Gates A/B/C.
- Do not alter already approved PT01/PT02. New prototypes or creative revisions require appropriate user gates before producing the gated artifact.
- Technical QA is mandatory. User Gate C binds the exact final checksum/profile. Never fabricate approval, MQS scores or timing metrics.
- Keep known native Full HD HyperFrames failure and existing Knowledge Final integration failure visible as blockers; do not delete/skip/rename tests to obtain PASS.
- Use one heavy operation at a time, targeted tests after relevant changes, full regression only at integration boundary. Record cold/warm runtime, sampled peak RAM, cache hits, tool/model versions and test scope; label unavailable metrics.

## Acceptance and output

For each implementation slice, save a sanitized checkpoint/evidence JSON with requirement ID, status (`PASS`, `PARTIAL`, `BLOCKED`, `NOT_TESTED`), exact paths/hashes, tests and residual limits. Continue through MH07 and MH08 in this run instead of stopping after MH06. Update Music docs and usage guide. Stop after the full authorized scope for user acceptance; do not weaken A–I to avoid reporting a blocker.

## Prerequisites to request together if needed

If word-level singing alignment is in scope, request one short licensed vocal excerpt plus human-corrected word transcript and timing ground truth with platform/use scope. If CapCut media integration is in scope, request user import of the existing synthetic fixture into a disposable draft and a local export path for independent QA; do not repeat unresolved upload. Never ask for API keys in chat.
