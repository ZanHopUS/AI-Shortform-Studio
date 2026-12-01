# Batch 3 — Simplified MVP

Trên `dev`, tiếp nối `64d500f`. Người dùng chấp nhận giới hạn Batch 2 và tạm hoãn native Full HD / browser CapCut.

| Hạng mục | Trạng thái và bằng chứng |
|---|---|
| Preview và handoff thực | PASS kỹ thuật: dùng `preview-recovered.mp4` có receipt, checksum và scene cache khớp, không render lại; gói local `projects/rest-api-vi/output/mvp-540-native-preview-70d21cae2259/`, 540×960, QA/full decode/audio và mẫu hình. Nội dung caption cần người xem; Gate C chờ người thật. |
| Upscale | Có tùy chọn FFmpeg 1080×1920 và QA sau upscale; nguồn 540×960 được ghi rõ. Chưa chạy upscale thực tế trong batch này. |
| Phê duyệt và revision | Gate C yêu cầu gói MVP QA đạt, revision và checksum khớp; issue critical/fail từ review hiện tại chặn C. A/B giữ nguyên, không tạo approval giả; revision có CLI. |
| Project mới | Có init, author JSON theo schema, storyboard tổng quát và scene chữ tổng quát cho chủ đề khác REST. Chưa render video thứ hai; voice timing cần người chỉnh và audio có quyền. |
| Skills, analytics, usage | Skills tối giản trong workspace; record thủ công theo schema, không tự lấy platform analytics, không bịa usage. |
| CapCut | MCP đã xác thực từ Batch 2-R; cloud draft/browser tạm hoãn, manual handoff. |
| Full HD native | KNOWN BLOCKER: HyperFrames capture kẹt frame 0. Không xóa test hoặc chuyển thành PASS. |

Không gọi Gemini hoặc TTS, không render lại video. Không phát sinh chi phí dự kiến từ thao tác local. Xem [MVP_USAGE.md](MVP_USAGE.md) cho workflow và hạn chế.

Unit **21/21 PASS**, regression Batch 1 **13/13 PASS**; integration **8/9 PASS**, bài native Final tiếp tục FAIL do thiếu output hợp lệ. Log cục bộ `artifacts/batch02/mvp-unit-final.log`, `mvp-batch01.log`, `mvp-integration.log`; evidence đã lọc tại [batch03-summary.json](evidence/batch03-summary.json). Lần TTS Batch 2 được ghi vào ledger local từ usage provider đã quan sát; thời điểm lịch sử và billing để không xác minh.

Checkpoint review `cp-68c7abfd6b1b4aaa92fd7402d4cc17af`: project ở `REVIEWING`, revision 5, A/B giữ nguyên, C pending. Sau các sửa cuối, chạy thêm bốn test trọng tâm về approval/output và chức năng MVP: 4/4 PASS.
