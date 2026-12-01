# Music workflow — sử dụng local

Chạy lệnh tại repository root với Python trong môi trường dự án. Timeline của Studio là nguồn timing duy nhất. Khai báo quyền riêng cho từng nguồn và nền tảng. Gate A/B/C cần phê duyệt của người dùng. [Báo cáo triển khai](../MUSIC_COMPLETION_REPORT.md)

## Song-first từ một đầu vào

Trong Codex, gửi tên bài, link YouTube, file nhạc, ảnh/video, video mẫu hoặc ý tưởng. Có thể gửi một hoặc nhiều loại đầu vào. Codex sẽ tìm đúng bản ghi, đối chiếu quyền, phân tích dữ liệu có sẵn và soạn ba phương án. Link YouTube hoặc Pinterest có thể là reference. Việc lấy file cần phương thức tải được phép và giấy phép phù hợp với từng đích sử dụng.

~~~powershell
$py = '.\.tools\python-env\Scripts\python.exe'
& $py -m tools.workflows.music discover my-song --title 'Carefree' --idea 'Cinematic seaside'
& $py -m tools.workflows.music init my-song --mode M03 --workflow-mode Balanced --profile 16:9 --seconds 16
& $py -m tools.workflows.music ingest my-song --source 'D:\media\authorized.ogg' --author 'Artist' --license 'License from source' --permission 'Scoped proof of permission' --destinations internal-test --url 'https://example.org/track'
& $py -m tools.workflows.music analyze my-song --source 'input/<ingested filename>'
& $py -m tools.workflows.music propose my-song --source 'projects/my-song/creative/song-context.json'
~~~

The discovery command emits research queries for Codex and browser providers. Ingest accepts local verified files from official downloads or user mediation. It returns the asset ID, stream metadata and checksum. The concepts JSON includes a brief, evidence and three entries with distinct story, pacing and layout. Fields include title, palette, typography_direction, camera, effects_direction and lyrics_presentation. Codex can write original typesetting and motion treatments, including methods outside the starter catalog.

## Chuẩn bị timeline và tiếp tục qua các gate

Prepare a local recipe using the asset IDs returned by ingest. The configured project duration and shot durations agree. Source offsets and duration use microseconds.

~~~json
{
  "song": {"asset_id": "asset-audio-id", "start_us": 0, "fade_out_us": 350000},
  "creative_direction": {"title": "The tide resets", "treatment": "Two contrasting views of the coastline", "route": "custom"},
  "shots": [
    {"asset_id": "asset-footage-id", "duration_us": 8000000, "source_start_us": 400000, "visual_style": "S03"},
    {"asset_id": "asset-footage-id", "duration_us": 8000000, "source_start_us": 900000, "visual_style": "S04"}
  ]
}
~~~

~~~powershell
& $py -m tools.workflows.music prepare my-song --source 'projects/my-song/creative/recipe.json' --destination internal-test
& $py -m tools.workflows.music storyboard my-song --proposal
& $py -m tools.workflows.music advance my-song --destination internal-test
~~~

Run advance after each human approval recorded with the workspace approve command. A prepares the reviewable storyboard. B starts render, technical QA and packaging. C binds the handoff and moves the project to approved. Quick, Balanced and Creative Pro share this execution path. Quick can request combined A/B on an exact proposal, Balanced uses separate review steps by default, and Creative Pro supports an expanded reference and treatment brief. Optional recipe fields include extra audio tracks, reviewed_beats_us for M04 and target_lufs. Validate suggested beats by listening. Rights, format, duration and frame rounding still apply.

For a scene revision, use the existing workspace revise command with impact storyboard and its scene ID, edit the revised timeline, and review Gate B again. Unchanged shots reuse checksum-verified renders. Final encoding assembles the revised output. Resume via advance. To recover project state use workspace resume or rollback with a known checkpoint.

## Template-based, Custom Creative và Hybrid Creative

| Route | Cách dùng |
|---|---|
| Custom Creative | Prepare và advance dựng local bằng FFmpeg cho các hiệu ứng đã kiểm chứng, sau đó xuất MP4, WAV, SRT/ASS và source. |
| Template-based | Codex tìm bằng CapCut MCP. Xác minh mẫu, chi phí, quyền và tỷ lệ trước khi áp dụng. Khi apply chưa được kiểm chứng, mở mẫu bằng nút của CapCut và thay media trong ứng dụng. Xuất bản local để Studio kiểm tra file. |
| Hybrid Creative | Dựng phần custom trước rồi nhập MP4, WAV và SRT vào CapCut. Giữ source và timeline Studio riêng. Nếu cộng tác bằng snapshot, đọc bản mới nhất, chỉ sửa operation có bằng chứng và đọc lại kết quả sau khi lưu. |

Use route-handoff with a JSON description containing finishing or a selected template with cost, rights and evidence fields. It writes a local handoff plan. For templates and hybrid finishing, native editable layers stay in CapCut. The Studio MP4 represents the composited video.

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

Nguồn phải nằm trong project. Hỗ trợ SRT, VTT, LRC và ASS cơ bản. Dùng --excerpt-start-us để chuyển mốc bài đầy đủ sang đoạn chọn, và --translation để thêm track bản dịch. SRT/VTT có quyền được ưu tiên trước ASR. Khi cần ASR, chạy action asr và chọn --language vi hoặc en trong Python của dự án. Karaoke cần timing từng từ có xác nhận và khớp chữ.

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
