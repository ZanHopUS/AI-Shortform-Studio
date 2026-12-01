# Gemini registry

Updated 2026-12-01. See [full audit](../../docs/FINAL_TOOL_CAPABILITY_REPORT.md#3-media-intelligence-audio-and-gemini), [adapter](../../tools/adapters/gemini.py), and [usage evidence](../../docs/evidence/batch01-summary.json).

- No Gemini MCP/plugin connector was available in the inspected tool list; the project uses a direct REST adapter and optional speech adapter. Gemini Web is not connected as a Studio integration.
- Adapter reads `GEMINI_API_KEY`/`GOOGLE_API_KEY` from process env or `.env.local`/`env.local`. Never print or store the value. `generateContent` inline MP4 cap is 5 MiB. Typed schema validation, content hash/cache integrity and conservative local quota guard are implemented; no File API, resumable large-media upload, or automatic chunking.
- App safety limits (1 RPM, 12k TPM, 3 RPD from config) are local guardrails, not Google's granted quota. 429 cooldown was simulated locally; no real quota exhaustion was induced.
- Prior permitted calls: one synthetic MP4 request HTTP 200 (usage 546 video + 42 text prompt tokens; OCR/motion had errors, audio perception not proven) and one authorized TTS request HTTP 200 (120 input + 571 audio tokens). User confirmed Free Tier/no billing, but billing dashboard was not independently observable. These facts do not guarantee future free use.
- No Gemini calls in final audit. Before any new provider call, verify current model, project tier/usage and price from Google's official pages, get scope-specific user authorization for media upload/audio generation, and avoid private media by default. Do not auto-retry 429.
- Sources: [pricing and tiers](https://ai.google.dev/gemini-api/docs/pricing), [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits), [video](https://ai.google.dev/gemini-api/docs/video-understanding), [speech generation](https://ai.google.dev/gemini-api/docs/speech-generation).
- Fallback: local FFmpeg/FFprobe/Librosa/faster-whisper, deterministic validators, or human review; mark missing multimodal interpretation as partial.
