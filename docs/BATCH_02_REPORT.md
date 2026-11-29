# Batch 2 — Creative & Production

**Ngày:** 29/11/2026 (Asia/Saigon). **Base:** `9c31188`, nhánh `dev`. **Phạm vi:** Foundation Hardening + P4/P5; không triển khai P6–P8. Không commit/push/merge.

**Kết quả hiện tại: P4 có storyboard và Gate A/B thật; P5 chưa hoàn tất.** Draft và Preview phục hồi đạt kiểm tra kỹ thuật, Final 1080×1920 bị chặn bởi lỗi capture; handoff hợp lệ và nghiệm thu cuối C còn chờ. Không dùng Final vòng đầu hoặc gói `REJECTED-QA` để nghiệm thu.

## Cập nhật Batch 2-R

- **CapCut: kết nối PASS, workflow draft BLOCKED.** Profile và các phép tìm kiếm vật liệu trả kết quả thực; không có browser tích hợp theo yêu cầu skill chính thức, chưa xác minh phí lưu draft. Người dùng đã cho phép upload và tạo draft miễn phí; chưa upload hoặc tạo draft. Chi tiết khả năng và giấy phép: [CAPCUT_INTEGRATION.md](CAPCUT_INTEGRATION.md).
- **Native Final: BLOCKED.** Sau khi người dùng giải phóng RAM, thử một composition scene độc lập 1080×1920, 120 frame, một worker. Chrome ghi `captureScreenshot`, `framesCompleted: 0`; watchdog dừng sau 75,125 s. Peak RSS process tree lấy mẫu 1.177.079.808 bytes, CPU cộng dồn lấy mẫu 26,47 s; số liệu không phải RAM độc quyền. Không lặp cấu hình thất bại, không upscale và không ghép video chưa có. Các log/receipt cục bộ nằm trong `projects/rest-api-vi/cache/scene-video/`.
- **QA/handoff: BLOCKED.** Chưa có Final hợp lệ, chưa thể kiểm 720 frame, full decode, audio/caption, source checksum hoặc tạo handoff đạt QA. Gate C vẫn pending; không sử dụng gói `REJECTED-QA`.
- **Phần độc lập:** thêm cấu hình Chrome, watchdog, fingerprint render gồm options/Chrome/phiên bản FFmpeg và kiểm revision khi handoff; thêm prototype cache video scene có checksum, chưa được chứng minh cache hit. Adapter CapCut chỉ lập kế hoạch và chặn capability/giấy phép chưa xác minh, không tự gọi cloud.
- **Tests:** unit Batch 2 hiện có 16/16 và 2/2 test route mới PASS; regression Batch 1 13/13 PASS. Integration 8/9 PASS, 1 FAIL vì thiếu Final, log `artifacts/batch02/integration-batch02r.log`. Không gọi thêm Gemini/TTS; không đo được usage bổ sung.
- **Hướng xử lý:** cần môi trường Chrome/HyperFrames capture native hoạt động và browser tích hợp CapCut cùng xác nhận thao tác miễn phí. Khi đó kiểm scene, 720 frames, audio/captions và quyền asset trước handoff; không thay đổi A/B hoặc audio gốc.

Trạng thái và benchmark cuối được ghi trong [evidence/batch02-summary.json](evidence/batch02-summary.json). Video và dữ liệu riêng của project ở `projects/rest-api-vi/`; log/ảnh kiểm thử ở `artifacts/batch02/`, đều không đưa vào Git.

## Phê duyệt thật

- **A — PASS:** người dùng chọn hook 3: “REST API không phải phép màu: hãy theo dấu một đơn hàng.” và duyệt brief r1.
- **B — PASS:** người dùng mở được storyboard r1 và trả lời “Duyệt B r1, tiến hành sản xuất”. Receipt có actor, timestamp, revision, scope hash. Người dùng còn cho phép một request TTS Free Tier sau B.
- **C — PENDING:** không tự giả lập approval cuối. Final là file cho người dùng xem/nghe nghiệm thu, không phải trạng thái approved/publish-ready.

Các approval fixture trong unit tests ở thư mục tạm riêng; không dùng cho project thật. A/B được carry qua revision triển khai với provenance gốc, đồng thời scope hash phải còn khớp.

## Foundation Hardening

| Hạng mục | Kết quả / phạm vi |
|---|---|
| Gap timeline | PASS unit: chặn gap đầu/giữa/cuối; intentional hold phải là scene explicit |
| Revision impact | PASS unit: content→A/B/C, storyboard→B/C, production→C, metadata giữ; thiếu gate bắt buộc hoặc scope hash stale vẫn bị chặn |
| Gemini cache integrity | PASS unit: seal SHA, schema/input/model/key/status và raw findings; sửa raw/cache hoặc model sai không được reuse, không tự upload |
| Video lớn | PASS integration: original >6 MiB → proxy có giới hạn và mapping window 2–5 s; cache hit lần hai; không upload khi thiếu quyền. Keyframe/local fallback có sẵn |
| Tách tests | Unit và integration tách module/thư mục; entry point regression Batch 1 còn hoạt động |

