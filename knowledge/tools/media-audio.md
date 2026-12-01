# Media, audio, ASR registry

Updated 2026-12-01. Full evidence/status by tool: [Final Tool Capability Report](../../docs/FINAL_TOOL_CAPABILITY_REPORT.md#3-media-intelligence-audio-and-gemini).

| Tool | Installed pin / I/O | Evidence and safe use |
|---|---|---|
| FFmpeg/FFprobe | 7.1 / 2023-02-13; streams, frames, encode/decode, filters | Synthetic native Full HD and H.264/AAC fixture full decode pass. Use absolute pinned paths; bare PATH commands broken. FFmpeg build GPL/version3; review distribution obligations. |
| Python | 3.12.6 | Local validators/adapters and deterministic processing. |
| NumPy / SciPy | 2.2.6 / 1.18.1 | Installed/importable for numeric/signal processing; no separate task benchmark. BSD-3-Clause packages. |
| Librosa | 0.11.0, isolated site packages | Real 253.8s audio cold analysis 29.41s, cache hit 0.072s; synthetic click beat P/R 11/13 and 11/11 at ±100ms. Real BPM 172.27 unverified; onset candidates are not guaranteed beats. ISC. |
| faster-whisper / CTranslate2 | 1.2.1 / 4.9.1, base CPU int8 in .tools/python-env | VI speech regression passes with the project Python. EN is selectable and still needs a music-specific benchmark. |
| WhisperX | Not installed | Word alignment/VAD is candidate only; BSD-2-Clause code, separate models/licenses and resource requirements. No benchmark. |
| Demucs / Audio Separator | Not installed | No stem benchmark. Demucs code MIT does not settle model-weight usage terms; Audio Separator also needs model-specific review. Do not install without ground-truth sample/need. |

Studio P3 local adapters verified metadata/keyframes/scene candidates/cache on synthetic media; beat detector is RMS-positive-onset candidates. Cache invalidation covers bytes, options and dependency fingerprint. Singing needs human-corrected transcript/time ground truth; ASR and alignment do not establish lyric correctness by themselves.

Use per-purpose cache keys. Lyrics edit should not rerun audio decode/ASR; changed source/audio invalidates derived offsets. Preserve originals and local rights notes. Use SRT/ASS as delivery formats, not canonical lyric truth.

Music accepts SRT, WebVTT, LRC and basic ASS, maps full-song cue times to an excerpt and supports a separate translation track. A clipped lyric line loses word timing. Karaoke needs named human verification.
