# Tool selection matrix — Studio

Updated 2026-12-01. Statuses refer to tested scope only; see [Final Tool Capability Report](FINAL_TOOL_CAPABILITY_REPORT.md).

| Task | Music | Chess | Knowledge | Status / fallback |
|---|---|---|---|---|
| Ingest/metadata | FFprobe 2023 + local media adapter | FFprobe + PGN metadata | FFprobe + existing manifest | VERIFIED fixture; use pinned path |
| Song-first discovery | Web search for song/version and license, Pinterest through Browser Use for visual references, official source download into Studio ingest | — | — | Title to local handoff verified with Carefree. SSSPin form only. YTSave security challenge. |
| Scene/keyframes | FFmpeg scene score/keyframes | Scene/keyframes for source footage | Existing P3 adapter | Synthetic workflow/cache verified; validate real source |
| Audio features | Librosa 0.11 + NumPy/SciPy | Optional beat/speech only if relevant | faster-whisper draft + FFmpeg audio | Partial benchmark; no inferred sung-word accuracy |
| Transcript/lyrics | Human corrected lyrics; faster-whisper draft; WhisperX only after benchmark | Usually narration captions, not lyrics | faster-whisper draft | Singing ground truth blocker; fallback human transcript + SRT |
| Creative source | HTML/CSS/GSAP and existing skills | HTML/SVG/Canvas + PGN-driven timeline | Existing Knowledge scripts/skills | Local deterministic source, preserve project contracts |
| Render | FFmpeg native composition; HyperFrames if recovered | FFmpeg or HyperFrames if recovered | FFmpeg fallback | FFmpeg synthetic Full HD verified; HF current render blocked |
| Template discovery | CapCut search/preview | CapCut search/preview | Generally unnecessary | Five search results on the Carefree brief. Rights, cost, application, replacement and export require separate evidence. |
| Native edit | CapCut Web human editing; MCP serial text only | Human Web if footage polish useful | Existing manual handoff | General video timeline and Desktop unverified |
| Hybrid handoff | MP4/WAV/SRT/source bundle → user import | Video + source board overlay package | MP4/WAV/SRT/source | Upload unknown. No layer-preserving interchange |
| AI visual/context analysis | Gemini REST only if scoped and free status checked | Optional if image/video interpretation adds value | Optional | Prior synthetic request succeeded with errors; usage free tier not independently audited |
| Export QA | FFprobe + full FFmpeg decode | Same | Same | Must inspect actual exported local file; CapCut export metadata not available |

## Route decision

1. Choose **Custom Creative** for deterministic typography/motion or privacy/offline needs.
2. Choose **Template-based** only when a user selects an actual CapCut template and confirms rights/cost; MCP currently searches/previews only.
3. Choose **Hybrid Creative** for footage-heavy projects needing Studio-authored overlays plus CapCut UI finish. Import manually until the upload result is conclusive; keep local source and hashes.
4. Use **Collaborative Editing** serially: latest snapshot → stale/base check → preserve user changes → supported operation → save/readback. Stop on conflict; no simultaneous merge or Desktop guarantee.
