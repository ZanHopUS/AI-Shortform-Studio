# P1 — Environment & Integration

> Báo cáo lịch sử P1. HyperFrames/FFprobe đã được phục hồi và Gemini multimodal đã được thử trong [Batch 1](BATCH_01_REPORT.md); giữ nguyên kết quả P1 để đối chiếu.

Ngày kiểm tra: **29/11/2026, Asia/Saigon**. Đã đọc quy tắc `AGENTS.md` và các tài liệu `START_CODEX.md`, `ROADMAP.md`, `MASTER_SPEC.md`. Sau khi tổ chức repository, quy tắc nằm tại root, tài liệu nằm trong `docs/`. Chỉ thực hiện P1.

**Kết quả: hoàn thành kiểm tra và bàn giao P1, gate tích hợp ĐẠT MỘT PHẦN.** Có video thực chạy bằng fallback cục bộ và Gemini API đã trả JSON đúng từ văn bản tổng hợp. Chưa đủ bằng chứng để xác nhận HyperFrames, Gemini multimodal hoặc CapCut timeline hoạt động đầu cuối; FFprobe hiện không dùng được. Không tự chuyển P2.

## 1. Môi trường đã quan sát

Workspace `D:\CNTT\AI Short-form Video Studio`; đường dẫn chứa khoảng trắng đã được thử thực tế. Tại thời điểm kiểm thử P1 chưa có Git repository. Sau đó người dùng yêu cầu kết nối GitHub và push riêng nhánh `dev`; xem [quy trình Git](DEVELOPMENT.md).

| Thành phần | Kết quả và bằng chứng |
|---|---|
| Windows | Windows 11, build 10.0.26300; `environment.json` |
| CPU | Intel64 Family 6 Model 186 Stepping 2; 10 core vật lý / 16 logical theo psutil. CIM bị từ chối nên không xác nhận tên thương mại CPU |
| RAM | Tổng 16.86 GB (15.70 GiB); số available theo từng thời điểm trong JSON |
| Đĩa D | Khoảng 418.09 GB trống lúc probe |
| Node / npm | v24.14.1 / 11.11.0; Node `C:\Program Files\nodejs\node.exe`; npm cùng thư mục |
| Python | 3.12.6; `C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\python.exe` |
| Gói tận dụng | Pillow 11.3.0, psutil 7.2.2, imageio-ffmpeg 0.6.0 |
| FFmpeg dùng được | 7.1 essentials, libx264/AAC đã encode thật; xem đường dẫn bên dưới |
| CapCut | FileVersion **8.5.0.3590**, ProductVersion 8.5.0.800f1aa5. Các thư mục phiên bản cũ cũng tồn tại; không xác nhận app đang chạy bản nào |
| Gemini credentials | Bổ sung 29/11: đọc được khóa từ `.env.local`, không sửa file/ghi giá trị khóa. Snapshot Process/User/Machine trước đó vẫn giữ để phản ánh lịch sử |

FFmpeg hoạt động: `C:\Users\LENOVO\AppData\Local\Programs\Python\Python312\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe`.

Lưu ý sandbox: `LOCALAPPDATA` của Python con bị chuyển vào thư mục sandbox. Probe đã sửa để kiểm tra thêm `C:\Users\LENOVO\AppData\Local` thật; lưu cả hai đường dẫn trong JSON, tránh kết luận nhầm công cụ không có.

## 2. Ma trận khả năng tích hợp

