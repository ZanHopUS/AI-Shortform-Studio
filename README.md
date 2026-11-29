# AI Short-form Video Studio

Workspace cá nhân trên Windows để sản xuất video dọc tiếng Việt, do Codex điều phối. Ưu tiên xử lý cục bộ, tận dụng công cụ đã cài và không bật dịch vụ trả phí.

**Trạng thái: P1 — Environment & Integration, chờ nghiệm thu.** Video tổng hợp 6 giây đã render và qua QA cục bộ; Gemini đã trả JSON hợp lệ từ văn bản. HyperFrames chưa được cài/kiểm thử, FFprobe đang lỗi và CapCut chưa được thử import/export. Chưa triển khai P2 trở đi.

## Bắt đầu

1. Đọc [quy tắc làm việc](AGENTS.md), [hướng dẫn P1](docs/START_CODEX.md) và [roadmap](docs/ROADMAP.md).
2. Xem [báo cáo P1](docs/P1_REPORT.md) để biết kết quả, giới hạn và điều kiện nghiệm thu.
3. Dùng [hướng dẫn phát triển](docs/DEVELOPMENT.md) để chạy kiểm tra; chỉ làm việc và push trên `dev`.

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

`.env.local` và `artifacts/` chỉ tồn tại cục bộ, không được push. Các thư mục dành cho P2–P8 chưa được tạo.

## Kết quả đã đo

| Hạng mục | Kết quả P1 |
|---|---|
| Video fallback | 6 giây, 1080×1920, 30 fps, H.264/AAC 48 kHz |
| Nội dung | Chữ tiếng Việt, marker quay, thanh tiến trình và tone tổng hợp |
| Render | Khoảng 5.44 giây; RAM đỉnh lấy mẫu khoảng 261 MiB |
| QA | 180 frame; decode A/V đạt; ảnh trích xuất đã được xem |
| Gemini | `gemini-3.5-flash-lite`, HTTP 200, JSON đúng, 128 token |

Các số liệu thuộc lần chạy ngày 29/11/2026, không phải cam kết hiệu năng hoặc quota hiện tại. Xem [bằng chứng tóm tắt](docs/evidence/p1-summary.json) và [giới hạn chi tiết](docs/P1_REPORT.md).

Không tự upload media, publish, bật billing hoặc triển khai giai đoạn tiếp theo khi chưa được cho phép.
