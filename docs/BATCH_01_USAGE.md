# Batch 1 — Cách chạy

Chạy tại root workspace bằng PowerShell. Trạng thái nghiệm thu và giới hạn: [BATCH_01_REPORT.md](BATCH_01_REPORT.md). Cấu hình đường dẫn tương đối ở `config/studio.json`; override riêng máy đặt tại `config/local.json` (ignore). Không thay PATH hệ thống. Optional dependency không có thì adapter báo lỗi, không tự cài/tải.

## Công cụ đã cài trong phiên này

Phiên bản và nguồn ở `config/dependencies.json`, `requirements-batch01.txt`, `skills-lock.json`. Lệnh cài dưới đây chỉ dành khi cần dựng lại và đã được phép cài; không chạy lại mỗi phase:

```powershell
npm install --prefix .tools/hyperframes --save-exact hyperframes@0.9.106 --no-audit --no-fund
npx --yes skills@1.5.13 add https://github.com/heygen-com/hyperframes/tree/v0.9.106 --skill hyperframes --skill hyperframes-cli --agent codex --copy --yes
npm install --prefix .tools/media --save-exact @ffprobe-installer/win32-x64@5.1.0 --no-audit --no-fund
python -m venv --system-site-packages .tools/python-env
.tools/python-env/Scripts/python.exe -m pip install -r requirements-batch01.txt
```

Copy FFprobe từ `.tools/media/node_modules/@ffprobe-installer/win32-x64/ffprobe.exe` vào `.tools/ffmpeg/bin/ffprobe.exe`; copy FFmpeg sẵn có do `imageio_ffmpeg.get_ffmpeg_exe()` trả về vào cùng thư mục. Không thay wrapper Panda3D trên PATH. Binary hiện dùng đã có hash trong evidence. FFprobe package cũ nhưng các thao tác cần dùng đã thử thực tế, không khẳng định tương đương bản FFmpeg mới nhất.

Whisper model đã tải vào `.tools/models/whisper-base` từ `Systran/faster-whisper-base`, với config/model/tokenizer/vocabulary. Chạy ASR chỉ dùng local_files_only; không tải ngầm. Có thể phục hồi đúng model bằng các hash trong evidence hoặc tải lại khi được phép; thay model làm mất cache hit như thiết kế.

## Project và checkpoint

```powershell
python -m tools.scripts.workspace init ten-du-an-moi
python -m tools.scripts.workspace checkpoint ten-du-an-moi --value truoc-sua
python -m tools.scripts.workspace resume ten-du-an-moi
python -m tools.scripts.workspace rollback ten-du-an-moi --value cp-ID-THUC-TE
python -m tools.scripts.workspace transition ten-du-an-moi --value ANALYZING
```

`init` không ghi đè project có sẵn. `rollback` cần checkpoint ID thật được lệnh checkpoint trả về. Không có CLI tự approve; API `Project.approve(gate, actor)` chỉ dành orchestrator ghi nhận approval người dùng đã cấp. `Project.save_scene(...)` tạo source version mới; `reserve_export()` chỉ giữ tên output mới, không đánh dấu render hoặc approval. Mỗi lượt thay đổi nên kết thúc bằng checkpoint. Dùng single writer; không sửa đồng thời nhiều process.

## Phân tích và cache

Đặt media được phép sử dụng trong `projects/<id>/input/`; adapter nhận đường dẫn tương đối trong project:

```powershell
python -m tools.scripts.media_analysis batch01-a input/sample.mp4 metadata
python -m tools.scripts.media_analysis batch01-a input/sample.mp4 reference
python -m tools.scripts.media_analysis batch01-a input/cuts-clicks.mp4 keyframes
python -m tools.scripts.media_analysis batch01-a input/cuts-clicks.mp4 scenes
python -m tools.scripts.media_analysis batch01-a input/cuts-clicks.mp4 beats
.tools/python-env/Scripts/python.exe -m tools.scripts.media_analysis batch01-a input/nasa-vietnamese.ogg asr
```

Lặp lại cùng input/options/dependencies dùng cache, không chạy lại phân tích. `analysis/summary.json` là view gần nhất; kết quả từng loại và raw output được giữ trong cache/analysis và analysis/raw. Không xóa cache khi chưa được phép. Thay nội dung hoặc dependency tạo key mới; không ghi đè media gốc.

Gemini **không upload mặc định**. API key nằm `.env.local` hoặc environment, không đưa vào lệnh/URL. Sau khi xác nhận Free Tier không billing và được phép upload đúng media:

```powershell
python -m tools.scripts.media_analysis batch01-a input/sample.mp4 gemini --allow-upload --confirm-free-tier
```

Cap local 1 RPM/12,000 reserved TPM/3 RPD, cooldown khi 429; không retry. File <=5 MiB, chỉ MP4 cho probe này. Không suy ra quota provider từ cap local. API trả fallback hoặc quota bị chặn thì CLI exit 1, giữ lý do; chạy `reference`/`metadata` để dùng đo đạc local hoặc dùng bàn giao manual. Response thành công được cache; có thể đọc lại cache mà không cấp lại quyền upload vì không có request mới. Cache là dữ liệu private của project, không chia sẻ sang project khác.

## HyperFrames

Runtime sample ở `artifacts/batch01/hyperframes/`; source text ở `examples/hyperframes-p1/`. Mẫu dùng GSAP 3.15.0 bundled trong CLI, font Arial có trên Windows và WAV tổng hợp từ P1. Font, vendor code và audio được copy cục bộ, không đưa lên Git; khi dựng lại runtime cần các asset này. Không coi thư mục source thiếu asset là video tự render được ngay.

```powershell
python -m tools.scripts.hyperframes_probe doctor
python -m tools.scripts.hyperframes_probe check
python -m tools.scripts.hyperframes_probe snapshot
python -m tools.scripts.hyperframes_probe preview
python -m tools.scripts.hyperframes_probe render
```

Runner dùng launcher Skills chính thức, pin CLI 0.9.106, Chrome đã cài, FFmpeg/FFprobe từ config, telemetry tắt, 1 worker. Nếu output render đã tồn tại, runner từ chối ghi đè; giữ bằng chứng và chuẩn bị một run directory mới trước khi benchmark lại. Không gọi render lặp lại chỉ để kiểm tra số liệu đã có.

Preview local: `http://127.0.0.1:3002/#project/hyperframes`. Có thể chỉnh composition bằng HyperFrames desktop app theo link do CLI cung cấp; đây là tùy chọn, chưa cài desktop app. Khi kết thúc nghiệm thu, dừng preview bằng launcher:

```powershell
$env:HYPERFRAMES_NO_TELEMETRY='1'
$env:DO_NOT_TRACK='1'
node .agents/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.9.106 preview artifacts/batch01/hyperframes --stop
```

CapCut vẫn bàn giao file thủ công, xem [P1_HANDOFF.md](P1_HANDOFF.md). Không giả định layer/timeline editable từ MP4.
