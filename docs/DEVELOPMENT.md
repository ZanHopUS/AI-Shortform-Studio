# Phát triển và kiểm thử P1

> Tài liệu nền P1. Với code hiện tại, dùng [BATCH_01_USAGE.md](BATCH_01_USAGE.md); validator đã chuyển sang FFprobe JSON, mặc định kiểm tra mẫu HyperFrames Batch 1.

## Phạm vi và môi trường

Chỉ bảo trì nguồn và bằng chứng P1. Các giai đoạn sau trong [ROADMAP.md](ROADMAP.md) cần nghiệm thu riêng.

Chạy PowerShell tại root workspace. Lần kiểm thử dùng Windows 11, Python 3.12.6 và các phiên bản ghi trong [requirements-p1.txt](../requirements-p1.txt). Tận dụng gói có sẵn; không tự cài dependency khi chưa được phép.

`render_sample.py` dùng Arial trên Windows và FFmpeg đi kèm gói `imageio-ffmpeg`. Probe phát hiện đường dẫn trên máy hiện tại; đây chưa phải bộ cài portable hoặc adapter đa nền tảng.

```powershell
python --version
python -c "import PIL, psutil, imageio_ffmpeg; print(PIL.__version__, psutil.__version__, imageio_ffmpeg.__version__)"
python scripts/p1/probe_environment.py
```

## Video và QA cục bộ

```powershell
python scripts/p1/render_sample.py
python scripts/p1/validate_evidence.py
```

Mỗi render tạo thư mục timestamp mới trong `artifacts/p1/`, gồm MP4, WAV, SRT, ảnh decode, contact sheet, lệnh, log và số đo. Checker mặc định chọn sample mới nhất; có thể truyền thư mục cụ thể:

```powershell
python scripts/p1/validate_evidence.py artifacts/p1/sample-20261129T041612115062Z
```

Xem contact sheet, phát video và nghe audio trước nghiệm thu. Checker xác minh các thuộc tính kỹ thuật đã lưu; không thay thế đánh giá người dùng, FFprobe hoặc preview nền tảng.

## Gemini — kiểm thử tùy chọn

Sao chép `.env.example` sang `.env.local` nếu file local chưa tồn tại, rồi điền khóa trên máy. Có thể dùng biến `GEMINI_API_KEY` hoặc `GOOGLE_API_KEY`; biến tiến trình được ưu tiên. Không in nội dung file khóa hoặc đưa khóa vào Git/chat.

```powershell
python scripts/p1/probe_gemini.py
```

Lệnh trên chỉ liệt kê model. Sau khi đối chiếu Free Tier, billing và quota của đúng project, có thể gửi một mô tả tổng hợp để thử JSON:

```powershell
python scripts/p1/probe_gemini.py --model gemini-3.5-flash-lite
```

Model này đã được thử ngày 29/11/2026; tính khả dụng có thể thay đổi. Không tự nâng tier/đổi model trả phí. Probe không upload media, không retry tự động; gặp lỗi/quota thì đọc bằng chứng đã lọc khóa trong `artifacts/p1/` và dừng. File kết quả probe ghi snapshot mới nhất, nên sao lưu snapshot nếu cần so sánh. Phân tích video cần cho phép upload riêng.

## Git: chỉ dùng dev

Remote: `https://github.com/ZanHopUS/AI-Shortform-Studio.git`.

```powershell
git branch --show-current
git fetch origin
git status --short
git diff --check
git diff --cached --stat
```

Chỉ commit khi nhánh hiện tại là `dev`. Stage các file nguồn/tài liệu cụ thể và xem diff trước khi commit; không stage `.env.local`, media hoặc log. Khi được yêu cầu push:

```powershell
git push origin dev:dev
```

Không force-push, merge hoặc push sang `main`/`master`. Nếu remote đã có thay đổi, fetch và kiểm tra lịch sử trước khi tiếp tục. Người dùng đã cho phép commit/push nhánh `dev` cho lần tổ chức repository này; các lần sau tuân theo yêu cầu của phiên làm việc.

## Xác minh sau khi tổ chức repository

Ngày 29/11/2026: kiểm tra cú pháp bốn script, liên kết Markdown và tính nhất quán của evidence summary đều đạt. Đã render lại từ đường dẫn `scripts/p1/render_sample.py` vào `artifacts/p1/sample-20261129T043252224640Z/`; thời gian render khoảng 7.307 giây, cả bảy kiểm tra bằng chứng đều đạt. Lần này không gọi lại Gemini, không thay đổi kết quả benchmark gốc của P1 và không triển khai P2.
