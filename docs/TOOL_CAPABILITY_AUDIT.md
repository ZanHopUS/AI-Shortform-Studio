# Tool Capability Audit — AI Short-form Studio

> Historical snapshot. Superseded for current status by [FINAL_TOOL_CAPABILITY_REPORT.md](FINAL_TOOL_CAPABILITY_REPORT.md) (2026-12-01), which incorporates the later CapCut text-only collaboration verification and final audit. Do not use the old “CapCut cloud draft blocked” row as current status; its upload/effect/export limitations still apply.

Ngày 2026-12-01 | Nhánh `dev`, HEAD `371d0a8` | Scope: công cụ trong requirements/config/adapters/skills của workspace, plugin CapCut, công cụ đã được phép cân nhắc cho Music; Chess chỉ khảo sát định hướng. Không kiểm toán toàn bộ skill cá nhân hoặc các plugin ngoài phạm vi Studio. Không chạy Music Completion, không sửa tính năng sản phẩm, không cài, upload, Gemini request, mua credit hay publish.

Registry đọc theo nhu cầu: [knowledge/tools/README.md](../knowledge/tools/README.md); ma trận chi tiết [workflows.md](../knowledge/tools/workflows.md). Status phân biệt **VERIFIED** theo bằng chứng cụ thể, **DOCUMENTED** theo nhà cung cấp, **BLOCKED**, **NOT VERIFIED** và **NOT INSTALLED**. Kết quả lịch sử không phải chứng minh hoạt động hôm nay.

## Kiểm tra thực tế trong audit

| Hạng mục | Kết quả và bằng chứng |
|---|---|
| HyperFrames launcher | Offline pinned `0.9.106`: `--version` và `--help` exit 0; npm cache workspace, telemetry tắt. Đây chỉ là launcher/command discovery, không chứng minh render. |
| HyperFrames render | **BLOCKED**. Batch 1 từng PASS 6s 1080p; lần khôi phục Music gần nhất `artifacts/music-mvp2/hyperframes-results.json`: static 1s FAIL, exit 1, 9,563s, `Target closed`/Chrome crashpad. Không lặp cấu hình sau hai vòng phục hồi chưa có thay đổi liên quan; trạng thái render thời điểm audit chưa được đo mới và không coi đã khắc phục. |
| FFmpeg/FFprobe | 7.1 / 2023 git; synthetic 5-frame null decode exit 0, FFprobe đọc fixture MH01 native 1080×1920, 30 fps, 30 frames. `ass`, `subtitles`, `loudnorm`, `sidechaincompress`, `scdet`, `astats` có trong filter list. Điều này không kiểm chất lượng mọi filter hoặc codec. |
| CapCut | `capcut_get_profile` trả tài khoản, có 30 MCP tools và 9 skill. Không lộ ID trong báo cáo. **Cloud draft/Edit/browser BLOCKED**; search có bằng chứng MH01, giá/quyền chưa được tool xác minh. [Registry chi tiết](TOOL_CAPABILITY_REGISTRY.md), [schema 30 tools](evidence/capcut-mcp-schemas-2026-12-01.md). |
| Runtime | Python 3.12.6, Node 24.14.1; package versions từ metadata môi trường, librosa 0.11.0 trong thư mục isolated; danh sách pin ở ba `requirements-*.txt`. Version không tương đương test mọi chức năng. |
| Chi phí và tài nguyên | Audit không gọi Gemini/TTS/generation, không upload, không mua; compute probe local nhỏ. Không đo CPU/RAM trong audit; evidence cũ có benchmark riêng. |

Không lặp phân tích bài hát/ASR, không render lại prototype, không dùng tài nguyên cá nhân mới. Kết quả 40/40 unit, 13/13 Batch 1 và 12/13 integration được lấy từ [Music MVP report](music/MUSIC_MVP_REPORT.md), không khẳng định chạy lại trong audit. Integration thiếu Final Knowledge cũ vẫn FAIL.

## Đối chiếu và chức năng chưa tận dụng

