---
name: reference-analyzer
description: Compare multiple authorized media references using cached local metadata/scenes and optional explicitly authorized Gemini analysis.
---

Use existing `tools.adapters.analysis.analyze`/`tools.adapters.media.reference`; load only chosen references. Keep each input hash, tool/dependencies/options, measured traits, inferred style, uncertainties and provenance separate. A reference is inspiration, not permission to copy its assets.

Gemini is optional: require Free Tier confirmation and permission for the exact upload. Check cache integrity before reuse. For large videos use the local proxy adapter with bounded duration/resolution and record proxy-to-original timestamps; keyframe/local summaries are the fallback. Do not upload the full original automatically or silently substitute proxies as original measurements.

Use the existing quota guard; stop on 429/cooldown, no request storms or paid escalation. Preserve raw results without API keys/base64. Human/local review remains available when API access or permission is missing.
