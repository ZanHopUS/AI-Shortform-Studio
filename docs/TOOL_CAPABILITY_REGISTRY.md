# Tool Capability Registry

## CapCut 0.3.3 — 2026-12-01

Phạm vi: kiểm tra kết nối, tài liệu và điều kiện cho draft; chưa chạy audit tổng thể. PASS chỉ áp dụng cho phép kiểm tra được nêu. Không upload, tạo hay sửa cloud draft; không chỉnh project Music.

| Capability | Trạng thái | Bằng chứng / giới hạn |
|---|---|---|
| Cấu hình plugin | PASS | Manifest CapCut 0.3.3 trỏ tới `.mcp.json`, một server `capcut_creation` endpoint `https://www.capcut.com/api/external_mcp`, xác thực mixed OAuth; manifest khai báo Read, Write, Interactive là capability của plugin, không chứng minh grant tài khoản. |
| Kết nối tài khoản | PASS | `capcut_get_profile(OSName=windows)` trả profile thành công. Không ghi ID hoặc credential. |
| Danh sách quyền OAuth / Edit | NOT VERIFIED | Schema profile chỉ trả ID/tên, không liệt kê scopes; chưa thử ghi draft. Không thể suy ra Edit từ profile hoặc manifest. |
| Discovery 30 MCP tools | PASS | Snapshot schema tại [evidence](evidence/capcut-mcp-schemas-2026-12-01.md); discovery không chứng minh tool chạy được hay miễn phí. |
| 9 skills | PASS | 9 `SKILL.md` thuộc plugin 0.3.3, danh sách dưới đây. |
| Built-in browser / Browser Use | BLOCKED | Trong chat này không có `mcp__codex_app__open_in_codex`, Browser skill hoặc Computer Use tool được công bố; không tìm thấy plugin Browser trong cache plugin được kiểm tra. CLI báo các feature flags true, nhưng đó không chứng minh host đã cấp browser hay quyền điều khiển trong session. Người dùng chưa thấy biểu tượng browser. Nguyên nhân gốc chưa xác định. |
| Cloud draft create/read/edit/save/reopen | BLOCKED | Skill chính thức yêu cầu built-in browser trước khi bắt đầu cloud collaboration. Chưa gọi tạo session hoặc snapshot; chưa chứng minh giá zero. |
| Sửa thủ công Web rồi Codex tiếp tục | NOT VERIFIED | Tài liệu mô tả kiểm tra version ngay trước sửa, đọc lại nếu stale, ưu tiên bản Web khi conflict, sau đó lưu theo baseline mới. Chưa thực nghiệm. |
| CapCut Desktop mở/sửa draft | NOT VERIFIED | Chưa xác minh Computer Use hoặc đường đồng bộ giữa Web cloud và Desktop; không suy ra từ STDraft API. |
| Search asset | PREVIOUSLY VERIFIED | MH01 đã tìm nhạc thực, không chứng minh quyền hay giá asset. Không phát lại truy vấn trong lượt audit. |
| Chi phí | NOT VERIFIED | Không có báo giá miễn phí xác thực cho tạo/lưu draft, chưa thực hiện thao tác có thể tốn phí. |

### Skill và workflow

Đã đọc `capcut-stdraft-builder`, `capcut-upload`, `generate-media`, `mcp-auth`, `motion-video`, `presentation-slides`, `search-templates`, `video-editing`, `web-collaborative-editing`. Đường cài: `<user-home>/.codex/plugins/cache/CapCut/CapCut/0.3.3/skills/<name>/SKILL.md`.

`web-collaborative-editing/SKILL.md` ghi: “Before starting, check that this environment has a built-in browser. If that capability is unavailable, report the limitation before creating a session or editing a cloud draft.” Cloud editing hỗ trợ Codex desktop hoặc ChatGPT desktop Work mode; ChatGPT Web/mobile không hỗ trợ hậu kỳ cloud qua workflow này. `video-editing` cho phép tìm material/nhận diện caption độc lập với browser, nhưng áp dụng/lưu draft vẫn cần browser. Builder chạy local trong bộ nhớ và xác thực draft; kết quả local không chứng minh cloud save, không là workflow lưu cloud không cần browser.

Skill template nêu `mcp__codex_app__open_in_codex` với `target.type=browser`, hoặc `cua.createBrowserTab("iab", ...)` nếu chỉ có Computer Use. Hai lựa chọn không được host công bố trong phiên này. `node_repl` có mặt nhưng không tự chứng minh có Browser plugin/backend. Không cài plugin, sửa OAuth hoặc dùng browser ngoài để vượt điều kiện.

### Phục hồi và kiểm thử tiếp theo

**Cập nhật từ ảnh người dùng:** Settings → Browser báo thiếu `.codex/.tmp/bundled-marketplaces/openai-bundled/.agents/plugins/marketplace.json`. File runtime không tồn tại; file cùng tên có trong gói ứng dụng. Người dùng thử Retry và mở lại, lỗi còn. Log hiện tại báo `plugin_marketplace_folder_write_failed`, `folderWritePhase=copy_plugins`, `errorCode=UNKNOWN`. File manifest plugin Browser trong gói có thuộc tính `Encrypted`; thử `Copy-Item` một file vào workspace thất bại với `The specified file could not be encrypted`. Điều này xác nhận một lỗi sao chép file mã hóa có thể tái hiện; chưa chứng minh nguyên nhân gốc chính xác hoặc cách sửa sẽ thành công. [Báo cáo trên kho Codex](https://github.com/openai/codex/issues/25220) có triệu chứng tương tự. Không tự sửa thư mục runtime, mã hóa hệ thống hoặc cấu hình plugin; khuyến nghị thử Repair ứng dụng qua Windows Settings và kiểm tra lại.

1. Trong Codex kiểm tra Settings → Browser / plugin Browser và bật Browser Use theo giao diện nếu sẵn có. Trên workspace do tổ chức quản lý, admin có thể cần cho phép cả in-app browser và Browser Use; khả năng phụ thuộc môi trường và chính sách. Không yêu cầu bật full CDP cho workflow thông thường.
2. Sau khi host thực sự cung cấp browser và tool/skill tương ứng, xác minh có thể mở tab tích hợp; kiểm tra tài liệu/giá thao tác draft bằng chứng cụ thể trước khi tạo session. Không giả định cloud upload/save miễn phí khi chưa có bằng chứng.
3. Nếu đáp ứng điều kiện miễn phí, tạo draft độc lập với media tổng hợp, lưu/đọc lại và kiểm tra Edit. Mở đúng URL do provider trả về, để người dùng thay đổi một thành phần và lưu; kiểm tra version ngay trước vòng sửa, đọc snapshot mới, áp dụng sửa khác, lưu và xác minh cả hai thay đổi.
4. Kiểm tra CapCut Desktop riêng trên bản thử, chỉ sau khi có phương thức chính thức và quyền Computer Use phù hợp; không sửa draft JSON nội bộ.

Nguồn chính thức: [OpenAI: Browser/Computer Use](https://developers.openai.com/training/walkthroughs/using-your-computer-and-browser); [OpenAI: quản lý quyền browser](https://help.openai.com/en/articles/20001510-manage-browser-and-computer-use-in-your-enterprise-workspace); các skill CapCut nêu trên. Các nguồn không khẳng định nguyên nhân cấu hình cụ thể của máy này.
