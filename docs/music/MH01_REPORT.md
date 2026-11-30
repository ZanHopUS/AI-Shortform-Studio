# MH01 — Foundation & Capability Probe

Ngày 30/11/2026. **Trạng thái: hoàn tất lượt probe trong phạm vi khả dụng, chờ người dùng nghiệm thu; còn blocker HyperFrames và các bước CapCut phụ thuộc draft.** Không coi milestone hoặc C01 đã PASS. Quyết định A–I đã được người dùng duyệt; C01 là workflow tiếp nối, không thay workflow Knowledge.

## Baseline và tương thích

- Nhánh `dev`, HEAD `1fefee672ff475a103d48f0095c2306ca60b17ba`; tree thực `50ca27e7bdab13ecd034f32fa0350a0cb2d170c8`. Giá trị `1fefee...` được gọi là “tree” trong tài liệu ban đầu thực ra là **commit**; tree của commit trùng tree HEAD. Ba tài liệu `docs/music/` là file chưa được Git theo dõi do người dùng cung cấp; giữ nội dung thiết kế và đồng bộ trạng thái duyệt.
- Chỉ cập nhật tài liệu và evidence; fixture, logs, script probe nằm trong `artifacts/mh01/` bị Git ignore. Không sửa production code, schema, shared skill, project Knowledge hoặc media gốc. H9 cho phép một skill Music ở MH02, **chưa tạo trong MH01**.
- Kiểm tra project Knowledge/REST thật: `EXPORTED`, revision 6, Gate C hợp lệ; checksum package khớp và `checked_preview` thành công. Không tự sửa approval.
- Máy Windows, Python 3.12.6, Node 24.14.1, 16 logical CPU, RAM tổng 16.858.817.088 B, RAM trống lúc kiểm tra 2.800.033.792 B, ổ trống 417.143.422.976 B. FFmpeg 7.1, FFprobe git 2023-02-13; Chrome được cấu hình tại đường dẫn local. Các số tài nguyên là quan sát theo thời điểm, không phải bảo đảm tài nguyên.

## Regression và kiểm tra thực tế

| Test | Kết quả thực | Evidence |
|---|---|---|
| `.tools/python-env/Scripts/python.exe -X utf8 -m unittest discover -s tests/unit -v` | **24/24 PASS**, 5,92 s | `artifacts/mh01/unit.log` |
| `.tools/python-env/Scripts/python.exe -X utf8 -m unittest tests.test_batch01 -v` | **13/13 PASS**, 17,74 s | `artifacts/mh01/batch01.log` |
| `.tools/python-env/Scripts/python.exe -X utf8 -m unittest discover -s tests/integration -v` | **8 PASS, 1 FAIL**, 10,64 s; `test_approved_production_exports_and_receipts` thiếu Final native. Đây là baseline blocker, không xóa/skip/nới test. | `artifacts/mh01/integration.log` |
| Knowledge / REST | Gate C, source và checksum package revision 6 **PASS** read-only | local project `rest-api-vi`; không đưa media vào Git |

## Native Full HD và H13

**HyperFrames: BLOCKED.** Dùng official launcher, CLI pin 0.9.106, 1 worker, Chrome executable trong config, fixture tĩnh tổng hợp 1 giây 1080×1920, watchdog 60 giây và RAM guard. Tiến trình bị dừng sau 60,125 s, exit 15; RSS tree cực đại lấy mẫu 118.501.376 B, CPU cộng dồn 2,547 s. Cả stdout/stderr rỗng: **chưa có bằng chứng lần này đã đến Chrome hoặc capture frame 0**. Các fixture chữ, motion, video/audio phụ thuộc cùng launcher là BLOCKED, không lặp cấu hình chưa thay đổi.

Kiểm tra launcher chính thức cho thấy nó gọi `npx` từ home; `npm cache ls hyperframes@0.9.106` không trả package, trong khi `.tools/hyperframes` có 0.9.106. Đây là **suy luận**, phù hợp việc launcher chờ trước log; chưa chứng minh nguyên nhân đầy đủ hoặc Chrome hoạt động. Launcher có thể đã thử npm/network acquisition trước khi bị watchdog dừng; không có bằng chứng cài đặt hoàn tất. Không tự cài thêm hay chạy CLI trực tiếp ngoài workflow skill. Cần khôi phục official launcher với bản được pin và nguồn/cache hợp lệ, sau đó chẩn đoán Chrome/capture bằng fixture; cần quyền riêng nếu phải cài hoặc thay đổi môi trường. Log: `artifacts/mh01/static.*.log`, `hyperframes-results.json`, `render_probe.py`.

**FFmpeg native: PASS cho fixture tổng hợp 1 giây**, không upscale: canvas tạo trực tiếp 1080×1920, 30 fps/30 frame, chữ “Xin chào Việt Nam”, clip test chuyển động và tone AAC 48 kHz. Đã full decode và xem ảnh frame 0,5 s; wall 1,032 s, CPU 0,688 s, RSS cực đại lấy mẫu 126.996.480 B, một worker. Kết quả là probe kỹ thuật đơn giản, **không chứng minh HyperFrames hay toàn bộ hiệu ứng Music đã hoạt động**. `artifacts/mh01/ffmpeg-native-results.json`, `ffmpeg-native-frame.png`, `ffmpeg_probe.py`.

## CapCut CC-01–CC-10