| Kiểm thử | Trạng thái | Bằng chứng / giới hạn / khắc phục |
|---|---|---|
| HyperFrames hiện có | **NOT TESTED — chưa tìm thấy bản cài** | Không có trên PATH, npm global, workspace node_modules, các entry cache npx đã kiểm tra hoặc skill HyperFrames trong hai thư mục user skills. Không chạy npx để tránh tự tải/cài. Không khẳng định đã quét mọi ổ đĩa |
| Tài liệu/skill HyperFrames | **PASS tài liệu, chưa thực thi** | Đã đối chiếu repo chính thức; lệnh setup `npx hyperframes skills`. Sau khi được phép cài: pin CLI version, cài skill tương ứng, xem help/doctor của bản thực, kiểm tra dependency rồi render lại đúng mẫu. Chưa đo hiệu năng HyperFrames |
| FFmpeg trên PATH | **FAIL** | PATH trỏ tới `Python312\Scripts\ffmpeg.exe`, wrapper Panda3D; WinError 623 Illegal System DLL Relocation. Dùng đường dẫn FFmpeg imageio trực tiếp, không sửa PATH hệ thống |
| FFmpeg fallback | **PASS** | Render MP4, decode toàn bộ A/V, kiểm tra metadata/signal, trích PNG thành công |
| FFprobe | **FAIL / BLOCKED** | Wrapper PATH và binary `Python312\Lib\site-packages\panda3d_tools\ffprobe.exe` không hoạt động. Sandbox trả WinError 623; lần thử trực tiếp ngoài sandbox trả exit 1, không có output. Không phải lỗi bị automatic approval từ chối. Cần cho phép cài/cấp một FFprobe standalone dùng được rồi kiểm tra lại JSON; không dùng FFmpeg thay tên để giả FFprobe |
| CapCut bản cài | **PASS phát hiện** | `C:\Users\LENOVO\AppData\Local\CapCut\Apps\8.5.0.3590\CapCut.exe`; `capcut-version.json` |
| CapCut tự động / editable timeline | **NOT VERIFIED** | Không thấy CLI trên PATH hoặc connector sẵn có; chưa tìm được tài liệu chính thức cho API điều khiển timeline Desktop. Không dùng draft JSON nội bộ hay giả định round-trip |
| CapCut file handoff | **MANUAL — chưa import UI** | MP4 + WAV + SRT + nguồn Python sẵn dùng, profile MP4 đạt. Quy trình ở `P1_HANDOFF.md`. Cần người dùng mở CapCut, import, export và lưu ảnh/bằng chứng; chưa có bằng chứng import/export thực tế |
| Gemini Free Tier project | **USER-REPORTED / chưa xác minh billing tài khoản** | Người dùng thông báo có project Free Tier. Tài liệu xác nhận model thử có Free Tier; API key không chứng minh project không liên kết billing. Chưa xác nhận RPM/TPM/RPD của project |
| Gemini API list / JSON | **PASS thực thi** | `.env.local` đọc được; list-models HTTP 200; `gemini-3.5-flash-lite` generateContent HTTP 200, JSON đúng cả 4 trường, khoảng 7.317 s. Chi tiết bổ sung bên dưới |
| Gemini multimodal | **NOT TESTED** | Chỉ gửi mô tả tổng hợp bằng văn bản, chưa upload video/ảnh/audio và chưa đánh giá media bằng Gemini |
| Gemini/manual fallback | **PASS local fallback; Gemini manual chờ** | Có `manual-review.json` dựa trên ảnh decode + QA local, ghi rõ không phải Gemini. Prompt/schema bàn giao Gemini Web và checklist Free Tier ở `P1_HANDOFF.md` |

Nguồn chính thức và các bước khắc phục chi tiết: [P1_HANDOFF.md](P1_HANDOFF.md). Tài liệu chỉ chứng minh cách tích hợp được mô tả, không chứng minh công cụ đã chạy trên máy.

## 3. Video kiểm thử thực tế

Mẫu tổng hợp mới hoàn toàn, không dùng media riêng tư/tài nguyên tải ngoài: **6 giây, 9:16, 1080×1920, 30 fps, 180 frame**, MP4 H.264 High/yuv420p + AAC LC mono 48 kHz. Chữ “Ý tưởng nhỏ”, “Chuyển động lớn”, “Tiếng Việt • Đủ dấu • Rõ chữ”, bảng chữ có dấu; marker quay, progress bar và phần trăm thay đổi. Tone gốc 440/660 Hz có fade, không TTS.

**Route thực thi:** Pillow tạo frame → FFmpeg imageio encode/mux. Đây là fallback P1, không phải render HyperFrames. Nguồn có thể sửa là `scripts/p1/render_sample.py`; MP4 bàn giao CapCut là bản phẳng.

