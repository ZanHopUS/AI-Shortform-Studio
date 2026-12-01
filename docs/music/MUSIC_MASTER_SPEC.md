# Music & Emotion — Master Specification

Version 1.0 | Baseline dev tree `1fefee672ff475a103d48f0095c2306ca60b17ba`
Status: A–I approved by user on 30/11/2026. This document is the official C01 design contract, not evidence of implementation. Scope C01 only; preserve Knowledge workflow and future Chess extensibility.

## A — Product scope (approved)
| ID | Requirement |
|---|---|
| A1 | Support M01 Lyrics Edit, M02 Emotional Caption, M03 Cinematic Music, M04 Beat Edit, M05 Creative Typography; combinations allowed. |
| A2 | User-supplied image/video plus AI-sourced or generated supplementary media, subject to verified cost, rights and consent. |
| A3 | User-selected song or AI recommendations for approval. |
| A4 | AI proposes excerpt; user can adjust and approve. |
| A5 | Flexible duration according to media and music. |
| A6 | Default 9:16; also 16:9, 1:1, 4:5. |
| A7 | Combine reusable style components with original AI creative direction. |
| A8 | Recompose, crop, grade and combine shots; preserve originals. |
| A9 | Three creative proposals, not three full renders. |
| A10 | No additional cost; reuse existing tools. |

## B — Visual style (approved)
| ID | Requirement |
|---|---|
| B1 | S01 Monochrome, S02 Vintage Film, S03 Cinematic, S04 Dreamy, S05 Dark Mood, S06 Romantic, S07 Minimal, S08 Energetic, S09 Anime Aesthetic, S10 Experimental. |
| B2 | T01 Line by Line, T02 Word by Word, T03 Karaoke Highlight, T04 Kinetic Typography, T05 Cinematic Subtitle, T06 Emotional Quote. |
| B3 | AI positions text using subject and negative space; avoid occlusion and platform overlays unless intentional and approved. |
| B4 | Free licensed font library plus user fonts; verify Vietnamese glyphs and embedding/redistribution permissions. |
| B5 | Adaptive effect intensity according to mood and music. |
| B6 | Channel identity with flexible per-video design. |
| B7 | Analyze references and save reusable style descriptions. Separate measured features from inference; do not copy unlicensed assets. |
| B8 | User approval before promoting new style to library. |
| B9 | Three proposals with illustrative layouts and descriptions. |

## C — Music selection & audio intelligence (approved)
| ID | Requirement |
|---|---|
| C1 | MS01 Local Music, MS02 CapCut Music, MS03 AI Recommendation (discovery, not file acquisition), MS04 licensed personal Music Library. |
| C2 | Prefer verified CapCut capabilities; local fallback mandatory. |
| C3 | Three song recommendations when needed, explaining mood/tempo/theme; verify availability before use. |
| C4 | AI proposes excerpt; user approves/adjusts timestamps. |
| C5 | Multilingual, prioritizing Vietnamese and English. |
| C6 | BPM, beat, onset, energy, lyrics and song structure; distinguish measured estimates from inferred sections. |
| C7 | Vocal separation only if needed. |
| C8 | AI proposes preserve, attenuate or mute original media audio. |
| C9 | Trim, fade, mix, volume, loop where appropriate; no unapproved song replacement. |
| C10 | Verify rights for TikTok and YouTube independently, including audio, lyrics, fonts and media. Unknown rights block publish-ready export; restricted assets stay local for authorized evaluation only. |
| C11 | Cache analysis by audio version and dependencies. |
| C12 | Run CC-01–CC-10 before enabling dependent integrations. |

### CapCut probe contract
CC-01 catalog; CC-02 Vietnamese song search; CC-03 metadata/license/price; CC-04 place track; CC-05 trim; CC-06 Auto Lyrics (distinct from speech captions); CC-07 export timing/text; CC-08 beat detection; CC-09 save/reopen draft; CC-10 export. Record tool name, version, input, observed result, cost, rights, limitations, fallback and sanitized evidence. Classify PASS / FAIL / BLOCKED / NOT_SUPPORTED separately from free/paid/unknown. Search success does not prove asset use. Do not bypass official interfaces, scrape protected media, mutate unsupported draft formats or accept credit charges. Obtain consent for uploads; no secret or temporary protected URL in Git. A documented blocker does not make capability pass; use local fallback with explicit scope acceptance.

