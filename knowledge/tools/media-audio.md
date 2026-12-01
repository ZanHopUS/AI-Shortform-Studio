# Media, audio, speech và lyrics

| Thành phần | Trạng thái / I/O | Chưa tận dụng và giới hạn |
|---|---|---|
| FFprobe + `tools.adapters.media` | VERIFIED lịch sử metadata/hash, I-frame, hard cut; JSON → summary | Scene score chỉ đề xuất hard cut, không semantic; trích keyframes không bằng phân cảnh hoặc OCR. |
| SciPy/NumPy | 2.2.6 / 1.18.1, RMS onset peaks trong `media.beats`; synthetic có bằng chứng | Peak onset không đảm bảo beat; DSP local, RAM tỷ lệ thời lượng, không quota. |
| Librosa | 0.11.0 tại `.tools/music-deps`; audio→onsets/beat/BPM/RMS/spectrum/cache, Music MVP test thực | [beat_track](https://librosa.org/doc/0.11.0/generated/librosa.beat.beat_track.html) còn tempogram, onset envelope, feature extraction; chưa benchmark theo bài đa thể loại. 172,27 BPM chỉ estimate; 11-click fixture precision 11/13, recall 11/11 ±100ms. Code ISC; long audio hiện đọc waveform và STFT vào RAM. |
| faster-whisper/CTranslate2 | 1.2.1/4.9.1; local CPU int8; audio→segments, word timestamps | [Upstream](https://github.com/SYSTRAN/faster-whisper) có VAD, batching và word timestamps; adapter hiện ép VI, beam 3, VAD off, 2 CPU threads. 3s speech VI WER 0,1; không chứng minh giọng hát/word timestamp. Model converted local provenance chưa xác minh. Code MIT, weights và dữ liệu có quyền riêng. |
| WhisperX | Được phép cài nếu cần; NOT INSTALLED/NOT TESTED. [Upstream](https://github.com/m-bain/whisperX) mô tả forced alignment/VAD | Không giả định VI singing accuracy; model alignment/VAD có license và resource riêng, cần fixture ground truth và benchmark. |
| Demucs / Audio Separator | Được phép cân nhắc, NOT INSTALLED/NOT TESTED. [Demucs](https://github.com/facebookresearch/demucs), [Audio Separator](https://github.com/nomadkaraoke/python-audio-separator) | Stems vocal/accompaniment là khả năng upstream, model license riêng, CPU/RAM đáng kể, output có artifact; Demucs upstream archived. Không cài hoặc dùng cho tới khi cần và kiểm chứng. |
| Lyrics | `tools.workflows.music.lyrics`: SRT/LRC/ASS/TXT, split/merge/offset; ASS karaoke khi có word timings được xác minh | Người dùng phải duyệt nội dung/quyền lyrics độc lập bản ghi âm; SRT tự động không là ground truth. Chưa có benchmark alignment hát. |
| Audio mix | FFmpeg PCM/WAV + duck, loudness, stems trong `tools.adapters.audio` và `tools.workflows.music.mix` | Nên tái dùng một nguồn authority theo workflow; nghe kiểm tra clipping, cắt âm và tài nguyên. |
| TTS | Gemini TTS một lần đã thành công lịch sử sau B, có lỗi ranh giới được sửa local; supplied WAV cũng hỗ trợ | Voice, model, quota thay đổi; không gọi lại khi cache hợp lệ hoặc thiếu quyền. Local Kokoro là option của CLI, chưa cài/test. |

Source code và license phần mềm không cấp quyền sử dụng bài hát, bản ghi, lời hay tiếng nói. Công cụ heavy chỉ chạy một việc một lúc; dữ liệu local riêng tư không upload tự động.
