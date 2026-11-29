"""Validate exports with structured FFprobe data and full decode."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.common import atomic_json
from tools.validators.media import validate_media

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',nargs='?',help='MP4 or legacy P1 sample directory')
    args=parser.parse_args()
    if args.path:
        path=Path(args.path)
        if path.is_dir():path=path/'p1-vertical-vi.mp4'
    else:
        path=ROOT/'artifacts/batch01/hyperframes-vi.mp4'
    result=validate_media(path)
    atomic_json(path.parent/'structured-validation.json',result)
    print(json.dumps({'passed':result['passed'],'checks':result['checks']}))
    return 0 if result['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
