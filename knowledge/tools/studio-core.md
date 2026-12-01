# Studio skills and runtime registry

Updated 2026-12-01. Skills are procedural guidance, not runtime capability evidence. See [full report](../../docs/FINAL_TOOL_CAPABILITY_REPORT.md).

## Studio custom skills (9)

`video-studio` (workflow/orchestration), `creative-director` (creative brief/story), `reference-analyzer` (reference evidence), `video-production` (production/handoff), `quality-review` (technical/creative QA), `knowledge-manager` (knowledge preservation), `music-production` (Music workflow), `hyperframes` (HTML motion composition), `hyperframes-cli` (CLI command workflow). Preserve Knowledge skill and gates. No new skill/framework proposed in this audit.

## Runtime versions

| Runtime/dependency | Version/status | Note |
|---|---|---|
| Node | 24.14.1 | HyperFrames CLI 0.9.106 |
| HyperFrames local package | 0.9.106 | CLI works for version/help; current render blocked |
| FFmpeg / FFprobe | 7.1 / 2023-02-13 git | Pinned project paths; PATH shim failure |
| Python | 3.12.6 | project local environment |
| NumPy / SciPy | 2.2.6 / 1.18.1 | installed |
| faster-whisper / CTranslate2 | 1.2.1 / 4.9.1 | local CPU int8 sample tested |
| Librosa | 0.11.0 | `.tools/music-deps`, loaded lazily |
| WhisperX / Demucs / Audio Separator | absent | not installed or benchmarked |
| Gemini API | REST adapter; model set in local config | key configured locally; value not read/exposed for audit |
| CapCut | Plugin 0.3.3; 30 MCP schemas, 9 official skills | live discovery and text-only collaborative edit evidence |

Official sources and licenses are not the same as installed package/weights. Pin and review code, model weights, fonts, footage and media rights separately before redistributing output. No package was installed for this audit.
