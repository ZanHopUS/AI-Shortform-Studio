"""Validate saved P1 evidence without rendering again or contacting a service."""
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[2]
folder = Path(sys.argv[1]) if len(sys.argv)>1 else sorted((root/'artifacts/p1').glob('sample-*'))[-1]
info = (folder/'media-info.log').read_text(encoding='utf-8')
signal = (folder/'signal.log').read_text(encoding='utf-8')
result = json.loads((folder/'result.json').read_text(encoding='utf-8'))
checks = {
    'metadata_profile': all(s in info for s in ['00:00:06.00','h264 (High)','yuv420p','1080x1920','30 fps','aac (LC)','48000 Hz']),
    '180_frames_decoded': bool(re.search(r'frame=\s*180', signal)),
    'full_decode_no_errors': not (folder/'decode.log').read_text(encoding='utf-8').strip(),
    'no_black_interval_flagged': 'black_start:' not in signal,
    'no_silence_interval_flagged': 'silence_start:' not in signal,
    'audio_peak_below_zero_db': bool(re.search(r'max_volume: -[\d.]+ dB', signal)),
    'changing_decoded_frames': min(result['decoded_frames_mean_absolute_difference']) > .05,
}
(folder/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps(checks))
assert all(checks.values()), checks
