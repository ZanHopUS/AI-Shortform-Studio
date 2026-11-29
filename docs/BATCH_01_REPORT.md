# Batch 1 — Foundation & Media Intelligence

**Ngày:** 29/11/2026 (Asia/Saigon). **Nhánh:** `dev`. **Phạm vi:** P1-R + P2 + P3; không triển khai P4 trở đi.

**Kết quả:** ba gate kỹ thuật đạt với các giới hạn chất lượng ASR/OCR được ghi bên dưới. Regression cuối: **13/13 tests, 13.535 giây (lần cuối, dùng cache ASR)**. Chờ người dùng nghiệm thu Batch 1. Ban đầu batch không cho commit/push; người dùng sau đó yêu cầu “push”, nên việc commit/push riêng `dev` được cho phép sau khi hoàn tất kiểm tra. Không merge hoặc thay đổi nhánh khác.

## P1-R — Integration Recovery

| Hạng mục | Kết quả và bằng chứng |
|---|---|
| HyperFrames CLI | **PASS**, pin `0.9.106`, cài tại `.tools/hyperframes`, Node v24.14.1 có sẵn |
| Skills chính thức | **PASS**, `hyperframes` + `hyperframes-cli` từ release `v0.9.106`, cài riêng `.agents/skills/`; `skills-lock.json` ghi nguồn/ref/hash. Đối chiếu nội dung SKILL.md trùng bản bundled trong CLI; không tự viết skill thay thế |
| FFmpeg | **PASS**, tái sử dụng binary 7.1 từ imageio-ffmpeg; bản sao trong `.tools/ffmpeg/bin/ffmpeg.exe` |
| FFprobe | **PASS**, binary Gyan `2023-02-13-git-2296078397` từ npm `@ffprobe-installer/win32-x64@5.1.0`; chạy metadata JSON và đếm frame thật |
| Doctor | Dependencies bắt buộc Node/FFmpeg/FFprobe/Chrome đều `ok: true`. Top-level `doctor.ok=false` vì thiếu **tùy chọn** whisper-cpp, Kokoro, MusicGen và Docker chưa chạy; không ghi doctor tổng thể PASS |
| Composition | **PASS** `check` thật: lint/runtime/layout/motion/audio không có lỗi; đã xem snapshot, mở preview và xác minh HTTP 200 |
| Render | **PASS**, HyperFrames thực, 6 giây, 1080×1920, 30 fps, 180 frame, H.264/yuv420p + AAC 48 kHz; chữ tiếng Việt, orbit/progress và tone. Source tại `examples/hyperframes-p1/` |
| QA xuất | **12/12 PASS** bằng FFprobe JSON, full decode A/V, PCM peak và mẫu frame. Đã xem contact sheet trích từ MP4, không chỉ snapshot trình duyệt |
| Gemini multimodal | **PASS transport/JSON**, một lần upload đúng MP4 tổng hợp được người dùng cho phép sau khi xác nhận Free Tier không billing; HTTP 200, model `gemini-3.5-flash-lite` |
| Gemini probe exit code | **PASS**, code 1 khi 404/429/network/malformed JSON/empty candidates; code 0 khi JSON hợp lệ. Kiểm thử mô phỏng, không gọi API lại |
| CapCut | Giữ **manual handoff** theo `P1_HANDOFF.md`. Chưa xác minh API/SDK Desktop chính thức và chưa import/export UI; không đánh dấu tự động hóa PASS |

Tải archive FFmpeg lớn từ Gyan không tiến triển, đã dừng và giữ file dở trong `.tools/`; không xóa cache. Thay bằng FFprobe npm và FFmpeg có sẵn. Không sửa PATH hệ thống hoặc cài global. Đường dẫn binary được cấu hình portable trong `config/studio.json`, đưa vào biến môi trường chính thức khi chạy HyperFrames.

### Benchmark thực

| Chỉ số | Đo được |
|---|---|
| Toàn lệnh render qua Skills launcher | **79.676 s** |
| Render do CLI tự báo | Khoảng **60.2 s**, khác phạm vi đo với toàn lệnh |
| RAM đỉnh tổng RSS cây process | **1,699,479,552 byte ≈1.58 GiB** |
| CPU cây process lấy mẫu | **100.594 CPU s**, khoảng **126.25% của một logical core** |
| Worker | **1**; auto chọn software GPU sau calibration |
| Chu kỳ lấy mẫu | 100 ms; có thể bỏ sót spike/process ngắn. Tổng RSS có thể đếm lặp shared pages, không phải private/physical RAM chính xác |

Không đặt ngưỡng tốc độ từ một mẫu. Bản 7.1 chưa phải bản FFmpeg 8.0.1 mà doctor nhắc cho so sánh loudness; không tuyên bố số loudness tương đương giữa các bản. Không benchmark cloud/hardware encode hoặc video dài.

