"""Portable paths and atomic JSON; no optional media imports."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def utc():
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')

def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))

def relative(root, value):
    """Reject absolute Windows/POSIX paths, traversal and symlink escapes."""
    root = Path(root).resolve()
    value = str(value)
    parts = value.replace('\\', '/').split('/')
    if not value or any(p in ('', '..', '.') for p in parts) or PureWindowsPath(value).drive or Path(value).is_absolute():
        raise ValueError('Expected a portable relative path')
    candidate = root.joinpath(*parts).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError('Path escapes root')
    return candidate

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(prefix='.write-', dir=path.parent)
    try:
        with os.fdopen(handle, 'w', encoding='utf-8', newline='\n') as stream:
            stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def settings():
    data = read_json(ROOT / 'config/studio.json')
    local = ROOT / 'config/local.json'
    if local.exists():
        override = read_json(local)
        data.update({k: v for k, v in override.items() if k != 'gemini'})
        data['gemini'].update(override.get('gemini', {}))
    return data

def executable(name):
    path = relative(ROOT, settings()[name])
    if not path.is_file():
        raise FileNotFoundError(f'{name} unavailable; run P1-R setup')
    return str(path)
