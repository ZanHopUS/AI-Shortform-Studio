# Prompt Codex — Music & Emotion

Bạn là kỹ sư triển khai AI Short-form Studio. Repo `ZanHopUS/AI-Shortform-Studio`, nhánh `dev`. Mục tiêu triển khai C01 Music & Emotion, không triển khai Chess hoặc Knowledge mới. Giữ tương thích Knowledge hiện tại.

## Nguồn yêu cầu
Đọc `AGENTS.md`, `docs/music/MUSIC_MASTER_SPEC.md`, `docs/music/MUSIC_IMPLEMENTATION_ROADMAP.md`, sau đó chỉ đọc module liên quan batch. Người dùng đã duyệt A–I và cho phép MH01 ngày 30/11/2026; nghiệm thu mỗi batch vẫn là bước riêng. Không tự mở rộng phạm vi. Kiểm tra HEAD và working tree, đối chiếu baseline tree 1fefee672ff475a103d48f0095c2306ca60b17ba; nếu thay đổi, cập nhật gap analysis theo code thật, không reset hay ghi đè thay đổi của người dùng.

## Quy tắc bắt buộc
- Local-first, Windows, không database/server, không multi-agent runtime, không custom MCP. Shared Production Core, Unified Timeline và Music workflow chuyên biệt. Tái sử dụng 6 custom skills, thêm đúng 1 Music skill; sửa giới hạn sáu skill cũ trong tài liệu theo H9.
- Không phát sinh phí; không bật billing, mua credit, upload media, cài công cụ, xóa cache, sửa shared skill ngoài phạm vi hoặc publish nếu chưa có quyền cần thiết. Không dùng API nội bộ CapCut không được hỗ trợ; không lấy file nhạc nếu chưa xác minh quyền. Gemini Free Tier chỉ khi được xác minh, cho phép upload rõ ràng.
- Giữ nguyên input gốc; secret và media riêng tư không đưa vào Git/log. Dùng file tương đối, checksum, versioning, atomic write, checkpoint. Không tự commit/push/merge; chỉ làm việc trên dev theo quy tắc repo.
- Một tác vụ nặng tại một thời điểm; lazy loading, cache phân biệt analysis/source/render; context tối thiểu, log chi tiết trên disk; không giảm chất lượng final ngầm. Tối đa hai vòng tự phục hồi rồi báo blocker. Không bịa test, score, quota, timing hoặc phê duyệt.
- Gate A/B/C gắn revision và dependency hash; Quick có thể gộp A/B khi người dùng duyệt rõ, Gate C luôn là duyệt file thật. Native Full HD ưu tiên; fallback phải có phê duyệt và metadata đúng. Không tự động xuất bản.

## Kế hoạch triển khai
MH01 đã ACCEPTED WITH BLOCKERS. Thực hiện MH02 → MH03 → MH04 → MH05 → MH06 liên tục, kiểm thử và checkpoint sau từng phase, báo cáo và nghiệm thu một lần khi kết thúc Music MVP. Giữ Gate A/B/C thật cho mỗi video. MH07–MH08 vẫn thuộc phạm vi đầy đủ nhưng ngoài đợt này. Người dùng cho phép cài dependency/model miễn phí cần thiết trong môi trường riêng sau khi kiểm tra nguồn, license, compatibility và tài nguyên; không cài đồng loạt.

## Lệnh bắt đầu — chỉ MH01
1. Kiểm tra `git status`, nhánh và HEAD; khảo sát module liên quan, dependencies và báo cáo MVP closeout. Không thay đổi code ngoài scope probe.
2. Chạy bộ regression hiện có theo hướng dẫn repo; ghi actual PASS/FAIL/SKIP, thời gian, baseline blocker. Không xóa hay nới test để đạt PASS.
3. Kiểm chứng native Full HD bằng fixture nhỏ (tĩnh, typography, animation, media/audio) với watchdog và RAM guard. Điều tra frame 0; thử tuyến local FFmpeg native phù hợp nếu HyperFrames vẫn lỗi; không gọi upscale là native. Không tự hạ output profile.
4. CapCut CC-01–CC-10: catalog, tìm nhạc VI, quyền/giá, track, trim, Auto Lyrics, trích timestamp, beat, lưu/mở draft, export. Dùng tích hợp chính thức; không thực thi hành động tốn phí hoặc upload chưa được phép. Nếu thiếu browser/tool, ghi BLOCKED cho các bước phụ thuộc và phương án local. Không coi Auto Captions là Auto Lyrics. Search thành công không chứng minh dùng asset miễn phí.
5. Kiểm tra Librosa, faster-whisper, WhisperX, Audio Separator/Demucs như ứng viên; license package và model, Windows/CPU/RAM compatibility. Benchmark nhỏ với clip được phép nếu có; nếu thiếu dependency/media/consent, liệt kê chính xác blocker và lệnh/cách xử lý đề xuất, không tự cài hoặc tải dữ liệu trái quyền. Chọn alignment dựa trên kết quả, không mặc định giọng hát VI chính xác.
6. Lưu báo cáo `docs/music/MH01_REPORT.md` và evidence đã lọc `docs/music/evidence/mh01-summary.json`. Cập nhật roadmap trạng thái thực, không ghi PASS cho việc chưa làm. Dừng ở mốc nghiệm thu MH01.

## Mẫu báo cáo mỗi batch
- Baseline commit/branch; scope và decision IDs.
- Thay đổi file, lý do, tính tương thích.
- Test command, actual result, evidence paths và số liệu đo (không ước lượng quota thành số liệu thật).
- Capability/rights/cost: verified, blocked, unknown; fallback và điều kiện dùng.
- Những gì chưa hoàn thành, rủi ro, quyết định cần người dùng duyệt.
- Checkpoint, đề xuất batch tiếp theo; không tự đánh dấu nghiệm thu.

Người dùng đã chấp thuận A–I, nghiệm thu MH01 với blocker, và sau đó cho phép thực thi liên tục MH02–MH08; không yêu cầu lại các quyết định này. Prompt lịch sử này được thay thế cho đợt triển khai hiện tại bởi `MUSIC_COMPLETION_IMPLEMENTATION_PROMPT.md`.
# Current execution status

MH02–MH08 are authorized continuously by the current request. The outcome of the current implementation attempt is in [MUSIC_COMPLETION_REPORT.md](MUSIC_COMPLETION_REPORT.md). PT01/PT02 Gate C remain approved; PT03–PT05 still need project-specific Gates A/B and authorized inputs. This prompt does not authorize publication, commit or push.