### Giới hạn Gemini thực tế

API trả **588 input + 150 output = 738 token**. Response có chi tiết TEXT/VIDEO, không có AUDIO: lời mô tả “beeping” chưa chứng minh Gemini đã xử lý audio. JSON đúng cấu trúc nhưng OCR đọc **“Đủ đầu” thay “Đủ dấu”**, **“8 giây” thay “6 giây”** và mô tả progress bar chưa đúng. Không dùng các nhận xét này thay metadata/QA deterministic. Kết quả thô được giữ; không sửa rồi gắn nhãn là output của Gemini.

Người dùng xác nhận Free Tier; agent không vào billing/quota dashboard nên không khẳng định đã đối soát hóa đơn hoặc RPM/TPM/RPD nhà cung cấp. Không bật billing, grounding, cloud render hoặc feature trả phí; telemetry HyperFrames tắt.

## P2 — Workspace & Data Contracts

Đã triển khai `tools/scripts/workspace.py`, `tools/common.py`, `tools/validators/contracts.py`, **9 JSON Schemas Draft 2020-12** và cấu hình portable. Gồm project, production manifest, assets, hooks, style, summary, review, analytics và usage (schema áp dụng cho từng dòng ledger JSONL). Schema cho tài liệu creative/review không đồng nghĩa đã triển khai workflow P4/P6.

- Hai project độc lập `projects/batch01-a/`, `projects/batch01-b/`, đầy đủ thư mục theo contracts; dữ liệu private/local được ignore. Các thư mục library/knowledge chỉ là nền filesystem.
- ID ổn định, UTC timestamps, profile FPS hữu tỉ, frame end exclusive và quy tắc frame→audio sample round-half-up. Validator chặn schema sai, FPS denominator 0, đường dẫn tuyệt đối/traversal, trùng scene/overlap, duration và caption/audio range không hợp lệ.
- Lifecycle DRAFT→…→ARCHIVED; các gate A/B/C gắn revision; không có approval thì không chuyển qua gate. Sửa scene/revision và rollback làm mất hiệu lực approval. PUBLISHED chỉ ghi nhận bằng thao tác manual explicit; không có chức năng publish.
- Scene HTML ghi phiên bản bất biến; project revision và export reservation tăng riêng, không ghi đè source/export cũ. Export reservation chưa phải video đã render hoặc approved.
- Checkpoint snapshot các **managed JSON** với checksum, commit pointer bằng atomic replace; resume sửa lại các view bị ghi dở. Rollback tạo revision mới, giữ high-water mark scene/export và không đụng media gốc. Các file HTML scene có version được giữ nguyên; snapshot không sao chép toàn bộ media/cache.
- Kiểm thử: hai project cô lập; input sai; gate bị từ chối; approval invalidation; JSON ghi dở rồi resume; checkpoint checksum sai bị từ chối; rollback; scene/source bất biến; export không trùng; chuyển thư mục vẫn đọc được đường dẫn tương đối.

**Giới hạn vận hành:** single writer, không phải transactional multi-process engine. Atomicity cho snapshot/pointer; nếu mất điện giữa các lần materialize, dùng `resume` từ pointer. Các managed file chưa checkpoint sẽ trở về checkpoint gần nhất. Không có database/backend/editor/framework bổ sung.

## P3 — Media Intelligence

| Khả năng | Bằng chứng / giới hạn |
|---|---|
| Metadata | FFprobe streams/format JSON, SHA-256 và count_frames thật |
| Keyframe | Trích I-frame PNG và timestamp FFprobe; fixture có **6 keyframe** |
| Scene detection | FFmpeg scene score trên video downscale; phát hiện đúng **2.0 và 4.0 s** của fixture hard-cut. Không suy ra semantic scenes, chưa benchmark dissolve/flash/camera motion |
| Vietnamese ASR | faster-whisper 1.2.1 + Whisper base, CPU int8/2 thread; timestamp từng từ, local model. Một từ sai / 10 từ = **WER 10% trên mẫu này**, không phải accuracy toàn bộ tiếng Việt |
| Beat detection | NumPy/SciPy RMS onset; đúng **11 click** từ 0.5 đến 5.5 s, sai lệch kiểm thử ≤30 ms, BPM 120. Là onset detector; chưa đánh giá nhạc đa âm thực |
| Structured summary | Schema, input hash, tool/version/model, findings, uncertainty, raw_result và cache_key |
| Reference analysis | Đặc tính đo được (duration/FPS/dimensions/cuts) tách phần suy luận; không tự bịa style. Gemini quan sát riêng, có nhãn AI/uncertainty |
| Cache | Hash input + options + source/dependency/binary version; ASR thêm hash model. Cache hit không chạy lại analyzer; kiểm tra raw JSON và frame còn tồn tại. Đổi bytes/options/tool fingerprint làm cache miss |
| Quota guard | Reservation lưu disk, lock khi reserve; cap local 1 RPM/12,000 reserved TPM/3 RPD, cooldown 60–3,600 s. Đây là cap cục bộ bảo thủ, **không phải quota Google** hoặc token-count chính xác cho video |
| 429/fallback | Transport giả 429 được gọi **1 lần**, lần kế bị chặn cooldown, không retry storm hoặc lưu fallback thành cache thành công. Không cố làm cạn quota thật. Local/reference/manual luôn dùng được qua CLI |
| Lazy loading | Clean subprocess xác nhận import CLI không load NumPy/SciPy/faster-whisper/CTranslate2; chỉ load lúc chọn adapter |

