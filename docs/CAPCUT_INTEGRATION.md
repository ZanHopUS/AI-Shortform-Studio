# CapCut chính thức — kiểm tra Batch 2-R

Ngày 29/11/2026. Plugin `CapCut@CapCut` 0.3.3 đã cài và bật; MCP `capcut_creation` streamable HTTP đã đăng ký. Profile thực trả kết quả và tìm font có kết quả: kết nối tài khoản và tool bảo vệ đã hoạt động. Không lưu token, định danh tài khoản hoặc URL media tạm trong repo.

## Capability đã đối chiếu

Phân loại `FREE` chỉ khi kiểm thử thực và điều kiện giá rõ ràng; `PAID` khi provider thông báo yêu cầu trả phí; `NOT SUPPORTED` chỉ khi có bằng chứng rõ; còn lại `NOT VERIFIED`.

| Khả năng | Quan sát thực / phân loại |
|---|---|
| Đăng nhập, profile | Đã gọi profile thành công; **FREE** cho phép kiểm tra profile trong lượt này, không chứng minh mọi thao tác khác miễn phí |
| Tìm font, nhạc, SFX | Các lệnh tìm kiếm trả lần lượt 1 kết quả. **NOT VERIFIED** về quyền dùng/giá từng asset; search thành công không đồng nghĩa được cấp phép dùng |
| Tìm transitions, filter, text effect/template | Mỗi loại tìm được 1 kết quả; **NOT VERIFIED** về giá, giấy phép và áp dụng vào draft |
| Video effect | Search trả 0, không đủ bằng chứng kết luận không hỗ trợ |
| Stock footage | `search_capcut_material` không cung cấp loại stock video; plugin có template search nhưng không chứng minh stock footage có giấy phép. **NOT VERIFIED** |
| Tạo project/editable timeline | Có tool `start_stdraft_session`, snapshot/push và skill builder chính thức. Khả năng tạo/lưu/mở draft thật **NOT VERIFIED** trong phiên này; không sửa draft JSON nội bộ |
| Import media/motion | Có upload credential và skill upload; thao tác lưu cloud draft cần browser tích hợp theo skill. **NOT VERIFIED** import thực tế; MP4 HyperFrames là bản phẳng, không tự suy ra effect/scene editable |
| Caption/transition/effects | Có tool caption submit/query và helper builder chính thức được tài liệu mô tả; áp dụng, preview, chi phí và export thực tế **NOT VERIFIED** |
| TTS tiếng Việt | Không tìm thấy tool TTS CapCut trong catalog hiện tại. **NOT VERIFIED** về khả năng TTS của sản phẩm; không kết luận CapCut Desktop nói chung không hỗ trợ |
| Preview/export | Có tool hiển thị `video_preview` cho video đã có; không tìm thấy tool xuất timeline trực tiếp trong catalog. Cloud editing yêu cầu in-app browser; preview/export thực tế **NOT VERIFIED** |
| AI image/video generation | Tool có luồng estimate/credits/paywall; chưa gọi và chưa có quote cụ thể, không phân loại mọi model là trả phí. Không sử dụng trong task này |

Không có bằng chứng phí cho mỗi phép tìm kiếm đã chạy, nhưng không coi đó là bằng chứng dùng asset/export là miễn phí. Nếu gặp credit quote/paywall, dừng; không xác nhận chi phí.

## Quyền TikTok và YouTube Shorts

[CapCut Materials License Agreement](https://www.capcut.com/clause/material-license-agreement) phân biệt Sounds thông thường và Commercial Sounds. Theo điều khoản được kiểm tra, Commercial Users có thể chia sẻ nội dung dùng Commercial Sounds trên CapCut, TikTok, TikTok for Business; dùng ngoài các nền tảng đó cần quyền riêng từ các chủ sở hữu tương ứng. Không mặc định giấy phép nhạc CapCut bao gồm YouTube Shorts. Sounds thông thường có hạn chế sử dụng thương mại. Quyền thực tế còn phụ thuộc từng asset, khu vực, loại tài khoản và mục đích. Không sử dụng asset tìm thấy cho video nếu chưa xác minh quyền/giá cụ thể; giữ nhạc/SFX tổng hợp đã có.

## Workflow và fallback

Người dùng đã cho phép upload video REST API tổng hợp và lưu draft thử miễn phí. Skill chính thức [video-editing](C:/Users/LENOVO/.codex/plugin-marketplaces/CapCut/codex/skills/video-editing/SKILL.md) yêu cầu kiểm tra in-app browser trước khi mở, áp dụng hoặc lưu cloud draft; host hiện không cung cấp tool browser này. Vì vậy chưa upload, chưa tạo draft rỗng, chưa tiêu phí. Để hoàn tất test cần môi trường Codex có browser tích hợp và khả năng xác nhận thao tác không mất phí; dùng workflow `motion-video`/`capcut-upload`/`web-collaborative-editing` chính thức, không tự sửa draft JSON.

- **HyperFrames-first:** nguồn/timeline authority giữ ở HyperFrames; CapCut import MP4 phẳng chỉ sau quyền upload và kiểm tra browser.
- **CapCut-first:** dùng khi người dùng cung cấp footage, draft/tool và quyền phù hợp; timeline CapCut chỉ là authority sau khi lưu/kiểm tra thực tế.
- **Hybrid:** HyperFrames motion → CapCut hoàn thiện qua workflow chính thức nếu khả dụng; ghi nhận rõ phần nào editable, không hứa round-trip GSAP.
- Fallback: FFmpeg và MP4/WAV/SRT/source handoff cục bộ sau QA; không publish tự động.