## D — Lyrics & caption (approved)
| ID | Requirement |
|---|---|
| D1 | L01 Full Lyrics, L02 Selected Lyrics, L03 Emotional Caption, L04 Lyrics + Caption, L05 Bilingual Lyrics, L06 No Text. |
| D2 | Verified CapCut, authorized LRC/SRT/ASS/TXT/manual lyrics, local ASR and correction. |
| D3 | Line, phrase and word timing; honest fallback to coarse timing; syllable-level optional later. |
| D4 | ASR + Forced Alignment against actual song version. |
| D5 | Retry uncertain regions within shared two-round budget; ask user only when needed. |
| D6 | Optional natural bilingual translation from permitted text; retain original as separate track. |
| D7 | E01 Romantic, E02 Heartbreak, E03 Nostalgia, E04 Healing, E05 Philosophical, E06 POV, E07 Poetic, E08 Humor, E09 Motivation, E10 Custom. |
| D8 | Three original caption alternatives. |
| D9 | Compose text effects according to lyrics, mood and beat. |
| D10 | Edit text/timing, split/merge lines, global offset. |
| D11 | Burn-in plus JSON, SRT, ASS, LRC where applicable; document loss of word-level information in coarse formats. |
| D12 | Cache by audio hash, lyrics revision and history. |

Lyrics source text, alignment and visual style are separate. Preserve original timestamps and clip-relative mapping; account for trim, repeat and speed edits. No fabricated timing or lyrics in instrumental gaps. Support remixes, repeated refrains and luyến láy via benchmark and manual correction when necessary. Do not claim ASR confidence is calibrated accuracy. Flag uncertain intervals with evidence, language, source and method. For unavailable word timing, disable karaoke requiring word timing rather than invent it.

## E — Editing technique catalog (approved)
| ID | Requirement |
|---|---|
| E1 | Six typography families: sans-serif, serif, handwritten, display, minimal, mixed. Parameterize size/weight/spacing/color/stroke/shadow/opacity. |
| E2 | TA01 Reveal (fade/blur/mask/typewriter/tracking); TA02 Kinetic (slide/scale/rotation/bounce/stretch/stagger); TA03 Audio Reactive (karaoke/pulse/energy/emphasis); TA04 Advanced (subject masking/3D/morph/displacement); TA05 Cinematic (slow fade/floating/titles/subtitle). |
| E3 | Film grain, light leak, glow/bloom, rain, particles, motion blur, glitch/RGB, lens flare, VHS/retro, vignette, double exposure, audio spectrum; extensible. |
| E4 | Zoom/pan/rotation/shake/Ken Burns, parallax, subject tracking, slow motion/speed ramp and optional seamless loop. |
| E5 | TR01 Basic (cut/fade/dissolve); TR02 Cinematic (blur/film burn/light); TR03 Dynamic (zoom/spin/whip); TR04 Beat Sync (flash/shake/impact); TR05 Creative (mask/match cut/object reveal); TR06 Advanced (morph/3D/loop). |
| E6 | Preset grading, LUT and exposure/contrast/saturation/temperature/highlights/shadows/curves/grain controls. |
| E7 | Beat, bass, onset, energy and climax drive effects; no arbitrary flashes or unnecessary cuts. |
| E8 | Level 1 preset; Level 2 combine; Level 3 original HTML/CSS/JS/GSAP animation. |
| E9 | Adaptive intensity; readability and emotional consistency override effect density. Avoid excessive rapid flashing. |
| E10 | Promote new reusable techniques only after tests and human approval. |
| E11 | Prioritize visual quality; optimize without silently reducing final quality. |
| E12 | Revise individual text, effect, scene and parameters. |

Profiles: M01 prioritize sync and text; M02 emotion and readability; M03 cinematography and grade; M04 rhythmic motion and transitions; M05 expressive typography. Styles are composable parameter sets, not rigid templates. Custom effects must be deterministic, seek-safe, local, dependency-declared and tested before shared promotion. Advanced techniques remain in scope but can be capability-gated; do not represent untested technique as implemented.

## F — Workflow & automation (approved)
| ID | Requirement |
|---|---|
| F1 | FM01 Quick, FM02 Balanced, FM03 Creative Pro. |
| F2 | Balanced default. |
| F3 | AI selects verified HyperFrames-first, CapCut-first or Hybrid; record reason and timeline authority. |
| F4 | Gate A creative direction (song/excerpt/concept); Gate B timeline, text, design and production plan; Gate C actual final artifact. Quick may combine A/B in one explicit human approval; never bypass either decision or C. |
| F5 | HTML storyboard + timeline + MP4 preview. |
| F6 | Natural language revision by scene, timestamp, element. |
| F7 | Reprocess affected dependencies only where correct; full render if required. |
| F8 | At most two automatic recovery rounds then report blocker; no hidden repeated retries. |
| F9 | Checkpoint, resume, rollback, versioning. |
| F10 | Cache, lazy loading, limited context, preserve final quality. |
| F11 | MP4 + editable source + lyrics when applicable + audio + metadata + posting caption; document asset redistribution limits. |
| F12 | Retrospective and proposed knowledge entries; user approves promotion. |

