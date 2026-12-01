# Final Tool Capability Verification

**Ngày:** 2026-12-01 (Asia/Saigon) · **Branch:** `dev` · **Baseline:** `0f71f3c` · **Working tree trước tài liệu:** sạch.
**Phạm vi:** audit công cụ và cập nhật registry; không sửa sản phẩm, project Music, cloud draft, tài nguyên, quota hay billing; không upload, publish, commit hoặc push.

## Kết luận điều hành

- **Local custom production:** khả thi có điều kiện bằng Python/Pillow + FFmpeg/FFprobe cho fixture, audio/subtitle/motion đã kiểm chứng. HyperFrames HTML source còn dùng được, nhưng Chrome capture ở trạng thái **BLOCKED** trong bằng chứng mới nhất; không được coi route render native là phục hồi.
- **CapCut:** MCP 0.3.3 có 30 schema, plugin có 9 skills. Draft cloud **text-only** đã tạo/lưu/mở và cộng tác tuần tự được kiểm chứng; builder chính thức có nhiều operation trên snapshot được mô tả nhưng chưa round-trip với provider. Video upload của hai fixture đều **UNKNOWN**; không upload lại. Media timeline, effects application, paid/free, 1080p/4K/30/60fps và Desktop còn chưa xác minh.
- **Gemini API:** REST adapter local đã có; trước đây có 1 video multimodal và 1 TTS request được người dùng cho phép. Output/tokens quan sát được nhưng billing dashboard/Free Tier không độc lập xác minh. Không gọi mới trong audit.
- **Audio:** faster-whisper đã kiểm tra trên một mẫu lời nói tiếng Việt 3 giây (WER 0.1 trên mẫu đó); không nói lên chất lượng lời hát. Librosa đã phân tích nhạc thực, có cache; beat estimate và lyric word timing chưa có ground truth đủ để nghiệm thu. WhisperX, Demucs, Audio Separator chưa cài/benchmark.
- **Music Completion:** đề xuất prompt triển khai rút gọn nằm ở [MUSIC_COMPLETION_IMPLEMENTATION_PROMPT.md](music/MUSIC_COMPLETION_IMPLEMENTATION_PROMPT.md). Không triển khai Music trong đợt audit.

Không có capability nào được nâng trạng thái chỉ vì tài liệu có nhắc đến. Status per-tool, use-case matrix, limits và fallback nằm trong [Registry](../knowledge/tools/README.md) và evidence JSON.

## 1. CapCut — ba lớp khả năng

### Sản phẩm CapCut

