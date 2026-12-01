# Music MVP — sử dụng local

Chạy các lệnh từ thư mục dự án bằng Python của workspace. Xem `python -m tools.workflows.music --help` và help của từng lệnh để biết tham số thực tế. Khởi tạo project Music, khai báo nguồn và quyền theo nền tảng, chuẩn bị brief để người dùng duyệt Gate A; tạo timeline, lyrics và storyboard rồi xin Gate B. Kiểm tra lyric tự động bằng tai; timing từng từ phải có căn chỉnh được xác minh trước khi bật karaoke.

Sau Gate B, render tuần tự bằng route FFmpeg phù hợp, chạy QA và tạo package MP4/WAV/SRT/ASS/source; báo rõ profile nguồn và output. Chỉ ghi Gate C sau khi người dùng xem, nghe và duyệt đúng bản. Thay đổi nội dung hoặc file bàn giao cần kiểm tra và phê duyệt lại theo phạm vi ảnh hưởng. Không tự upload hoặc publish.

Các bản ví dụ và source nằm trong thư mục output của `projects/music-pt01` và `projects/music-pt02`; chúng chứa media được cấp quyền cá nhân, không đưa vào Git. PT01 là 720×1280 gốc, PT02 là 1080×1920. Timing mẫu theo dòng, không phải karaoke từng từ. Xem [báo cáo](MUSIC_MVP_REPORT.md) để biết giới hạn và kết quả kiểm thử.
