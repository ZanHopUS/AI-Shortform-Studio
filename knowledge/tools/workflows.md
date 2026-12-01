# Ma trận phối hợp

Trạng thái phía dưới nói về đường hiện có, không tự cấp phép upload, render hay phê duyệt.

| Bước | Music | Chess (định hướng, chưa triển khai) | Knowledge |
|---|---|---|---|
| Input & quyền | File audio/video + quyền bản ghi/lời/nền tảng riêng; FFprobe/hash | PGN/FEN/ngữ cảnh do người dùng cấp; quyền nguồn | Source/claims và media được cấp quyền; FFprobe/hash |
| Phân tích | Librosa/SciPy beat + ASR tùy chọn; timing nghe/sửa tay | Ứng viên python-chess hợp lệ nước đi/PGN; Stockfish UCI khi được duyệt và kiểm chứng, không dùng LLM làm trọng tài luật | FFprobe, hard-cut/keyframes, faster-whisper; Gemini proxy nếu được phép |
| Sáng tạo/gate | Music brief, lyrics theo dòng/word đã xác minh; A/B thật | Dùng timeline và creative chung; code Chess chưa có | Creative brief, hooks, storyboard, A/B thật |
| Hình/motion | FFmpeg native phù hợp, hoặc HyperFrames sau khi hồi phục | Dữ liệu bàn cờ → SVG/HTML/GSAP → HyperFrames khi hoạt động, FFmpeg fallback phù hợp; chỉ đề xuất | HyperFrames composition khi hoạt động; FFmpeg fallback phù hợp |
| Audio/caption | FFmpeg mix + ASS/SRT, quyền lyric; không bịa timing | Audio cấp quyền + captions | TTS có phép hoặc WAV; FFmpeg duck + SRT |
| QA/bàn giao | FFprobe/full decode + nghe/xem + checksum; Gate C | Kiểm chứng nước đi, thời gian, nghe/xem + Gate C | Coverage narration, ffprobe/full decode, checksum + Gate C |
| CapCut | Manual handoff MP4/WAV/SRT/source | Tương tự | Tương tự; cloud editing BLOCKED |

Các workflow chỉ là gợi ý phối hợp. Không gọi Gemini nếu không cần; giữ cache theo input/options/version và kiểm checksum; không dùng audio/video trái phạm vi cấp quyền. Không upscale âm thầm, không cài model hay phụ thuộc mới trong audit.
