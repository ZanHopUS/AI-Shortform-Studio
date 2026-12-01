# Studio core, skills và dependencies

## Skills tích hợp

`video-studio` điều phối gates/checkpoints; `creative-director` brief/hooks/storyboard; `reference-analyzer` metadata/cache/proxy; `video-production` composition/audio/handoff; `quality-review` QA + human C; `knowledge-manager` analytics/usage có provenance; `music-production` quyền/timeline/lyrics. Nguồn: `.agents/skills/<name>/SKILL.md`. Skills là hướng dẫn, không chứng minh chức năng đã chạy. Hai skill `hyperframes` và `hyperframes-cli` là official; 9 CapCut skills ở [render-and-edit](render-and-edit.md). Không kiểm toán hàng nghìn skill cá nhân ngoài phạm vi workspace/phê duyệt.

## Core và thư viện đã pin

| Nhóm | Phiên bản quan sát | Vai trò / lưu ý |
|---|---|---|
| Python/Node/Chrome | Python 3.12.6, Node 24.14.1, Chrome path cấu hình | Runtime local; Chrome capture HyperFrames BLOCKED. GSAP vendor theo HyperFrames; license của asset/font xem riêng. |
| Pillow, psutil, imageio-ffmpeg | 11.3.0, 7.2.2, 0.6.0 | Ảnh, theo dõi process, FFmpeg wrapper; metadata license lần lượt MIT-CMU/BSD-3/BSD-2. [imageio upstream](https://github.com/imageio/imageio-ffmpeg). Binary FFmpeg có license riêng. |
| jsonschema | 4.25.1 | Validate schemas project/timeline; [upstream](https://github.com/python-jsonschema/jsonschema), MIT. `format` không được assert mặc định; validator dự án đã truyền `FormatChecker()`, kiểm test từng định dạng khi cần. |
| NumPy, SciPy | 2.2.6, 1.18.1 | DSP/ndarray, BSD và license thư viện binary bundled cần rà trước phân phối. |
| faster-whisper, CTranslate2, PyAV, ONNX Runtime | 1.2.1, 4.9.1, 19.0.2, 1.32.0 | Speech/runtime, license code MIT/MIT/BSD-3/MIT; local model weights có provenance riêng. PyAV adapter file-open từng không tương thích; hiện decode qua FFmpeg PCM. |
| Librosa stack | librosa 0.11.0, numba 0.61.2, llvmlite 0.44.0, audioread 3.0.1, soundfile 0.13.1, soxr 0.5.0.post1, lazy_loader 0.4, pooch 1.8.2 | Đọc từ `requirements-music.txt`; thư viện bổ trợ/import lazy. Chưa xác minh từng backend/third-party binary license; pooch có khả năng tải, không tự tải model. |

`tools.scripts.workspace`: project/approval/checkpoint; `tools.validators` schema/timeline/media/narration; `tools.scripts.creative/production/scene_render/mvp_export/mvp_records`: creative/render/receipt/usage; `tools.adapters` và `tools.workflows.music`: xem hai registry kia. Handoff checksum, validation và cache là lớp điều phối có giá trị; không biến thành framework mới. Chỉ unit/integration trong báo cáo gốc là bằng chứng, không suy ra mọi nhánh đã hoạt động.

## Được phép cân nhắc nhưng chưa dùng

WhisperX, Demucs, Audio Separator được phép cài miễn phí trong môi trường riêng nếu phù hợp; chưa cài/benchmark. `whisper-cpp`, Kokoro, MusicGen, Docker từng là tùy chọn doctor, không được coi là sẵn sàng hoặc tự động tải. Python-chess/Stockfish chỉ là ứng viên Chess để so sánh, **chưa được phê duyệt/cài trong audit**; [python-chess](https://github.com/niklasf/python-chess), [Stockfish](https://github.com/official-stockfish/Stockfish), đều cần rà license và giới hạn tài nguyên trước khi đề xuất triển khai.
