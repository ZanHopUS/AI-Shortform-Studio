# Music MVP — kết quả MH02–MH06

Trạng thái: **PARTIAL / ACCEPTED PROTOTYPES; Music MVP chưa đạt đầy đủ quality gate**. Người dùng duyệt Gate C của PT01 revision 5 và PT02 revision 3; việc duyệt hai video không xác nhận các capability khác. Không commit, push hoặc xuất bản.

| Phạm vi | Trạng thái | Bằng chứng và giới hạn |
|---|---|---|
| MH02 timeline, schema, checkpoint | PASS có giới hạn | Timeline v2, validator, project Music, chuyển đổi legacy có giả định offset; unit và integration. Không khẳng định di trú đầy đủ mọi dự án. |
| MH03 audio intelligence | PARTIAL | Librosa và cache theo hash; phân tích nhạc thật và fixture beat. BPM chưa có ground truth; chưa benchmark tách giọng hoặc alignment tiếng hát. |
| MH04 lyrics và caption | PARTIAL | SRT/LRC/TXT, ASS, sửa lời và timing theo dòng; karaoke chỉ dùng khi có timing từng từ được xác minh. SRT nguồn tự động, độ lệch chưa đo bằng nhãn người. |
| MH05 creative production | PARTIAL | Năm mode có fixture kỹ thuật; PT01/PT02 được duyệt thực tế. Các hiệu ứng, chuyển cảnh và preset chưa được xác minh đầy đủ từng mục; không coi toàn bộ catalog là PASS. |
| MH06 workflow và QA | PARTIAL | Kiểm tra kỹ thuật, quyền, checksum, package, Gate A/B/C; chưa đủ số điểm từng tiêu chí để tính MQS, regression còn một lỗi baseline. |
| HyperFrames native | BLOCKED | Launcher 0.9.106 khôi phục, Chrome capture lỗi Target closed; FFmpeg native là đường thay thế được chấp thuận. |
| CapCut | PARTIAL | Tìm nhạc đã xác minh trước đó; không giả định draft, Auto Lyrics, tải audio hay export hoạt động. |

## Sản phẩm và phê duyệt

* PT01 revision 5: `projects/music-pt01/output/mvp-music-4d8856477443/video.mp4`, SHA-256 `4d885647744392e6bd08c90a22720186759bdaa9428635456647d0c7283aed4d`; video nguồn phủ toàn màn hình 720×1280 gốc theo lựa chọn của người dùng, 30 fps, 21,1 giây, 633 khung hình. Không upscale. Checkpoint Gate C `cp-7e8a1e90e21c4c569cf5e0bcc3959133`.
* PT02 revision 3: `projects/music-pt02/output/mvp-music-3d5d46f6fe4a/video.mp4`, SHA-256 `3d5d46f6fe4a942496c826065b504a83029404a0550a88d5174cb61eb88b9138`; ảnh tĩnh tổng hợp, native 1080×1920. Checkpoint Gate C `cp-9cf118213020407aa5d2b1961f1abd53`.
* Hai thư mục đầu ra có MP4, WAV, SRT, ASS, source và handoff checksum; PT02 dùng `editable-source-complete.zip`. Gate C và tính toàn vẹn của hai handoff đã xác minh lại. Approval Knowledge `rest-api-vi` còn hợp lệ.
* Người dùng xác nhận quyền thử nghiệm và đăng TikTok cá nhân cho nhạc, footage và hiển thị lời; quyền YouTube chưa xác minh. Nội dung và media chỉ nằm local. Không upload, gọi Gemini hay phát sinh phí.

## Kiểm thử và benchmark

Unit 40/40 PASS; regression Batch 1 13/13 PASS; integration 12/13 PASS, **FAIL** `test_approved_production_exports_and_receipts` vì thiếu file Final của dự án Knowledge cũ. Đây là blocker baseline được giữ nguyên, không đánh dấu PASS. Targeted Music sau thay đổi song ngữ 17/17 PASS tại `artifacts/mh01/music-bilingual-tests.log`.

Phân tích file nhạc 253,8 giây mất khoảng 29,41 giây; cache hit khoảng 0,072 giây trên máy hiện tại. Tempo ước tính 172,27 BPM chưa kiểm chứng, có thể lệch bội số. Fixture 11 nhịp tổng hợp cho precision 11/13 và recall 11/11 với tolerance ±0,1 giây; không phải benchmark nhạc có lời. ASR local trước đây đo WER 0,1 trên mẫu tiếng nói tiếng Việt 3 giây, không chứng minh chất lượng lời hát. Chưa có ground truth lời hát để đo lỗi timing dòng/từ. Thời gian render, CPU/RAM và mọi cache hit cho từng bản cuối chưa được ghi nhất quán: NOT MEASURED; không suy diễn.

MQS: **chưa chấm số**, vì người dùng chưa cung cấp điểm theo từng tiêu chí; nhận xét tổng thể đạt và đồng bộ nhạc là đánh giá định tính. Người dùng chọn sửa trọng số sáng tạo M02 từ 10 xuống 5 để tổng bằng 100.

## Checkpoint và thay đổi

Các checkpoint dự án được tạo trong quá trình triển khai, bao gồm PT01 `cp-ef5ec6d5c190491da3b52b1afd654aeb`, `cp-db29bfe3af604c5782ed770175b0e742` và checkpoint Gate C nêu trên; PT02 `cp-2621fd1f8e6d4891b902cc94ba0c52b3`, `cp-663b1dbeddef4443b1365030fd6b906e` và checkpoint Gate C nêu trên. Đây là checkpoint dự án thực tế, không phải khẳng định mỗi phase đã đạt gate.

Thay đổi gồm skill Music, schemas timeline/music/lyrics, workspace approvals và checkpoint, adapters, các module `tools/workflows/music`, validator, dependency pin, tests và tài liệu. Môi trường dependency nằm trong workspace; không cài model nặng khi chưa có benchmark và license model phù hợp.

## Việc còn lại

Cần ground truth được cấp quyền để đo alignment tiếng hát, benchmark và lựa chọn model nếu phù hợp; xác minh từng hiệu ứng/caption và khả năng dựng của năm mode trên media thực; hoàn tất các yêu cầu creative còn thiếu; nhận điểm MQS có bằng chứng; khôi phục fixture Final Knowledge để chạy integration. HyperFrames cần môi trường Chrome capture hoạt động. MH07–MH08 chưa triển khai; sau khi đóng các khoảng trống MVP có thể đánh giá kỹ thuật nâng cao, cache theo cảnh và tối ưu theo roadmap.
