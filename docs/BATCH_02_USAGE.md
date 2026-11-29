# Batch 2 — Creative & Production

Chạy tại root workspace trên `dev`. Tái sử dụng Python/FFmpeg/FFprobe/HyperFrames đã cài trong Batch 1; không có dependency cài thêm, database, frontend framework, server hoặc agent runtime mới. [Báo cáo](BATCH_02_REPORT.md) ghi trạng thái nghiệm thu và giới hạn.

## Skills

Bốn skill riêng workspace nằm trong `.agents/skills/{video-studio,creative-director,reference-analyzer,video-production}/`. Skills HyperFrames chính thức vẫn ở thư mục riêng cùng cấp và được ignore; không sao chép lại nội dung upstream vào skill custom. Chỉ đọc skill phù hợp với bước hiện tại.

## Creative workflow và approval

```powershell
python -m tools.scripts.creative
```

Lệnh trên chuẩn bị đề xuất mẫu REST API, không tự duyệt hoặc ghi đè creative JSON có sẵn. Mở `projects/rest-api-vi/creative/storyboard.html` trực tiếp bằng trình duyệt local. HTML hiển thị từng cảnh, thời lượng, nội dung, visual/motion, narration, captions, SFX và nguồn. Không cần server.

Các bước phải có người thật:

1. Chọn một trong ba hook và duyệt creative brief (A).
2. Duyệt script, storyboard, timing, style/audio plan (B).
3. Xem/nghe file xuất rồi nghiệm thu cuối (C). Có file tên Final không có nghĩa C đã được duyệt.

`Project.approve(gate, actor)` chỉ ghi receipt sau khi nhận phê duyệt thật. Receipt gắn revision và hash của tài liệu thuộc gate. Không dùng actor giả cho project thật. Unit tests sử dụng project fixture riêng, không cấp approval cho project REST API.

### Phân loại revision

| Impact | Vô hiệu hóa | Giữ được khi scope hash còn khớp |
|---|---|---|
| content | A, B, C | Không có |
| storyboard/script/style | B, C | A |
| production implementation | C | A, B |
| metadata | Không | A, B, C |

`Project.revise(impact=..., reason=...)` giữ provenance của approval được carry. Direct edit tài liệu đã duyệt làm hash không khớp và chặn production. Rollback toàn snapshot vẫn được coi là thay đổi content bảo thủ, không phục hồi approval lịch sử thành approval hiện tại.

## Audio

TTS chỉ gọi sau B và có quyền cụ thể cho provider/request. Trong Batch 2 người dùng đã cho phép đúng **một** request Gemini 2.5 Flash Preview TTS Free Tier; không dùng quyền này cho các lần tạo mới sau đó. Adapter dùng quota guard, lưu attempt trước I/O và không retry. File tạo thành công có checksum/cache.

Audio có sẵn: `tools.adapters.speech.supplied(project, relative_source, permission)` giữ nguyên bản gốc, copy theo hash, ghi rights và active voice pointer. Phải chạy ASR/timing cho voice đang chọn, ghi `production/audio/voice-asr.json`, rồi `tools.adapters.audio.prepare(project)`. Adapter từ chối alignment của voice khác; đổi voice khiến mix cũ bị stale. Permission/license vẫn phải được xác minh theo nguồn thật.

Music/SFX mẫu là tổng hợp cục bộ. Mix giữ voice/music/SFX stems, sidechain duck và loudness target; cần nghe trước C. Không tự suy ra chất lượng phát âm từ ASR. Caption/SRT chỉ lấy `creative/transcript.json` có `corrected=true`, không lấy raw ASR. Các group 5 từ hiện chia thời gian theo cảnh, không phải karaoke word alignment.

## Production bằng HyperFrames

```powershell
python -m tools.scripts.production build --profile draft
python -m tools.scripts.production check --profile draft
python -m tools.scripts.production snapshot --profile draft
python -m tools.scripts.production render --profile draft
python -m tools.scripts.production render --profile preview
python -m tools.scripts.production check --profile final
python -m tools.scripts.production render --profile final
python -m tools.scripts.production handoff
```

Profiles là Draft 360×640, Preview 540×960, Final 1080×1920, 30 fps. Renderer là CLI HyperFrames 0.9.106 qua launcher chính thức, local Chrome, một worker; telemetry tắt. Không gọi cloud, không tự render Final thêm nếu output hash/dependencies còn đúng. Nếu output cùng tên thuộc dependency khác, lệnh từ chối ghi đè; dùng `--suffix` để giữ bằng chứng cũ.

Trong lần thử này Draft và Preview `*-recovered.mp4` đã qua QA; Final không hậu tố bị loại, Final phục hồi đang được kiểm tra và chưa sẵn sàng bàn giao. Khi Final phục hồi đã qua QA, tạo gói bằng `python -m tools.scripts.production handoff --suffix=-recovered`. Handoff chạy QA trước và chặn media không đạt. Không dùng partial render `--start/--end` đã gặp stall; render full composition. Root HTML có head/body tường minh để compiler và snapshot không lệch style.