Không live-test Gemini analysis video lớn trong batch này: quyền được cấp chỉ dành một lần TTS. Proxy/multimodal wrapper kiểm thử local/mocked và giữ guard/fallback; không coi đó là bằng chứng provider hiểu hết video dài.

## P4 — Creative Workflow

Bốn skill workspace đã tạo và qua skill validator: video-studio, creative-director, reference-analyzer, video-production. Dùng Skills HyperFrames chính thức cho contract HTML/GSAP và CLI; không sao chép/render lại engine.

Brief cho người mới học, 24 giây, 9:16, theo dấu đơn hàng. Đã có ba hook, lựa chọn thật của người dùng, kịch bản sáu cảnh, Style Profile, corrected transcript, research claims và rights. Hai reference tổng hợp cục bộ được đo độc lập bằng adapter/cache; measured traits tách khỏi inferred style. Không dùng lại asset bên ngoài chỉ vì đã phân tích reference.

Storyboard HTML responsive mở trực tiếp qua file URL trong Chrome (có screenshot), hiển thị từng cảnh 4 giây, visual, motion, narration, captions và SFX. Không tạo server/frontend framework. Nguồn nội dung: [MDN REST](https://developer.mozilla.org/en-US/docs/Glossary/REST), [HTTP methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods); diễn đạt lại, UI/JSON ví dụ tự tạo. Nêu rõ stateless không có nghĩa server không lưu dữ liệu, JSON không bắt buộc và không phải mọi HTTP API đều là REST.

## P5 — Production Core

| Thành phần | Kết quả / bằng chứng |
|---|---|
| HyperFrames composition | Source riêng từng scene, paused GSAP timeline, root/caption/audio tracks; check/snapshot thật trên Draft/Preview/Final |
| Motion library | Kinetic title, UI request/response packet, resource infographic, scale/opacity entrances, accent reveal và cuts. Không dùng paid registry/cloud |
| Captions | Group động từ transcript đã sửa, UTF-8/SRT; không dùng raw ASR. Timing theo từng cảnh, không tuyên bố word-perfect karaoke |
| Media/rights | Audio/UI/diagrams có ledger và hash; font Arial chỉ dùng local, không đóng gói lại. Có đường footage adapter/markup unit-tested; mẫu nghiệm thu dùng graphics, chưa render footage bên ngoài |
| TTS | Một request `gemini-2.5-flash-preview-tts`, HTTP 200, 22.851 s raw voice, **120 input + 571 audio = 691 token**, không retry |
| Supplied audio | Adapter giữ nguyên bản gốc/copy theo hash, cần permission; active input/mix checksums và stale mix check được unit test |
| Mix | Voice/music/SFX stems; music/SFX tổng hợp nguyên bản; sidechain duck và loudness target bằng FFmpeg. Audio đã decode, peak được đo; listening/phát âm cần người duyệt C |
| Profiles | Draft 360×640 và Preview 540×960 phục hồi: PASS QA. Final 1080×1920 vòng đầu thất bại kiểm tra hình; Final phục hồi BLOCKED do Chrome capture. Không đánh dấu P5 PASS |
| Scene cache | Cache compile source theo scene/asset/font/library/compiler/profile; thử scene response giây 14 đổi accent trong palette: **5 hit + 1 miss**. Khôi phục nguyên bản: **6 hit** |
| Render cache | Full composition key có root/captions/audio/scene dependencies; output cùng hash có thể reuse. Không tuyên bố scene MP4/frame cache: hiện vẫn full render để giữ mix/caption đúng |
| Handoff | Chức năng đã triển khai và chặn QA lỗi; **BLOCKED** với project thật cho tới khi Final hợp lệ. Gói vòng đầu đã gắn REJECTED-QA. CapCut manual, không hứa editable CapCut effects |

Trong vòng xem snapshot đầu, phát hiện sơ đồ response đặt APP/SERVER ngược thứ tự với storyboard; đã sửa thành SERVER→APP trước Preview/Final. Draft đầu giữ làm bằng chứng kỹ thuật, không phải bản Draft bàn giao chính. Draft vòng này có một accent thử nghiệm thuộc palette; sau lỗi xuất style, các bản không hậu tố recovered đều bị loại. File bàn giao cuối được chỉ rõ ở phần phục hồi dưới đây.

### Phục hồi lỗi xuất video được QA phát hiện

QA ảnh decode đã **loại các output vòng đầu**: CSS/script sub-composition bị rơi, chữ nhỏ ở góc dù snapshot trình duyệt trông đúng. Source root thiếu `<head>/<body>` tường minh; browser tự sửa, còn producer parser không tạo head/body để gắn lại style/script. Đã sửa cấu trúc HTML, không vá/copy render engine HyperFrames.

Đoạn probe `--start/--end` gặp stall frame 0 và đã bị hủy/timeout; chưa xác minh đường partial-span này hoạt động trên môi trường hiện tại. Full-project probe 1 giây bằng HyperFrames thật xuất thành công, ảnh decode có style và nội dung đúng. Các profile phục hồi dùng full composition, một worker, không dùng renderer thay thế.

Handoff thử đầu đã được tạo trong một chuỗi shell dù bước QA trước đó lỗi; gói này nay gắn **REJECTED-QA**, không bàn giao làm bản đạt. Hàm handoff đã bổ sung gate QA và unit test chặn gói mới khi media không đạt. Bằng chứng lỗi vẫn giữ để đối chiếu.

Validator bổ sung kiểm tra độ phủ nội dung cho motion graphics (ngưỡng 2% trên sáu midpoint), cùng decode/codec/frame/audio/motion checks. Lấy mẫu giữa các cảnh thay vì đúng frame entrance có opacity thấp; không giảm ngưỡng để bỏ qua lỗi. Đây là heuristic cho mẫu graphics, không phải hệ thống QA/SQS P6.

**Trạng thái thực tế:** `draft-recovered.mp4` và `preview-recovered.mp4` đạt QA mẫu. Final không hậu tố bị loại vì lỗi style; Final phục hồi đang được thử, chưa có file đạt QA. P5 và handoff vì vậy **BLOCKED**, chưa được nghiệm thu. Draft là scene-edit palette test; Preview đã khôi phục accent gốc. Cache được thử lại trên source đã sửa.

Căn narration dùng ASR làm bằng chứng thời gian theo scene rồi trim/tempo vào các ô 4 giây đã duyệt. ASR nhầm các từ kỹ thuật như JSON/GET; text phụ đề giữ script đã duyệt. Không coi lỗi ASR là bằng chứng lời TTS thực phát âm sai hoặc đúng; cần nghe thực tế. Không tạo thêm request TTS để tự sửa giọng khi chưa được cấp quyền.

## Tests, benchmark và giới hạn nghiệm thu

Kết quả cuối, thời gian và RAM từng render được đồng bộ vào evidence JSON và phần cập nhật cuối bên dưới. Đo toàn process tree mỗi 100 ms; sum RSS có thể đếm shared pages, CPU/peak chỉ là quan sát lấy mẫu. Render tuần tự một worker, software browser GPU; không so tốc độ giữa profile như một benchmark kiểm soát hoàn toàn.

Lần kiểm thử gần nhất: **unit 16/16 PASS**, regression Batch 1 **13/13 PASS**, proxy integration **1/1 PASS**. Integration toàn bộ vòng trước **FAIL** do phát hiện Final bị mất style; chưa chạy lại full integration vì Final phục hồi chưa đạt. Không đánh dấu P5 hoàn thành từ các kết quả còn thiếu.

Ngày 29/11, sau khi tiếp tục, probe DPR 2 dài 1 giây xuất 1080×1920 thành công và có style. Render full 24 giây bằng cùng phương pháp bị kẹt 0/720 frame hơn 120 giây, lặp lại tình trạng capture trước đó. Đã dừng theo quy tắc dừng khi lỗi lặp; chưa có `final-recovered.mp4` đạt QA. Log `artifacts/batch02/final-recovered-render.stderr.log`; file lỗi và transaction dở được giữ, không xóa cache. Bước tiếp theo là chẩn đoán Chrome/HyperFrames trong môi trường ổn định, rồi render lại, kiểm tra ảnh decode, chạy integration đầy đủ và tạo handoff; không cần tạo lại TTS.

Lệnh và cách phục hồi ở [BATCH_02_USAGE.md](BATCH_02_USAGE.md). Checkpoint project giữ trạng thái creative/manifest/transcript/override; media gốc/cache được giữ riêng. File output đều có source revision/render key/checksum. Private artifacts không có trong repo; summary không có khóa/base64/media.

**Chưa nghiệm thu:** C, nghe chất lượng giọng/nhạc/đồng bộ, safe-zone trên app TikTok/Shorts thực, import/export CapCut UI, footage bên ngoài. Không chấm SQS hoặc xây hệ P6. Các giới hạn này không được gắn nhãn PASS tự động. Không bật billing hoặc dùng paid feature; Free Tier do người dùng xác nhận, chưa đối soát billing dashboard. Codex usage không được tool cung cấp nên không bịa token/quota; Gemini usage là số response trả thật.