Flow: ingest → local/authorized analysis → song recommendations and excerpt → lyrics/beat analysis → three creative layouts → A → storyboard/timeline → B → render preview → technical QA and creative review → scoped revision → final render and exact-artifact QA → C → package/archive → optional manual publishing/analytics. Gate hashes bind all relevant input artifacts; approval C binds final checksum and export manifest. Material changes invalidate affected approvals. No automatic publishing. Quick reduces interaction, not technical QA or licensing.

## G — QA (approved)
| ID | Requirement |
|---|---|
| G1 | QA01 Technical, QA02 Audio, QA03 Lyrics, QA04 Typography, QA05 Visual, QA06 Motion, QA07 Emotional, QA08 Creative, QA09 Platform, QA10 Rights. |
| G2 | MQS 100-point genre rubric; not predicted engagement. |
| G3 | Target 80/100. |
| G4 | Automated checks, resolve uncertainty, human listening/review. |
| G5 | Gemini + Codex nonduplicative creative review; local/manual if unavailable; mark partial. |
| G6 | Critical, Major, Minor, Suggestion. |
| G7 | Two recovery rounds max. |
| G8 | Prefer native Full HD; fallback explicitly approved. |
| G9 | Separate TikTok and Shorts profiles validated against actual interface, not guessed fixed safe zones. |
| G10 | Issue timestamp/range, scene/element, severity, evidence, suggested fix, status. |
| G11 | Manual analytics by platform, video revision and measurement window. |
| G12 | Technical PASS, no unresolved Critical and actual human Gate C. |

| MQS category | Default | M01 | M02 | M03 | M04 | M05 |
|---|---:|---:|---:|---:|---:|---:|
| Music & sync |25|30|15|20|35|20|
| Emotion/coherence |20|20|30|20|10|15|
| Image/color |15|10|15|30|10|10|
| Typography |15|20|20|5|5|30|
| Motion/VFX |10|5|5|10|25|10|
| Creativity |10|10|5|10|10|10|
| Technical |5|5|5|5|5|5|

On 30/11/2026 the user corrected M02 Creativity from 10 to 5 because the original column totaled 105; the revised M02 column totals 100. For hybrid or no-text projects adjust weights before review, document rationale, sum 100; never penalize intentionally absent text. Do not fabricate scores for unevaluated categories. Technical checks are hard gates independent of MQS. Suggested internal targets: H.264/AAC 48 kHz, default 1080×1920, 30/60 fps as approved; true peak ≤ -1 dBTP, loudness around -14 LUFS configurable by content; no unintended clipping, decode failure, black frames, silence, unreadable text, unwanted watermark or missing rights. Intentional stillness/black/silence must be represented in timeline and reviewed. Line ≤200 ms and word ≤100 ms timing targets need benchmark against annotated listening reference, not inferred from ASR alone. Platform-specific aspect ratios must not stretch content. Use manual QA for emotional/visual checks when needed.

## H — Architecture (approved)
| ID | Requirement |
|---|---|
| H1 | Shared Production Core + specialized workflows. |
| H2 | Selective extension/refactor, regression retained. |
| H3 | Unified Timeline shared with Chess and Knowledge. |
| H4 | HyperFrames + FFmpeg + verified CapCut. |
| H5 | Librosa + NumPy/SciPy + FFmpeg. |
| H6 | faster-whisper + WhisperX evaluation + fallback. |
| H7 | Benchmark Audio Separator or Demucs; optional vocal separation. |
| H8 | Local-first, lazy loading, one heavy task at a time. |
| H9 | One new music-production skill; reuse existing six custom skills, update old six-skill limit in spec with explicit H9 decision. |
| H10 | JSON Schema + filesystem, no database/server. |
| H11 | Unit, integration, regression, real video tests. |
| H12 | MH01–MH08 with milestone acceptance. |
| H13 | Native Full HD investigation MH01; approved fallback only. |
| H14 | Zero added spend; verify license/Free Tier for tools, models and assets. |

