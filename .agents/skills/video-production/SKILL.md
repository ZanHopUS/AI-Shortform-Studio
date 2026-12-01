---
name: video-production
description: Produce approved studio scenes through official HyperFrames with cached dependencies, audio/captions, three render profiles and editable CapCut handoff.
---

First verify Gate A/B via `Project.require_approval('B')` and the current storyboard/transcript/style. Read official hyperframes and hyperframes-cli skills for HTML/GSAP contract and launcher; do not rebuild their renderer/editor. Keep one worker, local rendering, telemetry off and paid providers disabled.

Use `tools.scripts.production` and the small motion library. Each scene is a seekable paused timeline with stable scene/element IDs. Key dependency cache on scene content, fonts/assets, runtime, profile and compiler; global mix/transition dependencies invalidate the full composition where needed. Never represent source cache hits as cached rendered video.

Use supplied licensed audio or an explicitly authorized free TTS adapter. Keep voice/music/SFX stems; mix with ducking, inspect decode/clipping and require listening before final acceptance. Generate animated captions/SRT only from corrected transcript. Preserve originals.

Render Draft 360×640, Preview 540×960 and Final 1080×1920 sequentially. Final may be exported for review after B but remains unapproved until real Gate C. Do not render Final repeatedly for an implementation-only test; verify a scoped change on Draft and retain final source revision identity.

Package MP4, WAV, SRT and editable HTML/JSON source for manual CapCut handoff. No editable CapCut effect round-trip claim. Record scene/timestamp/element feedback and verify only affected dependency nodes rebuild. Report benchmark/limits; no automatic publishing.
