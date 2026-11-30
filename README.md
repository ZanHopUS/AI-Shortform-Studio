# AI Short-form Video Studio

Workspace cá nhân trên Windows để sản xuất video dọc tiếng Việt, do Codex điều phối. Ưu tiên xử lý cục bộ, tận dụng công cụ đã cài và không bật dịch vụ trả phí.

**Trạng thái: Batch 1 — P1-R + P2 + P3, chờ nghiệm thu.** HyperFrames đã render video tiếng Việt thật, FFprobe hoạt động, Gemini multimodal đã thử với quyền upload và xác nhận Free Tier. Workspace/contracts, checkpoint/versioning, media adapters/cache/quota guard đã triển khai; regression **13/13 tests**. CapCut vẫn manual; ASR/OCR cần người kiểm tra. Chưa triển khai P4 trở đi.

## Bắt đầu

1. Đọc [quy tắc làm việc](AGENTS.md), [hướng dẫn P1](docs/START_CODEX.md) và [roadmap](docs/ROADMAP.md).
2. Xem [báo cáo Batch 1](docs/BATCH_01_REPORT.md) và [evidence](docs/evidence/batch01-summary.json) để biết kết quả và giới hạn.
3. Dùng [hướng dẫn Batch 1](docs/BATCH_01_USAGE.md) để chạy kiểm tra; chỉ làm việc và push trên `dev` khi được yêu cầu.

## Cấu trúc repository

```text
.
├── AGENTS.md                  # Quy tắc dành cho Codex
├── README.md                  # Tổng quan và điểm bắt đầu
├── .env.example               # Mẫu cấu hình, không có khóa
├── requirements-p1.txt        # Phiên bản gói đã dùng, không tự cài
├── docs/
│   ├── README.md              # Mục lục tài liệu
│   ├── MASTER_SPEC.md         # Đặc tả sản phẩm
│   ├── ROADMAP.md             # Các giai đoạn và gate nghiệm thu
│   ├── CONTRACTS.md           # Hợp đồng dự kiến cho P2
│   ├── START_CODEX.md         # Hướng dẫn triển khai P1
│   ├── DEVELOPMENT.md         # Chạy kiểm tra và quy trình dev
│   ├── P1_REPORT.md           # Kết quả thực tế
│   ├── P1_HANDOFF.md          # Bàn giao CapCut/Gemini thủ công
│   └── evidence/
│       └── p1-summary.json    # Bằng chứng tóm tắt được lưu trong Git
└── scripts/p1/
    ├── probe_environment.py
    ├── render_sample.py
    ├── validate_evidence.py
    └── probe_gemini.py
```

Ngoài nguồn P1 ở trên, Batch 1 bổ sung `config/`, `schemas/`, `tools/{scripts,adapters,validators}/`, `tests/`, `examples/hyperframes-p1/` và nền `library/`, `knowledge/`. `requirements-batch01.txt` ghi phiên bản đã thử; `skills-lock.json` ghi Skills chính thức. Đặc tả C01 Music & Emotion đã được duyệt và tình trạng triển khai nằm tại [docs/music](docs/music/MUSIC_MASTER_SPEC.md); không suy ra milestone đã nghiệm thu từ việc duyệt thiết kế.

`.env.local`, `.tools/`, `.agents/skills/`, `projects/`, media, cache và `artifacts/` chỉ giữ cục bộ, không được push. Chỉ evidence đã lọc thông tin nhạy cảm được đưa vào `docs/evidence/`.

## Baseline P1 (lịch sử)

| Hạng mục | Kết quả P1 |
|---|---|
| Video fallback | 6 giây, 1080×1920, 30 fps, H.264/AAC 48 kHz |
| Nội dung | Chữ tiếng Việt, marker quay, thanh tiến trình và tone tổng hợp |
| Render | Khoảng 5.44 giây; RAM đỉnh lấy mẫu khoảng 261 MiB |
| QA | 180 frame; decode A/V đạt; ảnh trích xuất đã được xem |
| Gemini | `gemini-3.5-flash-lite`, HTTP 200, JSON đúng, 128 token |

Các số liệu thuộc lần chạy ngày 29/11/2026, không phải cam kết hiệu năng hoặc quota hiện tại. Xem [bằng chứng tóm tắt](docs/evidence/p1-summary.json) và [giới hạn chi tiết](docs/P1_REPORT.md).

Không tự upload media, publish, bật billing hoặc triển khai giai đoạn tiếp theo khi chưa được cho phép.