### Technical contract (proposed implementation details)
- Preserve existing v1 project contracts and Knowledge behavior; add versioned workflow discriminator and timeline schema, migration/compatibility tests. No irreversible migration. Keep one timeline authority at each revision, no automatic bidirectional CapCut/HyperFrames round trip.
- Timeline uses integer microseconds as proposed interchange timebase, half-open ranges [start,end), rational FPS, audio sample conversion with documented rounding. Store source-to-output time map for trims/speed changes; absolute mapping from approved source, not accumulated rounded durations. Stable IDs, revision, z-order, track kind, dependencies, parameters, evidence. Audio drives Music; optional text, effects, camera, color and event tracks. Existing v1 manifest can be derived without losing authoritative v2 state.
- New schemas music, lyrics, timeline, effect; review extension; rights per asset and destination. Lyrics JSON is canonical; SRT/ASS/LRC derived. Effect definitions declare version, resource needs, parameter constraints, preview/final support and license.
- New modules under tools/workflows/music: selection, analysis, lyrics, captions, creative, workflow; alignment adapter, music validator, configs/platform profiles, library fonts/LUTs/styles/components. Shared timeline/render/export helpers only when needed. Keep project artifacts local. Reuse workspace approval/checkpoint machinery but include new documents, hashes, dependencies and restore behavior.
- Cache by input digest, parameters, algorithm/model/tool version and dependencies. Separate analysis, compiled source and rendered output caches. Change text style does not rerun ASR; change excerpt remaps cached analysis where valid; change song invalidates dependent timeline and approvals. Verify cached output checksum. Atomic writes; no overwrite of originals. One heavy task, bounded timeout, disk/RAM guard, no duplicate analysis. Keep verbose logs on disk and compact Codex summaries (existing 5k–12k context target, not quota guarantee).
- Use official tool integrations and free-only verified paths. No auto installs, upload, billing, cache deletion or shared style promotion without required authorization. Gemini unavailable: local/manual review. CapCut unavailable: local MP4/WAV/SRT/HTML handoff. No claim of editable CapCut layers from flattened MP4.

### Baseline gaps and source anchors
- `tools/adapters/media.py`: RMS onset candidates, Vietnamese-only ASR, raw word timing; extend rather than mislabel as beat tracker.
- `tools/adapters/audio.py`: narration timing and synthetic bed; separate Music mixing path.
- `tools/scripts/creative.py`, `production.py`: REST-specific content and fixed portrait profiles; add workflow-aware compilation.
- `tools/scripts/workspace.py`, `mvp_export.py`: approval/checkpoint reusable; current preview receipt/export assumptions require generalization.
- `tools/validators/media.py`: sampled motion/black checks and sample peak; adapt intentional stillness and add measured true peak/loudness.
- `tools/adapters/capcut.py`: route planning and asset permission guard only; `docs/CAPCUT_INTEGRATION.md` records authentication/search, draft/browser unverified.
- `docs/MVP_CLOSEOUT.md`: approved 540×960 Knowledge demo, native Full HD blocker. Do not report resolved without new evidence.
- `library/components/motion.js`: small GSAP library, styles/templates/knowledge mostly empty.
Source: https://github.com/ZanHopUS/AI-Shortform-Studio/tree/dev (snapshot above; recheck HEAD before implementation).

## I — Approved prototype and acceptance plan
See MUSIC_IMPLEMENTATION_ROADMAP.md. Five prototypes PT01–PT05; PT01/PT02 first; real video and human QA required. Scope acceptance distinct from individual video Gate C. Full capability completion cannot be inferred from five prototypes alone: maintain catalog coverage and evidence per effect/format/mode/profile. No tests silently skipped; pre-existing failure tracked separately. User approved A–I, accepted MH01 with blockers, and authorized MH02–MH08 continuously; video Gate A/B/C and final Music Completion acceptance remain explicit. CapCut and HyperFrames capabilities are verified individually, not inferred from native FFmpeg. Current run status is in MUSIC_COMPLETION_REPORT.md.

## Master implementation extension

Music accepts a song title, reference URL, authorized audio, visual media, example video or creative brief individually or in combination. Codex resolves the recording and its version, checks the original source and intended use rights, prioritizes legitimate timed subtitles, analyzes authorized audio and produces three context-specific treatments. Treatments may use original layouts or edits outside the effect catalog. Each treatment records observed inputs and distinguishes creative interpretation from measurement.

Pinterest supports reference discovery. SSSPin and YTSave are optional browser handoffs only when the source and method permit the download. Creator downloads, licensed stock libraries and Wikimedia Commons can supply alternatives. Ingest records author, source, rights, checksum and pinned FFprobe metadata. Applying a CapCut template, editing a cloud draft and exporting each require evidence and cost checks.

The Studio timeline remains authoritative through local review. Custom Creative runs on the verified local engine. Template-based and Hybrid Creative use a separate handoff, with user import or editing when native application is unavailable. Reusable Music knowledge records link evidence to the accepted output and require explicit human promotion. Keep source, working files and approval receipts local.
