# P1 — bàn giao thủ công, không tự động upload

> Bổ sung: [Batch 1](BATCH_01_REPORT.md) đã thử một upload Gemini được người dùng cho phép; CapCut vẫn manual, chưa thử import/export UI. Các bước bàn giao dưới đây không tự cấp quyền upload mới.

Mẫu tổng hợp không chứa dữ liệu riêng tư: xem đường dẫn cụ thể trong `P1_REPORT.md`.
Các bước dưới đây là hướng dẫn chờ người thao tác; không phải bằng chứng đã chạy CapCut/Gemini.

## CapCut Desktop

1. Mở CapCut đã có trên máy, chọn Create project, Import file `p1-vertical-vi.mp4` từ thư mục mẫu.
2. Kéo MP4 xuống timeline; đặt 9:16. Kiểm tra đủ 6 giây, dấu tiếng Việt và âm thanh ở đầu/giữa/cuối.
3. Có thể import `captions.srt` nếu phiên bản đang dùng hỗ trợ. Chữ gốc đã burn-in: không thêm SRT nếu gây trùng chữ. `tone.wav` là âm thanh nguồn, chỉ thêm khi tắt tiếng audio trong MP4.
4. Xuất sang tên mới `capcut-p1-manual.mp4`, H.264, 1080×1920, 30 fps; tránh tài nguyên/hiệu ứng yêu cầu trả phí. Không bật cloud sync hay publish.
5. Ghi lại phiên bản, ảnh timeline, cấu hình export và kiểm tra file xuất bằng FFprobe khi đã sửa được công cụ. Chưa có bằng chứng bước này trong phiên P1 hiện tại.

MP4 là bản phẳng, không chuyển đồ họa thành layer/text/keyframe CapCut. Python là nguồn có thể sửa; CapCut chỉ có thẩm quyền cho file xuất thủ công mới, không ghi đè MP4 nguồn. Không sửa draft JSON nội bộ.

## Gemini Free Tier

1. Trong AI Studio, chọn đúng project; tự kiểm tra tier hiển thị Free và không liên kết billing trong Google Cloud. Người dùng thông báo có project Free Tier, nhưng agent chưa có quyền xem trạng thái tài khoản.
2. Xem Models/Pricing và Rate limits của chính project. Chỉ chọn model có mục Free Tier khả dụng; ghi model ID, ngày kiểm tra, RPM/TPM/RPD thực tế. Không suy ra quota từ tài khoản khác, không bật billing.
3. Khóa đặt qua biến môi trường `GEMINI_API_KEY` hoặc `GOOGLE_API_KEY`, hoặc `.env.local` tại workspace (probe P1 đã hỗ trợ đọc file này); không gửi trong chat, URL, log hoặc Git. Shell khác không tự thay đổi environment của Codex đang mở. Bổ sung P1 đã list-models và nhận JSON thật trên `gemini-3.5-flash-lite`; xem báo cáo, chưa thử upload media.
4. Muốn phân tích media: cần người dùng cho phép upload cụ thể. Phiên này chưa upload mẫu. Có thể tự tải mẫu tổng hợp vào Gemini Web rồi dùng prompt dưới đây; không dùng giao diện Web không chính thức.
5. Khi gặp 429: dừng lượt thử P1, ghi trạng thái đã khử thông tin nhạy cảm, chuyển kiểm tra local/thủ công. Không retry liên tục, đổi sang model trả phí hay nâng tier.

Prompt dùng khi người dùng chủ động upload mẫu:

```text
Kiểm tra video tổng hợp P1 6 giây. Trả JSON, không markdown:
{"source":"gemini_manual","model":"<model nếu biết, nếu không null>",
 "duration_seconds":null,"aspect_ratio":null,
 "vietnamese_text_observed":[],"diacritics_readable":null,
 "motion_observed":[],"audio_observed":null,
 "issues":[],"uncertainties":[]}
Chỉ mô tả điều quan sát được. Không suy đoán fps/codec từ hình ảnh.
Phân biệt không có âm thanh với không được cung cấp âm thanh.
```

Fallback đã thực hiện: kiểm tra metadata, giải mã và khung hình cục bộ; kết quả `manual-review.json` là đánh giá local của agent, KHÔNG phải kết quả Gemini. Người dùng xem video/nghe tone và nghiệm thu cuối. Kết quả Gemini nếu có phải lưu riêng, không thay nhãn kết quả local.

## Nguồn chính thức đã đối chiếu ngày 2026-11-29

- [HyperFrames CLI source](https://github.com/heygen-com/hyperframes/blob/main/docs/packages/cli.mdx): dùng help của bản cài làm thẩm quyền; `npx` có thể cài tự động. Không chạy `npx hyperframes` khi chưa được phép cài.
- [HyperFrames skill instructions](https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes-cli/references/init-and-scaffold.md): lệnh thiết lập skill chính thức `npx hyperframes skills`. Chưa thực hiện; cần cho phép cài bản CLI pin version và skill phù hợp trước, sau đó kiểm tra help/doctor và render mẫu thật. Không dùng cloud render.
- [CapCut desktop import](https://www.capcut.com/resource/capcut-for-laptop) và [định dạng import](https://www.capcut.com/resource/capcut-desktop-download): xác nhận đường bàn giao file qua UI. Chưa tìm thấy tài liệu API/SDK công khai cho điều khiển timeline Desktop; không kết luận mọi API CapCut đều không tồn tại.
- [Gemini billing](https://ai.google.dev/gemini-api/docs/billing), [pricing](https://ai.google.dev/gemini-api/docs/pricing), [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits): kiểm tra tier/model/quota thực tế theo project. Các trang billing/rate limits được công cụ web chuyển tới miền `aistudio.google.com`. Không xác nhận tier tài khoản chỉ bằng tài liệu.
