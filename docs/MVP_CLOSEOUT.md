# MVP Closeout — chất lượng audio

Người dùng đánh giá tổng thể video REST API đạt yêu cầu bản demo, đồng thời báo một số chữ không có giọng đọc tương ứng. Phản hồi này không phải phê duyệt Gate C. Sau khi được cung cấp đường dẫn revision 6, người dùng đã xác nhận duyệt video đó. Revision 5 và review gốc được giữ tại project local.

## Nguyên nhân và xử lý

Đối chiếu transcript với ASR local Whisper base (CPU, offline) của TTS gốc, `voice-timed.wav`, `mix.wav` và audio trong MP4. ASR của TTS gốc nhận được cuối câu “để tạo đơn” và thuật ngữ cuối scene stateless; ở voice-timed và bản video cũ, ASR thể hiện câu bị cụt. Như vậy dấu hiệu mất từ đã xuất hiện trước mix, không có bằng chứng cần gọi lại TTS. ASR nghe sai một số từ kỹ thuật, nên các kết quả chỉ là bằng chứng hỗ trợ, không phải transcript chuẩn.

Đã xác định lỗi FFmpeg trimming: `-t` đặt sau `-i` giới hạn **đầu ra**, nên với `atempo < 1` phần giọng kéo chậm bị cắt theo thời lượng ban đầu. Điều chỉnh `-t` thành input option, dành khoảng an toàn cho tốc độ, kiểm tra word-boundary ASR và từ chối scene nếu giọng đã đổi tốc độ vẫn dài hơn scene; không cắt phần vượt. Ranh giới ASR và tốc độ vẫn cần nghe vì timestamps có thể sai.

Revision 6 dùng nguyên TTS hiện có, mix lại local và FFmpeg copy video stream, không render lại hình. Hash stream hình trước/sau giống nhau. QA kỹ thuật bản mới PASS: 540×960, 30 fps, 24 giây, 720 frame, full decode, audio và kiểm mẫu motion. ASR bản mới nhận lại “để tạo đơn” và phần cuối stateless; cần người nghe xác nhận toàn bộ lời, nhất là tên POST, GET, JSON, stateless và HTTP API. Không phát sinh Gemini request.

## Nghiệm thu và giới hạn

- Gói hiện hành `projects/rest-api-vi/output/mvp-540-native-preview-9a4fce8e2133/`; SHA-256 video `9a4fce8e21336ab9a76517560fa078f87fa4a584bd81b97d064f53990b582ffa`.
- Revision 6, state `EXPORTED`, Gate A/B giữ nguyên và **Gate C đã được người dùng duyệt** cho video có checksum nêu trên. Approval gắn với chính package và checksum; checkpoint local `cp-12081451dde34be7ae5e6e8e7ae27fbf`. Video chưa được tự động publish.
- ASR từng lớp, timestamp và so sánh được lưu local tại `artifacts/mvp-closeout/`; log xử lý và test tại `artifacts/batch02/mvp-closeout-*.log`. Audio gốc và các package cũ không bị xóa.
- Tests liên quan 15/15 PASS; so sánh hash stream và QA video thực PASS. Native Full HD vẫn là blocker được chấp nhận; CapCut cloud draft chưa xác minh; không xử lý lại trong closeout.
- MVP chuyển sang sử dụng thực tế theo [MVP_USAGE.md](MVP_USAGE.md), với giới hạn giọng tổng hợp, căn scene theo ASR và yêu cầu nghiệm thu con người cho các video tiếp theo.
