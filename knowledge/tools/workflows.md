# Workflow tool selection

Updated 2026-12-01. This short page is the task router; status details in [final report](../../docs/FINAL_TOOL_CAPABILITY_REPORT.md#5-selection-matrix--music-chess-knowledge).

| Work | Default | Optional finishing | Current caveat |
|---|---|---|---|
| Music analysis | FFprobe + Librosa + NumPy/SciPy + cached faster-whisper draft | Gemini with explicit scope/verified current quota | Singing alignment is unbenchmarked; CapCut Auto Lyrics is not a Web MCP feature |
| Music visuals | HTML/CSS/GSAP source + FFmpeg fallback | HyperFrames when native capture works | Latest HyperFrames render BLOCKED; FFmpeg is not editable CapCut timeline |
| Chess explainer | Structured PGN/timeline + HTML/SVG/Canvas/GSAP | FFmpeg/HyperFrames; optional CapCut manual finishing | No chess-specific output benchmark; confirm notation/timing |
| Knowledge short | Existing Knowledge production + skills + checks/checkpoints | FFmpeg; CapCut text-only serial edit | Preserve existing Knowledge flow; integration native Final missing in prior regression |
| Template-based | CapCut search → preview → human selects/applies | Local custom composition if rights/cost uncertain | Search/preview only verified; apply/replacement/export untested |
| Hybrid | Studio authors/renders visual base; CapCut Web UI imports MP4/WAV/SRT into editable video/audio/caption tracks | Serial text/caption/material snapshot operations where supported | PT05 Web import, reopening and free export verified after removing Pro glow; MCP upload unknown; flattened clip loses layers; 1080p export yielded 1080×1352 |

Single timeline authority remains Studio before transfer. Once editing natively in CapCut, CapCut owns that editor state; export source package and reconcile manually. Never silently infer upload, edit, license, free tier, or export capability from an integration name.