| QA thực chạy | Kết quả |
|---|---|
| Metadata profile và số frame | **PASS** — 6.00 s / 1080×1920 / 30 fps / 180 frame / H.264 / AAC 48 kHz, `media-info.log`, `signal.log`, `checks.json` |
| Full decode A/V, fail-on-error | **PASS** — exit 0, `decode.log` rỗng |
| Motion | **PASS** — ảnh decode tại 0.5/2/3.5/5.5 s khác nhau; MAE RGB giữa cặp liên tiếp ~0.701/0.696/0.810; marker/bar thay đổi thấy rõ |
| Tiếng Việt và bố cục | **PASS ở ảnh đã xem** — agent xem contact sheet và frame đầy đủ 3.5 s; dấu rõ, không thấy mất glyph/cắt chữ. Không phải kiểm tra mọi frame hoặc preview safe-zone trên TikTok/Shorts |
| Đen / im lặng | **PASS theo ngưỡng** — không black interval với pix_th=0.02, d=0.1 s; không silence interval dưới -50 dB dài ≥0.2 s. Đây là detector, không bảo đảm tuyệt đối |
| Âm thanh | Decode đạt; mean -23.2 dB, peak -19.8 dB theo volumedetect, không clipping theo peak. Chưa nghe trực tiếp, chưa đo LUFS hoặc chất lượng giọng nói |
| FFprobe và playback người dùng | **CHƯA ĐẠT / CHƯA TEST** — FFprobe lỗi; agent chưa phát video liên tục/nghe bằng thiết bị. Người dùng nghiệm thu cuối |

Một vòng review local, không tự sửa sáng tạo thêm. Không chấm SQS, không suy ra chất lượng retention hoặc hiệu năng video dài từ mẫu này.

## 4. Benchmark và chi phí

- Render frame + encode/mux: **5.439 s**; không bao gồm tạo WAV, QA hoặc thời gian thao tác phiên làm việc.
- RAM đỉnh Python + FFmpeg: **273,936,384 byte ≈261.25 MiB**, lấy mẫu 100 ms nên có thể bỏ sót spike. RAM hệ thống đỉnh dùng 13.91 GB, available tối thiểu 2.95 GB, có ảnh hưởng từ ứng dụng khác.
- Python CPU 4.875 s; FFmpeg CPU quan sát 5.359 s; tổng xấp xỉ **188.17% của một logical core**, tương đương khoảng 11.76% trên 16 logical core. CPU encoder lấy mẫu nên là xấp xỉ, không phải mức tải tức thời/toàn hệ thống. Encode CPU libx264, 2 thread; không xác minh hardware acceleration.
- File **235,266 byte**; SHA-256 và commands đầy đủ trong `result.json`.
- Không cài phần mềm/skill, không gọi API trả phí, không bật billing, không upload mẫu/private media, không publish. Không có số liệu hóa đơn để đối soát ngoài phiên. Không tự đổi model Codex; tên model/quota/token sử dụng không được UI/tool cung cấp, không ước lượng thành số đo. Không scrape usage.

### Bổ sung Gemini sau khi người dùng cung cấp `.env.local`

- Probe stdlib `scripts/p1/probe_gemini.py` đọc đúng biến `GEMINI_API_KEY`/`GOOGLE_API_KEY`, gửi khóa qua header `x-goog-api-key`, không in khóa, không đưa khóa vào URL. `.env.local` đã nằm trong pattern ignore `/.env.*`.
- Lần GET trong sandbox lỗi mạng; chạy lại probe có quyền mạng thành công HTTP 200. Đây không phải auto-review rejection. Không retry tự động, không cài SDK.
- POST đầu tiên `gemini-2.5-flash-lite`: **404**, API báo không còn mở cho người dùng mới và đề xuất `gemini-3.5-flash-lite`, dù model cũ vẫn có trong list. Lưu nguyên bằng chứng đã lọc khóa tại `gemini-generate-2.5-flash-lite-404.json`; không coi list-models là bằng chứng generate được.
- Đã kiểm tra [pricing chính thức của model thay thế](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite) ngày 29/11/2026: Standard text input/output có Free Tier. Chỉ thử thêm **một** request trên model được đề xuất, không grounding/cache/batch hay tính năng trả phí. Kết quả HTTP 200, schema JSON và giá trị đều đạt:

```json
{"duration_seconds":6,"aspect_ratio":"9:16","text":"Tiếng Việt rõ dấu","media_observed":false}
```

