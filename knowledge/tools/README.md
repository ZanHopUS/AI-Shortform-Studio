# Tool Capability Registry

Trạng thái chốt audit ngày 2026-12-01 trên `dev`. Đây là registry theo evidence; tài liệu upstream, tool/schema hay tên capability không tự chứng minh chạy được.

| Nhiệm vụ | Đọc trang |
|---|---|
| Render, motion, CapCut | [render-and-edit.md](render-and-edit.md) |
| Metadata, audio, ASR, lyrics | [media-audio.md](media-audio.md) |
| Gemini, quota, upload | [gemini.md](gemini.md) |
| Studio skills, dependencies | [studio-core.md](studio-core.md) |
| Music / Chess / Knowledge / route selection | [workflows.md](workflows.md) |
| Kết luận tổng thể, blocker, prompt | [FINAL_TOOL_CAPABILITY_REPORT.md](../../docs/FINAL_TOOL_CAPABILITY_REPORT.md) |
| Evidence máy đọc được | [final-tool-capability-2026-12-01.json](../../docs/evidence/final-tool-capability-2026-12-01.json) |
| CapCut schema đầy đủ (30 tools) | [snapshot](../../docs/evidence/capcut-mcp-schemas-2026-12-01.md) |

Taxonomy: **VERIFIED** = operation đã chạy và có output kiểm tra; **PARTIAL** = chỉ một phần input/route đã chạy; **DOCUMENTED** = upstream/schema/skill có mô tả nhưng chưa chạy; **BLOCKED** = có lỗi hoặc prerequisite không khả dụng; **UNKNOWN** = kết quả không xác định; **NOT_SUPPORTED** = không có capability trong surface đã khảo sát; **NOT_TESTED** = chưa thử. Không dùng PASS chung cho một nhóm capability.

## Evidence gốc

- Batch 1–3: `docs/evidence/batch0{1,2,3}-summary.json`
- MH01/Music MVP: `docs/music/evidence/{mh01-summary,music-mvp-summary}.json`
- Tool audit và CapCut: `docs/evidence/{tool-capability-audit-2026-12-01,capcut-expanded-verification-2026-12-01}.json`
- Triển khai Music Song-first, FFmpeg scene cache và provider checks theo tác vụ: [music-master-continuation.json](../../docs/music/evidence/music-master-continuation.json).
- Các report lịch sử giữ nguyên; kết luận mới nhất ở báo cáo Final.
