# Sử dụng MVP

Chạy các lệnh từ root workspace trên nhánh `dev`, với `.tools/python-env/Scripts/python.exe` là Python đã cài. Không cần tài khoản trả phí. Project, video, cache, usage và cấu hình local không được đưa vào Git.

## Dự án mới

1. Tạo workspace: `python -m tools.scripts.workspace init ten-du-an` (ID chữ thường, số và dấu gạch). Đặt media được cấp quyền vào `projects/ten-du-an/input/`; giữ nguyên bản gốc.
2. Chuẩn bị `creative/brief.json` và `hooks.json` theo `schemas/brief.schema.json` và `schemas/hooks.schema.json`: chủ đề, người xem, nguồn/quyền, ba hook và hook được chọn. Có thể nhờ Codex soạn; kiểm tra dữ kiện và quyền. Chuyển trạng thái `ANALYZING`, rồi `CREATIVE_REVIEW` bằng `python -m tools.scripts.workspace transition ten-du-an --value TEN_TRANG_THAI`.
3. Trình bày brief và ba hook cho người thật. Chỉ sau khi người dùng duyệt A, ghi `python -m tools.scripts.workspace approve ten-du-an --value A --actor ten-nguoi-duyet`, rồi transition sang `STORYBOARD_REVIEW`.
4. Soạn `storyboard.json`, `style.json`, `transcript.json` theo schemas tương ứng, cùng revision hiện tại. Caption lấy transcript đã sửa; scene liên tục, số frame và FPS khớp. Các component hiện có: kinetic, request, resource, response, stateless, summary; dự án khác REST dùng graphic chữ tổng quát. Render storyboard: `python -m tools.scripts.creative --project ten-du-an`. Mở `creative/storyboard.html`, duyệt nội dung, timing, motion, giọng, captions, nhạc/SFX và quyền. Sau duyệt B thật, dùng lệnh approve với `--value B`, rồi transition `PRODUCING`.
5. Dùng audio đã có quyền: gọi `tools.adapters.speech.supplied(project, 'input/voice.wav', 'mô tả quyền')` trong Python. Căn từng scene với giọng thực và lưu `production/audio/voice-asr.json` gồm `input_sha256` của bản voice đang chọn và `findings.segments` với `start_seconds`/`end_seconds` cho từng scene, theo thứ tự. Có thể dùng ASR local `python -m tools.scripts.media_analysis ten-du-an input/voice.wav asr`, sau đó người dùng chỉnh timing; không tự coi ASR là đúng. Gọi `tools.adapters.audio.prepare(project)` để mix. Giọng Gemini chỉ khi được phép riêng và xác minh Free Tier; không tự gọi.
6. `python -m tools.scripts.production render --project ten-du-an --profile preview` chạy HyperFrames một worker. Nếu thất bại, giữ log và báo blocker. Caption burn-in nên SRT chỉ dùng khi cần phụ đề riêng. Render là tác vụ local, không đảm bảo mọi máy đủ RAM.
7. `python -m tools.scripts.mvp_export ten-du-an` kiểm receipt, revision, source/cache, audio và QA rồi tạo gói `output/mvp-.../`: MP4, WAV, SRT, source ZIP và `handoff.json`. Muốn 1080×1920 upscale có chủ ý, thêm `--upscale`; source vẫn 540×960, không phải Full HD native. Không ghi đè gói cũ. Các sample QA không thay thế việc xem, nghe, kiểm nguồn/quyền và safe-zone trên thiết bị thật.
8. Chuyển `REVIEWING`, trình bày gói và xin duyệt C thật. Chỉ sau khi người dùng duyệt mới ghi `python -m tools.scripts.workspace approve ten-du-an --value C --actor ten-nguoi-duyet --handoff output/mvp-ten-goi`; lệnh chặn nếu thiếu gói QA đạt hoặc checksum/revision không khớp, và gắn phê duyệt với đúng video. Transition `APPROVED` rồi `EXPORTED`. Không tự publish. CapCut nhận MP4/WAV/SRT thủ công; MP4 là bản phẳng, source HTML có thể sửa riêng.

Các trạng thái/approval được checkpoint. Dùng `python -m tools.scripts.workspace checkpoint ten-du-an --value label`; `resume` và `rollback --value cp-...` phục hồi theo hợp đồng, rollback yêu cầu duyệt lại. Sửa có phạm vi: `python -m tools.scripts.workspace revise ten-du-an --value scene-id --impact production --reason "mô tả"`; impact `content` bỏ A/B/C, `storyboard` bỏ B/C, `production` bỏ C, `metadata` giữ approval. Không chỉnh trực tiếp để né phê duyệt.

## Ghi chép thủ công

`python -m tools.scripts.mvp_records ten-du-an review duong-dan.json` và `analytics duong-dan.json` kiểm `schemas/review.schema.json` và `schemas/analytics.schema.json`; dữ liệu do người dùng cung cấp, có revision, định nghĩa chỉ số và cửa sổ đo. Chưa có dữ liệu thì để null, không suy đoán. Không ghi đè báo cáo đã có. Review fail hoặc issue critical chặn C.

`python -m tools.scripts.mvp_records ten-du-an usage duong-dan.json` thêm một dòng vào `usage/ledger.jsonl`. JSON cần `task`, `model`, `started_at`, `ended_at`, `usage`, `limits`, `caveats`; trường không đo được để null. Không đưa khóa hay media vào record. Cơ chế này không tự đo token, chi phí hay analytics nền tảng.

## Project REST đã có

Gói hiện tại `projects/rest-api-vi/output/mvp-540-native-preview-9a4fce8e2133/` là revision 6, 540×960, dùng lại hình gốc và sửa cắt mất từ trong audio. Người dùng đã duyệt Gate A/B/C cho revision này. Gói revision 5 `mvp-540-native-preview-70d21cae2259/` được giữ làm bằng chứng, có lỗi giọng bị cắt. Xem [MVP_CLOSEOUT.md](MVP_CLOSEOUT.md).

Trước nghiệm thu mỗi video, so script với ASR local trên giọng gốc, giọng đã căn và audio bản xuất; đối chiếu từ nghi ngờ bằng cách nghe, đặc biệt cuối scene. ASR có thể nghe sai từ kỹ thuật và không chứng minh phát âm đúng. Native 1080×1920 HyperFrames vẫn là known blocker, không được báo PASS. CapCut MCP đã xác thực, workflow draft cloud chưa được xác minh và đang tạm hoãn.