| Công cụ | Đã dùng / được kiểm chứng | Khả năng upstream đáng xem xét | Điều kiện trước khi dùng |
|---|---|---|---|
| HyperFrames | Composition, preview, snapshot lịch sử; CLI offline hiện chạy | `timeline`, `audio`, `beats`, `compare`, `grade-compare`, `normalize-audio`, `transcribe`, TTS/model theo `--help` bản 0.9.106 | Kiểm tra help/skill và fixture cụ thể, license, model, RAM và cost; render hiện BLOCKED. [Source](https://github.com/heygen-com/hyperframes), [CLI](https://hyperframes.app/docs/5-packages/cli). |
| FFmpeg/FFprobe | Metadata, scene hard-cut, mix, ASS, native composition và decode | `scdet`, loudnorm 2-pass, `ebur128`, audio filters, segment/concat có thể thay code xử lý trùng | Mỗi filter/codec cần test đầu ra thực, không hứa tương đương video editor; source [filters](https://ffmpeg.org/ffmpeg-filters.html), [license](https://ffmpeg.org/legal.html). Build thực `--enable-gpl --enable-version3`, có libx264/libass; khi phân phối kiểm nghĩa vụ của build và asset. |
| CapCut | Profile và search thực | Schema/skill mô tả tự động caption, catalog, AI rough cut, cloud draft & version conflict | Cloud draft BLOCKED; thao tác chưa test, giá/quyền asset unknown, không tự lách bằng API nội bộ. [9 skill và chi tiết](../knowledge/tools/render-and-edit.md). |
| Gemini REST/TTS | Một video synthetic JSON và một TTS lịch sử có phép; local quota/cache/fallback | [File API, timestamps](https://ai.google.dev/gemini-api/docs/video-understanding), [speech](https://ai.google.dev/gemini-api/docs/speech-generation), schema outputs | Adapter hiện giới hạn inline MP4 5 MiB; File API chưa triển khai. Xác nhận consent/quota/model/giá từng lần, không coi output AI là đo đạc; [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits), [pricing](https://ai.google.dev/gemini-api/docs/pricing). |
| faster-whisper | Whisper base local 3s nói VI WER 0,1; CPU int8 | [VAD, batch, timestamps](https://github.com/SYSTRAN/faster-whisper); adapter hiện VI cố định, VAD off | Chưa benchmark giọng hát/tiếng Anh/timing. Model local converted provenance/license chưa rõ; không suy accuracy production. |
| Librosa/SciPy | Onset/tempo/beat, energy, cache; Music thực và synthetic | [Librosa](https://librosa.org/doc/0.11.0/generated/librosa.beat.beat_track.html) có onset envelope, tempogram và features | BPM và beat là ước tính, cần nghe; phương pháp hiện giữ waveform/STFT trong RAM, nên benchmark tệp dài trước. |
| WhisperX / Demucs / Audio Separator | Được phép cân nhắc cài nhưng chưa cài/test | Alignment/stem theo [WhisperX](https://github.com/m-bain/whisperX), [Demucs](https://github.com/facebookresearch/demucs), [Audio Separator](https://github.com/nomadkaraoke/python-audio-separator) | License model/weights riêng, bộ nhãn và resource benchmark; Demucs repository archived. Không tự cài hàng loạt. |
| Shared Studio core | Schema, gates, checkpoints, cache, creative, QA và handoff | JSON Schema error tree và deterministic reuse | [jsonschema](https://github.com/python-jsonschema/jsonschema/blob/main/docs/validate.rst) không mặc định enforce `format`; `tools.validators.contracts.validate` đã truyền `FormatChecker()`, nhưng vẫn cần test định dạng và schema cụ thể. |

## Ma trận lựa chọn công cụ

| Nhu cầu | Music | Chess — định hướng, chưa triển khai | Knowledge |
|---|---|---|---|
| Phân tích | FFprobe + Librosa/SciPy; faster-whisper chỉ gợi ý speech | PGN/FEN: ứng viên python-chess; engine Stockfish chỉ khi được duyệt | FFprobe/scene/keyframes + faster-whisper; Gemini tùy quyền |
| Sáng tạo/motion | Timeline + FFmpeg khi phù hợp; HyperFrames khi hồi phục | Cờ SVG/HTML + timeline; HyperFrames/FFmpeg sau kiểm chứng | Creative + HyperFrames khi hồi phục; FFmpeg fallback theo scope |
| Audio/caption | Rights từng nền tảng + mix/ASS; human verify lời | WAV/TTS có phép + captions | supplied voice hoặc TTS được phép, FFmpeg duck/SRT |
| Bàn giao | QA + Gate C; MP4/WAV/SRT/source | Validate nước đi + QA/Gate C; package tương tự | Narration coverage + QA/Gate C; package tương tự |
| CapCut | Manual handoff; cloud draft BLOCKED | Manual handoff | Manual handoff |

Chess chỉ có discriminator/khả năng mở rộng timeline trong code, **không có bằng chứng workflow chess hoặc engine đã triển khai**. [python-chess](https://python-chess.readthedocs.io/en/latest/) mô tả PGN/legality/UCI, [Stockfish](https://github.com/official-stockfish/Stockfish) là ứng viên engine; hai công cụ không được coi đã cài/phê duyệt, và license GPL khi phân phối cần đánh giá trước.

## Quyết định kiến trúc đề xuất

| Quyết định | Module / lý do |
|---|---|
| Giữ | Workspace/gates/checkpoint, schemas, rights, quota guard, cache integrity, validation, usage và handoff: đây là authority và bằng chứng mà công cụ ngoài không thay thế. |
| Giữ và phối hợp | FFmpeg/FFprobe cho media/mix/QA; HyperFrames cho authored motion khi render phục hồi; CapCut search và manual handoff. Không mặc định renderer HyperFrames khả dụng. |
| Đơn giản hóa sau benchmark | Các phép beat/scene/loudness trùng giữa SciPy, Librosa, FFmpeg và HyperFrames: chọn adapter rõ theo task, tránh thêm thuật toán; không xóa fallback hiện hữu trong audit. Có thể xem consolidation hai đường mix nhưng phải giữ behavior/gates và regression trước khi sửa. |
| Cân nhắc thay thế có điều kiện | Với Chess tương lai, ưu tiên engine/parser upstream thay luật/nước đi tự viết; với singing alignment/separation, chỉ chọn model sau ground truth, provenance, license, hiệu năng và được duyệt. Không cài trong audit. |
| Không tự xây | Render engine, editor/timeline CapCut, MCP server không chính thức, công cụ phân tích cờ tổng quát, AI TTS/ASR model riêng, thư viện tách stem riêng. |

Giới hạn miễn phí không đồng nhất: local binaries không có phí provider nhưng tốn tài nguyên; license khi phân phối khác quyền media. Gemini Free Tier và CapCut tài sản thay đổi theo model/khu vực/tài khoản; xác nhận giá, rights và quota trước hành động. Số quota `1/12000/3` là cap nội bộ, không phải quota nhà cung cấp. Điều khoản CapCut được tìm thấy là [bản Mỹ](https://www.capcut.com/clause/material-license-agreement), không suy ra giấy phép YouTube/TikTok tại Việt Nam.

## Bằng chứng và việc chưa kết luận

Nguồn local: `config/studio.json`, `requirements-p1.txt`, `requirements-batch01.txt`, `requirements-music.txt`, `skills-lock.json`, `.agents/skills/`, `tools/adapters/`, `tools/scripts/`, `tools/workflows/music/`, `schemas/`; [Batch 1](BATCH_01_REPORT.md), [Batch 2](BATCH_02_REPORT.md), [MH01](music/MH01_REPORT.md), [Music MVP](music/MUSIC_MVP_REPORT.md), [evidence tóm tắt audit](evidence/tool-capability-audit-2026-12-01.json). Trạng thái Librosa của MH01 là lịch sử trước khi cài; audit này xác nhận version 0.11.0. `artifacts/` chứa log cục bộ không đưa vào Git.

Chưa có phép đo chính xác chi phí/model quota theo tài khoản, benchmark hát có ground truth, khả năng thực thi mọi lệnh HyperFrames, CapCut cloud edit hay tích hợp Desktop, và native HyperFrames render mới. Các khoảng trống này không được coi PASS; không gán MQS hoặc suy nguồn cấp quyền từ việc tool trả kết quả.
