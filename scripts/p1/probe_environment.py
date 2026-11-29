"""P1 read-only capability probe. Never reads or prints credential values."""
import importlib.metadata as md
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import psutil
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/p1'
OUT.mkdir(parents=True, exist_ok=True)

def run(args):
    try:
        p = subprocess.run(args, capture_output=True, text=True, errors='replace', timeout=30)
        return {'command': args, 'exit_code': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {'command': args, 'error': str(e)}

# Desktop sandbox redirects LOCALAPPDATA for child processes. Inspect the real
# user's existing tool folders explicitly, while retaining the effective path.
local = Path.home() / 'AppData/Local'
python_dir = Path(sys.executable).parent
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
ffprobe = python_dir / 'Lib/site-packages/panda3d_tools/ffprobe.exe'
data = {
    'observed_at': __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),
    'effective_localappdata': os.environ['LOCALAPPDATA'], 'inspected_localappdata': str(local),
    'os': platform.platform(), 'cpu': platform.processor(), 'logical_cpus': psutil.cpu_count(),
    'physical_cpus': psutil.cpu_count(logical=False), 'ram': psutil.virtual_memory()._asdict(),
    'disk': psutil.disk_usage(str(ROOT))._asdict(),
    'tools': {n: shutil.which(n) for n in ['node','npm','npx','python','ffmpeg','ffprobe','hyperframes','capcut']},
    'packages': {n: md.version(n) for n in ['Pillow','psutil','imageio-ffmpeg']},
    'api_key_present': {n: bool(os.environ.get(n)) for n in ['GEMINI_API_KEY','GOOGLE_API_KEY']},
    'capcut': [], 'commands': [],
}
for exe in (local / 'CapCut/Apps').glob('*/CapCut.exe'):
    data['capcut'].append(str(exe))
for args in [[shutil.which('node'), '--version'], [sys.executable, '--version'],
             [ffmpeg, '-version'], [str(ffprobe), '-version'],
             [shutil.which('ffmpeg'), '-version'], [shutil.which('ffprobe'), '-version']]:
    data['commands'].append(run(args))
data['hyperframes_checks'] = {
    'workspace_node_modules': (ROOT / 'node_modules/hyperframes/package.json').exists(),
    'global_package': (Path(os.environ['APPDATA']) / 'npm/node_modules/hyperframes/package.json').exists(),
    'cached_packages': [str(p) for p in (local / 'npm-cache/_npx').glob('*/node_modules/hyperframes/package.json')],
    'skills': [str(p) for base in ['.agents/skills','.codex/skills']
               for p in (Path.home() / base).glob('*hyperframes*')],
}
(OUT / 'environment.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'evidence': str(OUT / 'environment.json'), 'ffmpeg': ffmpeg,
                  'ffprobe_usable': data['commands'][3].get('exit_code') == 0,
                  'api_key_present': data['api_key_present']}, ensure_ascii=False))