- Nội dung trên được trích từ mô tả tổng hợp; không phải kết quả Gemini xem video. JSON response, modelVersion và usageMetadata nếu API cung cấp được lưu trong gemini-generate.json (`artifacts/p1/gemini-generate.json`); list-models (`artifacts/p1/gemini-models.json`) lưu riêng. Không phát sinh upload media. Free Tier của project vẫn theo xác nhận người dùng; chưa truy cập billing dashboard hoặc quota dashboard nên không khẳng định đã đối soát chi phí/tier thực tế.
- Usage thực do API trả cho request thành công: **82 prompt + 46 output = 128 token**, modelVersion `gemini-3.5-flash-lite`, serviceTier `standard`. `standard` là loại dịch vụ, không chứng minh project thuộc Free Tier. Request 404 không trả usageMetadata.
- Tái chạy chỉ khi cần: `python scripts/p1/probe_gemini.py` (list), `python scripts/p1/probe_gemini.py --model gemini-3.5-flash-lite` (một POST). Model là lựa chọn đã thử tại ngày này, không phải mặc định cố định cho giai đoạn sau. Gặp 429 thì dừng và dùng fallback.

## 5. Bằng chứng và tái chạy

Mọi đường dẫn dưới đây tính từ workspace. `artifacts/` là bằng chứng cục bộ, được ignore và không có trong GitHub. Bản tóm tắt không chứa khóa/media được lưu tại [evidence/p1-summary.json](evidence/p1-summary.json):

- Environment + lỗi executable (`artifacts/p1/environment.json`), npm global (`artifacts/p1/npm-global.txt`), CapCut version (`artifacts/p1/capcut-version.json`), key presence — không chứa khóa (`artifacts/p1/gemini-key-presence.json`).
- Thư mục mẫu `artifacts/p1/sample-20261129T041612115062Z/`:
  MP4 (`artifacts/p1/sample-20261129T041612115062Z/p1-vertical-vi.mp4`), contact sheet (`artifacts/p1/sample-20261129T041612115062Z/contact-sheet.jpg`), result/commands/metrics/hash (`artifacts/p1/sample-20261129T041612115062Z/result.json`), checks (`artifacts/p1/sample-20261129T041612115062Z/checks.json`), review local (`artifacts/p1/sample-20261129T041612115062Z/manual-review.json`).
- Cùng thư mục có `render.log`, `decode.log`, `media-info.log`, `signal.log`, `extract-*.log`, `frame-*.png`, `tone.wav`, `captions.srt`. Dữ liệu sinh ra được ignore; không xóa cache hoặc sửa media có sẵn.

```powershell
python scripts/p1/probe_environment.py
python scripts/p1/render_sample.py
python scripts/p1/validate_evidence.py
```

Probe ghi lại snapshot hiện tại; render luôn tạo thư mục timestamp mới, không ghi đè mẫu trước. Checker mặc định chọn sample mới nhất, có thể truyền đường dẫn sample làm đối số. Không tải dependency; thiếu gói thì dừng. Chỉ render một worker. Không có backend/editor/schema/cache framework P2–P6.

## 6. Nghiệm thu và phạm vi tiếp theo đề xuất

P1 bàn giao được video, bằng chứng local và một response JSON Gemini thực, nhưng **không đánh dấu toàn bộ integration gate PASS**. Những điểm còn mở: cài HyperFrames/skill khi được phép; cấp FFprobe tốt; xác minh Gemini billing/quota trong dashboard và multimodal khi được phép upload; import/export CapCut thủ công nếu muốn dùng CapCut. Có thể nghiệm thu fallback kèm giới hạn hoặc yêu cầu bổ sung các phép thử P1 này.

Sau khi người dùng nghiệm thu, P2 chỉ nên gồm workspace/contracts, cấu hình đường dẫn portable, schema/state/checkpoint và gitignore theo ROADMAP; mọi capability chưa chứng minh giữ disabled/manual. Đây chỉ là đề xuất, **chưa triển khai P2**. Phạm vi triển khai vẫn dừng tại P1; việc commit/push nhánh `dev` được người dùng cho phép trong yêu cầu tổ chức repository sau đó.