CapCut Web/Desktop là editor có UI timeline, media, captions, fonts, effects, filters, transitions, keyframes, templates và export; các menu/sản phẩm được tài liệu CapCut mô tả **không chứng minh chúng sẵn có hoặc miễn phí trong tài khoản/region hiện tại**. CapCut Help ghi Auto Lyrics generation hiện chỉ có ở Mobile; Web/Desktop có thể sửa track subtitle/lyrics đã có, không suy ra khả năng tạo lyric track bằng MCP. Export profile và Pro-gating phụ thuộc platform, nguồn, thiết bị, account và khu vực. [Auto Lyrics availability](https://www.capcut.com/help/entrance-to-auto-lyrics), [export profiles](https://www.capcut.com/help/export-videos-in-capcut), [Pro export](https://www.capcut.com/help/join-capcut-pro-for-exporting).

### MCP 0.3.3 và 30 tool schemas

Profile đã trả nickname `Hợp Trịnh Văn775`; đây không phải chứng cứ về account ID/quyền thương mại. Thử nghiệm cloud draft chỉ gồm chữ đã chứng minh một vòng tuần tự: Codex đọc snapshot, phát hiện stale sau thao tác người dùng trên Web, thêm lớp chữ, lưu lại và giữ cả hai thay đổi. Không chứng minh conflict đồng thời hoặc bất kỳ loại segment nào khác.

| Nhóm | Tool IDs (đủ 30) | I/O và tự động hóa | Kết quả / trạng thái |
|---|---|---|---|
| Identity | `capcut_get_profile` | Đọc profile nickname | **VERIFIED** profile trả kết quả; formal permissions/account ID chưa biết |
| Upload | `capcut_asset_upload_credential`, `capcut_attachment_upload` | Credential handoff, upload attachment → media resource/VID dự kiến | **UNKNOWN** hai lượt video: uploader không trả kết quả; không retry cùng tệp |
| Resolve | `capcut_batch_media_url` | Media IDs/VID → URL/asset metadata dự kiến | **DOCUMENTED**, chưa round-trip asset |
| AI rough cut/plans | `capcut_ailab_start_edit`, `capcut_ailab_poll_edit_progress`, `capcut_ailab_submit_plan_response`, `editing_plan` | Submit footage task, poll, trả lời plan | **DOCUMENTED / NOT_TESTED**; không submit vì cost/credit chưa được xác định trước |
| Captions | `auto_caption_submit`, `auto_caption_query` | Media resource + language → caption job/results | **DOCUMENTED / NOT_TESTED**; speech captions ≠ Auto Lyrics; chưa gọi |
| Draft lifecycle | `start_stdraft_session`, `check_stdraft_state`, `get_stdraft_snapshot`, `push_stdraft_snapshot` | Session/package ↔ cloud snapshot | **VERIFIED giới hạn**: text-only tạo, mở, save và serial reconcile; video/audio/effect round-trip chưa test |
| Asset discovery/audio | `search_capcut_material`, `background_music` | Query category và material listing/card | Search trả kết quả cho music/SFX/font/text-effect/text-template/face-effect/transition/filter; **VERIFIED discovery only**. Search video_effect query trả 0. Chưa apply, không biết giá/license. Background music material workflow **DOCUMENTED**, chưa đặt vào timeline |
| Template | `capcut_template_search`, `capcut_template_search_poll_v2`, `templates_preview_v2` | Search → poll → metadata preview | 3 template search/preview kết quả; **VERIFIED discovery only**, chưa apply/replace media/export |
| Image generation | `prepare_for_image_generation`, `capcut_image_generate` | Parameter card → generation | **DOCUMENTED**, chưa test; có thể tính credits. Không chạy |
| Video generation | `prepare_for_video_generation`, `capcut_video_generate` | Parameter card → generation job | **DOCUMENTED**, chưa test; credits/paywall possible. Không chạy |
| Generation lifecycle | `capcut_generation_poll`, `capcut_generation_cancel`, `capcut_get_generation_card`, `generation_result`, `billing_confirmation` | Poll/cancel/render/result/billing confirmation | **DOCUMENTED**, không submit generation; phí không thể xác nhận từ schema |
| Preview/tracking | `video_preview`, `prepare_local_tracking` | Preview hoặc tracking setup | **DOCUMENTED**, chưa kiểm tra tracking accuracy/round-trip |

Toàn bộ schema: [30-tool snapshot](evidence/capcut-mcp-schemas-2026-12-01.md). Tên tool không phải bằng chứng implementation PASS.

### 9 skills CapCut

Đọc skill source tại cache plugin 0.3.3; skills hướng dẫn quy trình/validation, không tạo endpoint thêm.

| Skill | Ý nghĩa được tài liệu hóa | Giới hạn evidence |
|---|---|---|
| `capcut-stdraft-builder` | Validate và áp operation trên STDraft snapshot: video/audio/text/text-template/video-effect/filter/transition; update/remove material, placement, caption text | **DOCUMENTED**; chỉ text snapshot được round-trip thực tế. Không phải editor tổng quát; không chỉnh raw JSON nội bộ |
| `capcut-upload` | Credential + upload local/attached media | **UNKNOWN** kết quả fixture upload; yêu cầu URI/finalization thực tế chưa xác minh |
| `generate-media` | Dùng generation cards, submit/poll/result cho image/video | **DOCUMENTED**, có thể dùng credits/paywall, chưa chạy |
| `mcp-auth` | Khôi phục xác thực/kết nối MCP | Profile hiện đọc được; không coi là quyền editor. Không gọi OAuth/logout |
| `motion-video` | Lập nội dung motion video, chọn route CapCut hoặc local renderer | Tận dụng local source; provider render không chứng minh |
| `presentation-slides` | Tạo/chỉnh/xuất slide/presentation qua CapCut | Ngoài core shortform; chưa test |
| `search-templates` | Tìm, poll và hiển thị template cards | Discovery **VERIFIED**; apply/edit/export **NOT_TESTED** |
| `video-editing` | Draft editing, captions và post-editing workflow | Text edit **VERIFIED**; nhiều edit actions chỉ được mô tả |
| `web-collaborative-editing` | Browser Use mở editor, thao tác UI, reconcile snapshot và tiếp tục | Serial text flow **VERIFIED**; simultaneous conflicts, undo/version durability, media layers **NOT_TESTED** |

### Capability matrix CapCut

| Capability | Sản phẩm / UI | MCP | Browser Use / người dùng | Trạng thái cuối và fallback |
|---|---|---|---|---|
| Auth/account/workspace/edit permission | Profile và editor tùy login/account | Profile hoạt động; profile không liệt kê quyền chi tiết | Browser Web logged-in từng dùng; nickname MCP khớp ở một lần nhưng ID không đối chiếu | Profile **VERIFIED**; formal Edit scope **PARTIAL** (text-only edit); account identity definitive **UNKNOWN**. Nếu draft sai account, dừng và user chọn đúng |
| Upload photo/video/audio; existing media | UI import được mô tả | Upload credential/attachment; resolve URI | User có thể import thủ công trong Web/Desktop | Local fixture upload **UNKNOWN**; media import bằng UI chưa audit end-to-end. Không retry cùng fixture; user import trước nếu cần |
| Create/read/edit/save/reopen draft | Có editor | STDraft lifecycle + builder ops | Editor Web đã mở draft; serial user/Codex text edit | Text-only **VERIFIED**; video/audio draft **NOT_TESTED**. Local handoff MP4/WAV/SRT/HTML |
| Snapshot/version/conflict | UI editor có state | stale check + get/push snapshot | Browser quan sát trực tiếp | Serial text reconcile **VERIFIED**; version history & simultaneous merge/conflict **NOT_TESTED**. Fetch latest/base hash and stop on stale |
| Timeline/tracks/layers/trim/split/merge/crop/resize | CapCut product UI exposes editing capabilities by product | Builder documents video/audio/text and placement; source range, layers, scaling; no general split/merge primitive proven. No independent native timeline endpoint | Human can manipulate in UI; not audited operation by operation | **PARTIAL/DOCUMENTED**. Crop/resize via scale/position docs, exact crop not verified. fallback local FFmpeg/HyperFrames |
| Music/SFX, mix, fade, speed, vocal sep | Product UI/catalog | Search + background material; builder audio material with offsets/volume | User placement via UI | Discovery only; no audio apply/export test. Fade/speed/separation **NOT_TESTED**; avoid inferred rights and use local FFmpeg or user-provided cleared track |
| Auto lyrics, captions, karaoke, translation, timestamps | Auto Lyrics generation Mobile-only per Help; caption editing Web/Desktop documented | auto_caption submit/query speech caption; builder caption text update | User may create/edit lyrics in supported UI or import SRT | New Auto Lyrics through Web MCP **NOT_SUPPORTED**; existing track editing **DOCUMENTED**; MCP caption recognition **NOT_TESTED**. Use licensed transcript + local alignment; never infer karaoke timing |
| Fonts/text animation/templates | Product catalog/UI | Material search; builder text/text-template/style; no animation keyframe proven | Human chooses/apply UI styles | Search **VERIFIED**; application **NOT_TESTED**. Static text round-trip verified only. HyperFrames/GSAP for authored animation |
| Effects, filters, transitions, keyframes, tracking, masking | UI features vary | Builder documents effects/filter/transition segments; no general keyframes/tracking/masking verified; tracking preparation tool is not proof of applied tracking | Human apply in UI | Catalog discovery verified; use **DOCUMENTED/NOT_TESTED** for apply; manual QA or local GSAP/FFmpeg |
| Template search/preview/apply/replace/edit/export | Product templates | search/poll/preview | User can apply through editor UI | Discovery **VERIFIED**, actual apply and replacement **NOT_TESTED**; user operation required |
| AI editing, AI Lab, image/video gen, TTS | Product has AI areas, varying credits/plan | AI Lab plans, generation cards/lifecycle. No TTS capability confirmed by current 30-tool schema | User can use UI subject to credits/plan | **DOCUMENTED/NOT_TESTED**. Credit actions out of scope. Gemini TTS previously separately tested, not CapCut TTS |
| Export profile/watermark/download | Product export UI | No provider export inspection file verified | User saw export completion and reported download in earlier text-only draft | UI completion/download user report **PARTIAL**. Local file profile, 1080/4K, fps, watermark, decode/checksum **NOT_VERIFIED**. CapCut Web 720/30 menu evidence isn’t output evidence |
| Desktop integration | Native application product | MCP not proven connected to Desktop data | No Desktop operation tested | **NOT_TESTED**. Fallback manual Web or local exports |
| Web + MCP + Browser Use | Separate interfaces | MCP uses cloud/API tool surface | Browser controls integrated Web DOM, screenshot, clicks; does not introspect Desktop | Serial text collaboration proven. No general two-way editable project conversion between Web/MCP/local |

**Cost/rights:** CapCut Help lists one AI credit as US$0.01 and documents paid/Pro export/material restrictions. This is policy evidence, not a price quote for this account or every action. Stop on credit/purchase/Pro prompt; no generation, caption job or AI Lab request was submitted. Search metadata, including mute flags, does not grant rights. Check item-specific license, territory, commercial label and platform. [Credits](https://www.capcut.com/help/credits-in-capcut), [commercial/legal](https://www.capcut.com/trust/legal), [asset materials license](https://www.capcut.com/clause/material-license-agreement).

## 2. Local render, browser and animation

| Tool/version | Input → output; automation | Evidence/status, cost/license, limit and fallback |
|---|---|---|
| HyperFrames CLI 0.9.106; Node 24.14.1 | HTML/CSS/JS + media + timeline → preview/snapshots/MP4/WebM; CLI + GSAP; package Apache-2.0 | Version/help **VERIFIED**; historical native 6s 1080p render **VERIFIED at that time** (79.68s, sampled peak tree RSS 1.70GB); later 1s watchdog timed out before Chrome, and latest render failed `Target closed` (9.563s). Current render **BLOCKED**, don’t retry unchanged setup. Official launcher’s npx/cache root discrepancy is suspected but not conclusively root-caused. No cloud fee; browser RAM/Chrome capture is limiting. Use native FFmpeg for composition it can represent, keep source HTML and identify route accurately. [CLI docs](https://hyperframes.app/docs/5-packages/cli), [engine](https://hyperframes.app/docs/5-packages/engine). |
| HyperFrames features not used | CLI 0.9.106 help lists timeline read/move/trim/split/set/duplicate/delete/apply/undo/ids, snapshot, keyframes, compare, measure, audio, beats, transcribe, TTS, remove-background, normalization, grade comparison, preview | **DOCUMENTED, NOT_TESTED individually** in current installed environment. `whisper-cpp`, Kokoro missing in doctor; therefore transcribe/TTS not ready until dependency/license/resource check. Background removal model/license/resource unknown. Beats/audio can be local but no output accuracy evidence here. HyperFrames runtime frame seeking requires deterministic/seek-safe JS. Do not map every CLI feature to a verified GUI/editor. |
| HTML/CSS/JS + GSAP | Timeline-driven HTML composition → frames rendered by HyperFrames or browser; local deterministic DOM animation | **PARTIAL**: P1 FFmpeg/Pillow verified motion/text Vietnamese; historical HyperFrames sample motion verified; GSAP local vendor exists, bundled version evidence 3.15.0 while package alias says 3.14.2 (needs pin reconciliation). Existing Studio skills specify seek-safe GSAP. No arbitrary React app required. GSAP license “Standard” license must be checked for intended use if separately redistributed; bundled vendor origin/version is project evidence, not proof of separate package rights. Fallback CSS/SVG/canvas + FFmpeg. |
| FFmpeg 7.1 Gyan essential, FFprobe 2023 build | Native inputs → encode/decode, filters/mux, JSON stream metadata | **VERIFIED**: native 1080×1920 30fps Vietnamese text/motion+audio fixture, full decode; 2s H.264/AAC fixture metadata/full decode. Build enables GPL/version3, libx264/libass; build is GPL-licensed combination, consider distribution obligations. Local CPU/disk only. `ffmpeg`/`ffprobe` command bare resolves broken Panda3D shim (`WinError 623`); use pinned `.tools/ffmpeg/bin/*` absolute paths. Not a multitrack editor; derive scene source/timeline and preserve it. [Filters](https://ffmpeg.org/ffmpeg-filters.html), [legal](https://ffmpeg.org/legal.html). |
| Codex integrated Browser Use | Live browser DOM/screenshot + click/type/navigation through official Node REPL/browser skill | **VERIFIED** in previous CapCut session for Web page and serial text operation. It operates browser tab, not CapCut Desktop or local MCP snapshot semantics by itself. No action in this audit. Fallback: user opens Web and performs import/edit. |

Official HyperFrames docs also mention CLI `tts` (Kokoro) followed by `transcribe` for word timestamps, timeline tools and preview; these are feature documentation, not evidence that required binaries/models are installed or current rendering succeeds. [HyperFrames CLI](https://hyperframes.app/docs/5-packages/cli), [engine capture](https://hyperframes.app/docs/5-packages/engine).

## 3. Media intelligence, audio, and Gemini

| Tool/version | I/O and automation | Status, license/cost and limits; fallback |
|---|---|---|
| Python 3.12.6, NumPy 2.2.6, SciPy 1.18.1 | Arrays, signal processing, contracts/scripts | Dependencies import and are used by local deterministic adapters; package capability alone not separate benchmark. NumPy BSD-3-Clause, SciPy BSD-3-Clause; local CPU. Keep lazy imports. |
| Librosa 0.11.0 (isolated `.tools/music-deps`) | Audio decode/features/onset/tempo/chroma; local analysis JSON/cache | **PARTIAL/VERIFIED**: real ~253.8s track analysis cold 29.41s, cache hit 0.072s; synthetic click beat precision 11/13, recall 11/11 ±100ms. Real song estimated BPM 172.27 remains unverified; no singing timing ground truth. ISC, local compute. Do not treat onset as beat or ASR as lyric truth. |
| faster-whisper 1.2.1 / CTranslate2 4.9.1, model base CPU int8 | Speech audio → segment/word text and timestamps | **PARTIAL**: local VI spoken 3s sample WER 0.1; 7.161s and sampled RSS 318MB in MH01 evidence; Batch1 different run 11.32s. This is speech only; no singing WER/timing evidence. Code MIT; model weights under separate model card/license, provenance not independently confirmed. Reuse local cached model; manual transcript fallback. |
| WhisperX | VAD/ASR alignment → word timing | Package/model not installed in evidence. **NOT_INSTALLED / NOT_TESTED**. Upstream code BSD-2-Clause, but alignment model/VAD weights and download/resource requirements are separate; no install/benchmark. Evaluate only on authorized human-aligned vocal ground truth before choosing. |
| Demucs / Audio Separator | Vocal/instrument stems | Not installed/benchmarked. **NOT_INSTALLED / NOT_TESTED**. Demucs code MIT; pretrained weight terms/fitness for commercial use require separate review; upstream archived. Audio Separator package and each model require license/weights/resource review. No install is necessary for this audit. Manual vocal transcript or user-provided stem fallback. |
| Gemini API REST adapter (repo, no SDK) | `generateContent`, <=5 MiB MP4 inline → schema validated JSON; TTS adapter separately creates audio; hashed cache, local quota guard | **PARTIAL**: Batch 1 actual one video request HTTP 200 with 546 video + 42 text prompt tokens; OCR errors and audio perception not proven. One authorized Gemini 2.5 Flash Preview TTS request HTTP 200, 120 input + 571 audio tokens. User said project is Free Tier/no billing, but dashboard not independently inspected. Guard 1 RPM/12k TPM/3 RPD is app-configured safety cap, not provider entitlement. Simulated 429/cooldown only. Inline cap 5 MiB; no File API or large-video chunking. No current request. Check current usage/limits before future use; default local/no-Gemini fallback. [Pricing/tier](https://ai.google.dev/gemini-api/docs/pricing), [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits), [video](https://ai.google.dev/gemini-api/docs/video-understanding), [speech](https://ai.google.dev/gemini-api/docs/speech-generation). |
| Gemini Web | Browser UI product | No Gemini connector/tool/account state was identified in this session. **NOT_TESTED** as a Studio integration; do not equate with API Free Tier. Manual browser use only, no cost/tier assumed. |

Gemini API prices and rate tiers change by model, project, usage and date. Official pricing page is the source of truth before use; a model being listed with a free tier is not assurance the user’s project/key is on it. No billing console access in evidence. Avoid sending private media; user’s earlier permission applied to a synthetic P1 fixture only, not future projects.

## 4. Combination models and interchange boundaries

| Production model | Recommended use | What transfers / does not | Present status |
|---|---|---|---|
| Local Custom Production | Motion-first faceless, typography, lyrics, repeatable QA | Canonical project/timeline + source media → HyperFrames HTML/GSAP or native FFmpeg → MP4/WAV/SRT. HTML source remains editable; flattened video does not preserve editor layers. | FFmpeg fixture **VERIFIED**; HyperFrames render **BLOCKED** now |
| CapCut-native | Footage-heavy cuts and human-led finishing | Media/UI project native to CapCut. MCP text-only snapshot proven; uploader uncertain, general native timeline round-trip unknown. | **PARTIAL**, user-side media import is fallback |
| CapCut Template-based | Fast trend/template composition when user approves template and rights | Search/preview metadata only; template apply/replacement/export not verified. No bidirectional mapping to Studio timeline assumed. | Discovery **VERIFIED**, apply **NOT_TESTED** |
| Hybrid Creative | Local authored title/animation/audio/visual + CapCut finishing | Transfer flattened MP4, WAV, SRT and optional source package. Re-imported MP4 is one flattened clip, not editable HTML/GSAP layers. CapCut audio/effects only after item and account price/license verified. | Architecture approved; upload/media handoff not verified via MCP |
| Collaborative Editing | User Web changes interleaved with Codex serial snapshot work | Read latest snapshot, compare package/stale state, apply only supported operations, push once. User manual Web edit can be read after stale check; no concurrent merge guarantee. Desktop state is unverified. | Text-only serial collaboration **VERIFIED** |

## 5. Selection matrix — Music, Chess, Knowledge

| Task | Preferred route | Secondary route | Gate / status |
|---|---|---|---|
| Music: ingest, waveform, tempo/onsets, segment candidates | FFprobe + Librosa + NumPy/SciPy + FFmpeg | Gemini only for authorized visual/context analysis; CapCut search for discovery | Local analysis/cache **PARTIAL**; beat annotations/tempo **PARTIAL** |
| Music: lyrics and timestamps | Human-corrected transcript + faster-whisper only as draft; align only if WhisperX benchmark passes | User CapCut Mobile Auto Lyrics then export/edit track if user confirms availability; local SRT/ASS | Singing transcript/word timing **BLOCKED by ground-truth**; no automatic karaoke claim |
| Music: typography/motion/render | HTML/CSS/JS+GSAP → HyperFrames when fixed; otherwise native FFmpeg composition that fits | CapCut manual finishing | FFmpeg **VERIFIED**; HyperFrames current render **BLOCKED** |
| Music: final handoff | MP4/WAV/SRT + editable source + checksums | CapCut only after explicit cost/profile and manual media import | QA per actual file required; no publish |
| Chess: board/notation/clock overlays | Deterministic HTML/SVG/Canvas + GSAP timeline, then FFmpeg/HyperFrames | CapCut manual finishing for footage/template | No chess-specific benchmark in evidence; reuse local motion patterns, mark **NOT_TESTED** per chess output |
| Chess: move timing and source video scenes | Structured PGN/SAN + project timeline; FFprobe + scene/keyframe scripts | CapCut UI for footage arrangement | Existing tools not validated against a chess project; **NOT_TESTED** |
| Knowledge: narration + captions + graphics | Existing Knowledge workflow, faster-whisper draft, FFmpeg/HyperFrames route per environment | CapCut text-only collaborative finishing | Existing project revision 6 Gate C and checksums preserved in MH01 regression; current old native Final integration failure remains baseline issue |
| Knowledge: research/reference artifacts | Existing research/manifest/checkpoint and `knowledge-manager` skill; Gemini only with permission and valid quota | Human verified sources | Existing workflow retained; do not replace with new DB/framework |
| Any: reusable template | Search/preview CapCut, human opens/apply | Build local reusable motion templates from existing components | CapCut application not verified; local templates must preserve rights and provenance |

## 6. Module disposition and recommended architecture

| Disposition | Modules / decision |
|---|---|
| **Keep** | Shared project/workspace contracts, immutable sources, approvals/checkpoints, timeline as the single Studio authority, deterministic manifests and cache; FFmpeg/FFprobe pinned paths; Python media adapters; Librosa/faster-whisper when relevant; current Studio skills and official CapCut skills; Gemini REST adapter behind explicit consent/quota/caching. |
| **Harden / add only when next implementation needs it** | Capability receipt containing tool/model version, input hash, cost/rights source and verification level; scene dependency fingerprints; environment/path check for FFmpeg; timeline→render compiler adapter interface; provider-independent selection/rights ledger; lyric alignment evaluation harness with human labels. These are small extensions to existing contracts, not new frameworks. |
| **Replace / simplify** | Do not treat CapCut “available” flags or `asset_allowed` arguments as runtime proof; keep discovery separate from acquire/apply. Keep RMS onset detector named as onset candidate, not beat tracker. Use full explicit binary paths instead of ambiguous bare `ffmpeg`. HyperFrames official launcher should be repaired only when launcher/package path condition is changed and then one bounded smoke test. |
| **Do not build** | New render engine/editor, CapCut MCP server/API reverse engineering, bidirectional layer conversion, another ASR framework, database/server/frontend, Gemini proxy for this scope, custom CapCut template apply API, custom billing/quota claims. Do not install WhisperX/Demucs absent an authorized sample and measured need. |
| **Architecture** | `Project contract + Unified Timeline` owns timing/IDs/source maps → analysis adapters (FFprobe, Librosa, ASR, optional Gemini) → local renderer adapter (HyperFrames or deterministic FFmpeg) → QA/evidence/checkpoint → optional CapCut serial handoff. CapCut has its own native source of truth after human import/edit. Transfers are MP4/WAV/SRT + metadata/source bundle, never assumed two-way. On a CapCut edit: fetch latest snapshot/base revision; preserve human changes; modify only supported snapshot ops; re-read and validate; stop on conflict. |

### Template-based, Custom, Hybrid recommendation

Offer three choices at project start: **Template-based** for user-approved CapCut templates (search/preview proven; user applies until apply flow verified), **Custom Creative** for locally authored typography/motion with deterministic source, and **Hybrid Creative** as default for footage-heavy shorts: custom title/motion/audio prep locally, then user imports to CapCut for native finishing. Keep component reuse in existing library; do not represent template metadata as license, editable source, or zero-cost confirmation.

## 7. Evidence, tests, limitations

Existing tests are reused, not rerun: Batch 1 regression 13/13; Music unit 40/40, Batch 1 13/13, targeted 17/17, integration 12/13 with existing Knowledge Final missing. MH01 older unit 24/24 and integration 8/9 also record the same type of native-final blocker. These are historical run results, not tests performed for this documentation-only audit. CapCut expansion evidence records zero uploads in that audit, no generation/AI Lab/caption submissions, no billing changes, and no Music project change.

Evidence details and caveats: [batch summaries](evidence/), [CapCut expanded evidence](evidence/capcut-expanded-verification-2026-12-01.json), [MH01 report](music/MH01_REPORT.md), [Music MVP report](music/MUSIC_MVP_REPORT.md), [machine-readable final registry](evidence/final-tool-capability-2026-12-01.json). Timing/benchmarks are historical and fixture-specific; no new performance benchmark was run. Do not compare runs with different hardware/browser conditions as if controlled.

### Consolidated user support needed for future verification

1. If validating CapCut video operations: user manually imports the already prepared 2-second synthetic fixture into a disposable test draft and confirms it appears; Codex must first reconcile any known upload result instead of retrying UNKNOWN media. A local downloaded export path is needed for independent FFprobe/full-decode QA.
2. If measuring sung-lyric timing: supply/authorize one short vocal excerpt plus human-corrected words and word/line timestamps, including rights scope. Without that, no objective singing alignment metric can be claimed.
3. For a paid/credit prompt: do not proceed; a free account status report alone is insufficient. Any newly observed cost action requires a separate explicit approval.

No user action is needed to close this audit. These are prerequisites only if those exact blocked capabilities are later selected.