Nguồn được sinh từ storyboard, transcript, motion library và assets ledger. Asset thiếu quyền hoặc thay đổi checksum bị chặn. `media_asset` có thể tham chiếu video trong ledger, tạo `<video muted playsinline>`; footage cần được cấp quyền riêng. Mẫu REST dùng UI/infographic tự tạo, không dùng footage bên ngoài.

Source cache theo scene bao gồm scene/options/profile, compiler, motion library, GSAP, font và asset hashes. Đây là cache **HTML compile**, không phải cache frame/clip render. Audio/captions/root nằm trong key toàn composition; thay đổi có thể yêu cầu full render để giữ đúng mix và timeline. Không tuyên bố tăng tốc render từ số source cache hit.

### Scene/timestamp/element revision

API `revise_element(project, seconds, 'accent', color)` xác định scene từ timestamp, chỉ chấp nhận màu trong palette đã duyệt; giữ A/B và loại C. Nội dung hoặc motion/timing thay đổi so với storyboard phải sửa creative document, phân loại đúng impact và xin lại B/A khi liên quan. Không dùng nhãn production để né approval.

Mỗi sửa cần build lại và kiểm tra danh sách hit/miss. Thử nghiệm Batch 2 tại giây 14 của scene response đạt 5 hit/1 miss; Draft sửa scene giữ riêng `preview/draft-scene-edit.mp4`. Sau đó đã khôi phục palette gốc trước Preview/Final. Giữ các bản cũ để đối chiếu, không xóa cache.

## References lớn và cache Gemini

```powershell
python -m tools.scripts.media_analysis ten-project references/large.mp4 gemini --proxy --proxy-start 0 --proxy-seconds 30
```

Mặc định không upload. Proxy local tối đa 30 giây/window, 360×640, bitrate giới hạn, <=5 MiB; mapping ghi hash original, khoảng thời gian được quan sát và độ mất chi tiết. `analyze_large(..., windows=[...])` hỗ trợ tối đa hai window explicit, dừng nếu fallback/quota. Chỉ thêm cờ upload/Free Tier khi đã được phép cho đúng media. Có thể dùng keyframe/local reference analysis thay vì gửi ra ngoài.

Gemini cache mới kiểm tra seal SHA-256, input/model/key/status/schema, raw_result và equality findings trước reuse. Cache cũ không có seal hoặc bị sửa sẽ miss, không upload lại khi chưa có quyền. Seal là kiểm tra toàn vẹn local, không phải chữ ký chống chủ máy cố tình giả dữ liệu.

## Kiểm thử

```powershell
python -X utf8 -m unittest discover -s tests/unit -v
.tools/python-env/Scripts/python.exe -X utf8 -m unittest discover -s tests/integration -v
.tools/python-env/Scripts/python.exe -X utf8 -m unittest tests.test_batch01 -v
```

Unit tests không cần binary/media/model/API key thật (dùng fixture/mocks). Integration yêu cầu môi trường Batch 1 và các file REST đã render; không tự gọi provider hoặc tự render. `tests.test_batch01` giữ entry point regression cũ sau khi tách suite. Chạy integration sau khi có đủ file, không coi test thiếu dependency là PASS.

## Bàn giao

### Batch 2-R: trạng thái phục hồi

`python -m tools.scripts.scene_render --project rest-api-vi --scene 0` tạo source scene 1080×1920 và thử HyperFrames một worker, có watchdog 75 giây và kiểm profile/decode trước khi lưu receipt. Lần thử hiện tại bị kẹt frame 0; cache video, ghép scene và handoff native chưa được xác minh, không chạy lại cùng cấu hình khi điều kiện chưa thay đổi. Cấu hình Chrome tại `config/studio.json`; sửa đường dẫn qua cấu hình portable của máy khi cần.

`tools.adapters.capcut.plan` chỉ mô tả route và chặn CapCut-first/hybrid nếu thiếu bằng chứng capability. `asset_allowed` yêu cầu xác minh miễn phí và quyền trên mọi nền tảng yêu cầu. Không có upload hoặc tạo draft tự động qua adapter này. Xem [CAPCUT_INTEGRATION.md](CAPCUT_INTEGRATION.md) trước khi thao tác.

`output/handoff-<hash>/` chứa Final MP4, mix WAV, SRT, editable source ZIP và checksum manifest. ZIP gồm HTML/GSAP, creative JSON, audio stems và rights ledger; không chứa khóa, font Windows, node_modules hoặc raw requests. Cần local Arial và CLI/runtime tương ứng khi render lại trên máy khác.

CapCut import MP4/WAV/SRT bằng tay; chữ burn-in có sẵn nên tránh chồng thêm SRT nếu không cần. MP4 là bản phẳng, không hứa round-trip layer/effects hoặc tự sửa draft JSON CapCut. Mọi file xuất còn chờ nghiệm thu C. Không publish, commit, push hoặc merge tự động.