Plugin `CapCut@CapCut` 0.3.3, `capcut_creation`: profile thực thành công; không ghi định danh hay URL ký tạm. Truy vấn `search_capcut_material` type `music`, prompt nhạc Việt, trả 5 bản có title/author/duration và preview/URI. Search là discovery; giá, quyền, giọng hát và khả năng dùng thực tế không được tool trả về. Không upload, tạo draft, mua credit hay dùng asset.

| ID | Probe | Trạng thái / lý do / fallback |
|---|---|---|
| CC-01 | catalog/search | **PASS** search catalog thực; không suy ra free |
| CC-02 | tìm nhạc Việt | **PASS** có 5 kết quả; không chứng minh chất lượng tìm kiếm hoặc quyền |
| CC-03 | metadata/giá/quyền | **BLOCKED** metadata tool không có giá/giấy phép; phải xác minh từng asset, lãnh thổ và TikTok/YouTube trước sử dụng |
| CC-04 | đặt track | **BLOCKED**; builder mô tả apply music, chưa thử trên draft thật; local audio có quyền là fallback |
| CC-05 | trim | **BLOCKED**; tài liệu mô tả placement/offset nhưng chưa kiểm chứng output/draft |
| CC-06 | Auto Lyrics | **NOT_SUPPORTED trong catalog MCP hiện tại**; Auto Captions không được coi là Auto Lyrics; sản phẩm CapCut nói chung chưa được kết luận |
| CC-07 | xuất lời/timestamp bài hát | **BLOCKED**; chưa có Auto Lyrics được xác minh; ASR local + sửa tay là fallback chưa benchmark giọng hát |
| CC-08 | beat detection | **NOT_SUPPORTED trong catalog MCP hiện tại**; onset SciPy local là ứng viên, không tự nhận là beat tracker |
| CC-09 | lưu/mở draft | **BLOCKED**; tool session/snapshot có trong catalog nhưng chưa có browser điều khiển trong phiên, chưa có draft và chưa chứng minh chi phí/đường lưu; không gọi tạo draft rỗng |
| CC-10 | export | **BLOCKED**; chưa có draft hợp lệ hay tool export timeline được xác minh; FFmpeg local có thể là fallback theo scope được duyệt |

Không được bật workflow CapCut phụ thuộc CC chưa xác minh. Quyền track TikTok và YouTube phải xét riêng; [thỏa thuận CapCut cho người dùng Hoa Kỳ](https://www.capcut.com/clause/material-license-agreement) không đủ xác định quyền của một tài khoản/asset Việt Nam.

## Audio, alignment và licensing

| Thành phần | Quan sát / quyết định MH01 |
|---|---|
| faster-whisper 1.2.1 / CTranslate2 4.9.1 | Đã cài, metadata package MIT. CPU int8, mẫu tiếng Việt **nói** NASA 3 giây: WER 0,10 so transcript trong test, 10 word timestamp, 7,161 s wall, 7,484 CPU s, RSS cực đại lấy mẫu 317.517.824 B. Đây là phép thử duy nhất, không đo MAE/p95, không đánh giá giọng hát, tiếng Anh hay độ chính xác timestamp. `artifacts/mh01/asr-benchmark.json` |
| Whisper base weights | [Whisper upstream](https://github.com/openai/whisper) nói code và weights MIT. File config cục bộ không ghi nguồn model chuyển đổi; chưa xác minh chuỗi provenance/license của **bản local cụ thể**. |
| Librosa | Chưa cài; upstream [ISC](https://github.com/librosa/librosa/blob/main/LICENSE.md). CPU/Windows và beat accuracy tại máy **NOT TESTED**. Reuse SciPy onset hiện có làm fallback có giới hạn; không tự tải package. |
| WhisperX | Chưa cài; code upstream [BSD-2-Clause](https://github.com/m-bain/whisperX/blob/main/LICENSE). Model alignment/VAD có nguồn và license riêng; Windows, RAM, tiếng Việt, tiếng Anh và giọng hát **NOT TESTED**. |
| Audio Separator | Chưa cài; code upstream [MIT](https://github.com/nomadkaraoke/python-audio-separator/blob/main/LICENSE); model/weights license phụ thuộc model. CPU/RAM/Windows **NOT TESTED**. |
| Demucs | Chưa cài; code upstream [MIT](https://github.com/facebookresearch/demucs/blob/main/LICENSE); model weights, nguồn và điều khoản sử dụng model cụ thể chưa xác minh. CPU/RAM/Windows **NOT TESTED**. |

Chưa có mẫu giọng hát VI/EN được cấp quyền kèm nhãn từ/thời gian trong scope MH01, nên chưa thể chọn forced alignment theo accuracy hoặc tính MAE/p95. Không tự tái sử dụng nhạc cá nhân cho benchmark ngoài quyền đã xác nhận. Hướng trước mắt: faster-whisper cho đề xuất thô + chỉnh thủ công; không tuyên bố word timing đạt chuẩn. Sau khi được phép cài/tải và có mẫu hát có quyền cùng nhãn, benchmark từng ứng viên trước MH04. Không phát sinh Gemini request.

## Checkpoint và bước tiếp theo

Checkpoint local `artifacts/mh01/checkpoint.json` ghi hash tài liệu và kết quả probe; source/evidence an toàn ở `docs/music/evidence/mh01-summary.json`. Không commit/push/merge. MH01 dừng tại đây chờ nghiệm thu. Trước MH02, người dùng xem các blocker và quyết định chấp nhận phạm vi probe, điều kiện khôi phục launcher/cài đặt, và cách có fixture hát hợp lệ. Không coi việc chấp nhận báo cáo là chứng minh capability bị chặn đã PASS.
