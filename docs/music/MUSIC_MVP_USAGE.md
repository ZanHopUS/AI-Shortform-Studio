# Music workflow — sử dụng local

Chạy lệnh tại repository root trong Python environment đã cấu hình. Timeline của Studio là nguồn timing duy nhất; asset gốc không bị ghi đè. Khai báo quyền riêng cho từng nguồn và nền tảng. Gate A/B/C là phê duyệt thật; CLI không tự duyệt. Xem [MUSIC_COMPLETION_REPORT.md](MUSIC_COMPLETION_REPORT.md) để biết trạng thái và giới hạn.

## Tạo project và xem các lựa chọn

```powershell
python -m tools.workflows.music init my-song --mode M03 --workflow-mode Balanced --profile 9:16 --fps 30 --seconds 24
python -m tools.workflows.music catalog my-song
python -m tools.workflows.music plan my-song
python -m tools.workflows.music propose my-song
```

`init` tạo project dưới `projects/`. `catalog` báo rõ mức hỗ trợ style, typography, animation, transition và VFX hiện tại; `propose` tạo ba phương án chứ không chọn hoặc duyệt thay người dùng. Chuẩn bị brief/asset rights rồi xin Gate A. Timeline, media, lời và quyền phải đúng schema/contracts hiện có; sau đó tạo storyboard (`storyboard`) và xin Gate B.

## Nhập lời và timing

```powershell
python -m tools.workflows.music lyrics-import my-song --source input/lyrics.srt --format srt --language vi --permission "user supplied for personal TikTok use" --destinations tiktok
```

Nguồn phải nằm trong project và không bị sửa. Hỗ trợ SRT, LRC và ASS cơ bản; quyền sử dụng lời phải nêu rõ. Timing nhập theo dòng, không suy ra karaoke. Chỉ timing từng từ được người kiểm tra xác nhận và khớp toàn bộ chữ mới bật karaoke; ASR tự động là bản nháp.

## Render và bàn giao

Sau Gate B, chạy `manifest`, rồi:

```powershell
python -m tools.workflows.music render my-song --destination tiktok
python -m tools.workflows.music qa my-song --source preview/music-r1.mp4
python -m tools.workflows.music package my-song --source preview/music-r1.mp4
```

Renderer FFmpeg dùng một worker, cache theo hash dependencies và từ chối cảnh có lỗ hổng thời lượng hoặc sai kích thước native; không upscale ngầm. Timeline hỗ trợ FPS 30/60, nhiều cảnh, stem nhạc/voice/SFX, caption dòng, filter/typography/motion đã đăng ký. Tính năng chưa triển khai bị từ chối hoặc giữ trạng thái PARTIAL/NOT_TESTED trong catalog. Package gồm MP4/WAV/SRT/ASS và source archive của Studio; không phải dự án CapCut có layer chỉnh sửa.

Technical QA kiểm tra profile, frame count, decode, audio, checksum, rights và Gate A/B. Nó không thay nghe/xem thủ công, MQS có rating bằng chứng, hoặc Gate C trên đúng file. Không render lại output có cache hợp lệ. Manual analytics/review/usage được ghi local; usage phải theo `schemas/usage.schema.json`, không ghi secret/API key.

## Dự án đã duyệt và giới hạn

PT01 revision 5 và PT02 revision 3 giữ nguyên. Xem [báo cáo MVP](MUSIC_MVP_REPORT.md) để lấy checksum/handoff. Render HyperFrames native hiện BLOCKED; CapCut upload media MCP UNKNOWN; alignment lời hát theo từ chưa có ground truth; những feature nâng cao MH07 còn BLOCKED/PARTIAL. Dự án mới cần input có quyền, Gate A/B và Gate C riêng.