Mẫu ASR: **NASA Voyager greeting tiếng Việt**, khoảng 2.929 s, public domain theo trang mô tả Wikimedia. SHA-1 tải về khớp giá trị trang công bố. Chỉ xử lý cục bộ, **không upload NASA clip**. Nguồn, license và SHA-256 trong evidence; [trang gốc](https://commons.wikimedia.org/wiki/File:Voyager_Golden_Record_greeting_in_Vietnamese.ogg), [NASA](https://science.nasa.gov/mission/voyager/golden-record-contents/greetings/).

Transcript gốc: “Chân thành gửi tới các bạn lời chào thân hữu.” ASR: “**Trân** thành gửi tới các bạn lời chào thân hữu.” Timestamp 10 từ monotonic, từ cuối kết thúc 2.78 s; thời gian lần ASR thành công đầu khoảng **11.347 s**. Đã gặp lỗi tương thích PyAV 19 với `metadata_errors`; adapter nay dùng FFmpeg decode PCM ndarray trước khi đưa vào Whisper, không vá thư viện hoặc downgrade môi trường chung. Transcript vẫn cần người sửa, không gọi là production-ready captions.

## Kiểm thử, checkpoint và evidence

[Bằng chứng tóm tắt có thể lưu Git](evidence/batch01-summary.json) chứa hash binary/model, versions, benchmark, regression và output Gemini/ASR có chú thích. Không chứa khóa, media hoặc request base64.

Bằng chứng chi tiết cục bộ trong `artifacts/batch01/`:

- `hyperframes-vi.mp4`, `decoded-contact.png`, composition runtime `hyperframes/` và `.hyperframes/artifacts/`.
- `hyperframes-{doctor,check,snapshot,preview,render}.*.log`, `hyperframes-*-metrics.json`, `p1r-media-validation.json`.
- `gemini-multimodal.json`, `gemini-quota.json`, `dependency-provenance.json`, `asr-evidence.json`, `p3-analysis-evidence.json`.
- `p2-tests.log`, `p2-p1r-tests.log`, `p3-tests.log`, **`regression-final.log` (13/13 OK)**. Log thất bại trung gian có thể đã được snapshot mới thay thế; báo cáo ghi rõ lỗi đã khắc phục, không coi chúng là kết quả cuối.
- Checkpoint theo phase: `checkpoints/P1-R.json`, `checkpoints/P2.json`, `checkpoints/P3.json`; snapshot project trong `projects/<id>/revisions/`. Checkpoint phase ghi hash evidence; project checkpoint ghi managed state để resume/rollback.

Lệnh tái chạy kiểm thử không gọi Gemini hoặc tải model:

```powershell
.tools/python-env/Scripts/python.exe -X utf8 -m unittest tests.test_batch01 -v
python -X utf8 scripts/p1/validate_evidence.py artifacts/batch01/hyperframes-vi.mp4
```

[Hướng dẫn Batch 1](BATCH_01_USAGE.md) có setup, CLI project, analysis và điều kiện upload. Preview local đã kiểm tra HTTP 200: `http://127.0.0.1:3002/#project/hyperframes`; giữ cho nghiệm thu, có lệnh stop trong hướng dẫn. Không xem availability tương lai của server là bảo đảm.

## Nghiệm thu còn lại

Không còn blocker kỹ thuật cho phạm vi thử nghiệm Batch 1 đã chạy. Cần người dùng xem video/nghe audio và chấp nhận các giới hạn ASR/OCR, detector đơn giản và CapCut manual. Chưa preview safe-zone TikTok/Shorts, chưa kiểm thử footage dài/nhiều ngôn ngữ/nhạc phức tạp. Không triển khai hook/storyboard/production workflow P4–P8. Dừng sau Batch 1.
