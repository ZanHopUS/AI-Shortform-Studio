# Render, animation, and CapCut registry

Updated 2026-12-01. Full capability and evidence tables: [Final Tool Capability Report](../../docs/FINAL_TOOL_CAPABILITY_REPORT.md#capcut--ba-lớp-khả-năng).

## HyperFrames 0.9.106

- Node 24.14.1; CLI version/help verified. HTML/CSS/JS/GSAP source and media are intended input; output preview/snapshots/video.
- Current render **BLOCKED**: latest Chrome capture ended `Target closed` after 9.563s. Another 1s fixture timed out at 60s before capture/log. Older 6s native Full HD render passed in Batch 1 (79.68s; sampled tree RSS 1.70 GB), but it does not supersede newer failures.
- CLI help documents `timeline`, `keyframes`, `compare`, `measure`, `audio`, `beats`, `transcribe`, `tts`, `remove-background`, preview and normalization. Individual commands/models/quality are **DOCUMENTED/NOT_TESTED**; whisper.cpp and Kokoro were absent in the prior doctor report.
- Use native FFmpeg only for compositions that fit its capabilities; do not call this HyperFrames or an editable native CapCut draft. Do not retry the same failing launcher conditions.

## HTML/CSS/JS, GSAP, Browser Use

- Local HTML/CSS/JS and FFmpeg graphics passed a synthetic VI motion sample. HyperFrames skill requires seek-safe deterministic timeline animation. GSAP vendor hash evidence identifies 3.15.0 while alias metadata stated 3.14.2; reconcile only before pin-sensitive work.
- Codex integrated Browser Use was verified on CapCut Web, including one sequential text-edit flow; it cannot operate native Desktop or imply general MCP edit capability.

## FFmpeg / FFprobe

- Pinned binaries: `.tools/ffmpeg/bin/ffmpeg.exe` 7.1 (Gyan essential, GPL/version3 build with libx264/libass); `.tools/ffmpeg/bin/ffprobe.exe` 2023-02-13 git. Synthetic VI 1080×1920 motion/audio decode and fixture metadata/full decode passed.
- Always call these pinned executables by explicit path: bare `ffmpeg`/`ffprobe` resolved to a Panda3D shim and failed with WinError 623.
- Filters `ass`, `subtitles`, `loudnorm`, `sidechaincompress`, `scdet`, `astats` are present; presence is not filter-specific QA. FFmpeg has no provider cost, but codec/font/asset license and GPL distribution obligations remain.

## CapCut 0.3.3

- **VERIFIED through Web UI:** PT05 MP4 and WAV upload, SRT import into five editable caption clips, independent video/audio tracks, white typography and text animation. Reopening the draft in another browser tab restored the timeline and preview. These observations do not verify MCP upload, lossless layer interchange or concurrent conflict handling.
- **VERIFIED with limits:** Pro glow was active on all five PT05 captions; after user-authorized removal, free Web export and download succeeded. Selecting 1080p/30 fps produced 1080×1352 (not the requested 1080×1350), H.264/AAC, 714 frames; full decode passed. A single sampled frame showed no watermark; watermark over the complete video remains unverified. MCP upload remains UNKNOWN.
- 30 tool schemas and all 9 skills are inventoried in [final report](../../docs/FINAL_TOOL_CAPABILITY_REPORT.md#capcut--ba-lớp-khả-năng); full declarations in [schema snapshot](../../docs/evidence/capcut-mcp-schemas-2026-12-01.md).
- **VERIFIED limited:** profile read; text-only draft create/read/push/open; one serial human Web edit + MCP snapshot reconcile + separate text add without losing either text. Simultaneous conflicts, native timeline layers, Desktop and export file are not verified.
- **UNKNOWN:** MCP uploader for `synthetic-capability-20261201.mp4` (2s, 360×640, H.264/AAC, 25,326 bytes, SHA256 in evidence). Do not retry this exact media until its upload state is resolved. The user separately confirmed that downloading the test export succeeded; this does not verify MCP upload or the downloaded file's profile, watermark, codec or checksum.
- Search tools returned catalog/template discovery only. Builder skill documents atomic video/audio/text/template/effect/filter/transition/caption operations, but provider round-trip is untested. No Auto Lyrics generation via Web MCP; Help documents mobile-only generation.
- Stop at any credits, purchase or Pro barrier. Search metadata does not prove cost or rights. No Music projects modified.

## Interchange rule

Studio Unified Timeline remains source of truth. CapCut gets user-imported MP4/WAV/SRT/source bundle. A flattened MP4 does not preserve HTML/GSAP layers. CapCut snapshot operations are serial only: fetch current version, reconcile, push once; on stale/conflict re-fetch and never overwrite blindly.

## Song-first production observations

- Pinterest search returned beach references in the integrated browser. Treat pin media as reference until source rights are known.
- SSSPin displayed its download form. Authorized pin download is **NOT_TESTED**. The YTSave Cloudflare verification page blocked interactive download and subtitle export in this session.
- The verified fallback downloaded public track and footage files from Wikimedia Commons and recorded their source licenses and checksums with pinned FFprobe.
- The official CapCut search and preview tools returned success on the Carefree brief with five results. Price, application, media replacement and export remain **NOT_TESTED**. PT05 catalog entries returned preview indicators and native references. English vocals, free use, subtitle rights and local acquisition remain unverified.
- Native Music rendering produced 1920×1080/30 fps for the licensed Song-first project. In the 60 fps fixture, editing scene 2 reused scenes 1 and 3 from the scene cache.

## Recovery observed 2026-12-02

Official launcher 0.9.106 works with project npm cache offline. Sandbox cache-lock EPERM requires authorized elevated execution. Native static 1080x1920/30fps/30 frames and Vietnamese GSAP motion 1080x1920/30fps/60 frames render and full decode VERIFIED. Motion sampled frame inspected. CLI times 12.6s and 23.0s; RAM/CPU not measured. No audio or production-length stability claim. See docs/music/evidence/mc-checkpoint-20261202.json. Earlier capture BLOCKED remains historical evidence.
