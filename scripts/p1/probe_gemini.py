"""P1-only Gemini probe: stdlib, no uploads, no retries, key never logged.

List: python scripts/p1/probe_gemini.py
One synthetic JSON request: python scripts/p1/probe_gemini.py --model MODEL_ID
Run generation only after checking the model's documented free-tier availability.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/p1'
OUT.mkdir(parents=True, exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('--model')
args = parser.parse_args()
keys = ('GEMINI_API_KEY', 'GOOGLE_API_KEY')
values = {}
source = None
for filename in ('.env.local', 'env.local'):
    p = ROOT / filename
    if not p.is_file():
        continue
    for line in p.read_text(encoding='utf-8-sig').splitlines():
        m = re.match(r'^\s*(?:export\s+)?([A-Za-z_][A-Za-z_0-9]*)\s*=\s*(.*?)\s*$', line)
        if not m or m[1] not in keys:
            continue
        value = m[2]
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        else:
            value = re.split(r'\s+#', value, maxsplit=1)[0].strip()
        if value:
            values[m[1]] = value
            source = filename
key = next((os.environ[k] for k in keys if os.environ.get(k)), None)
if key:
    source = 'process_environment'
else:
    key = next((values[k] for k in keys if values.get(k)), None)
if not key:
    print(json.dumps({'key_present': False, 'accepted_variable_names': keys}))
    raise SystemExit(2)

if args.model and not re.fullmatch(r'[a-zA-Z0-9._-]+', args.model):
    raise SystemExit('Invalid model ID')
endpoint = 'https://generativelanguage.googleapis.com/v1beta/models'
payload = None
if args.model:
    endpoint += '/' + args.model + ':generateContent'
    payload = {
        'contents': [{'parts': [{'text': 'Trích thông tin từ mô tả tổng hợp sau, không được nhận video: '
            'Mẫu P1 có thời lượng 6 giây, tỉ lệ 9:16, dòng chữ Tiếng Việt rõ dấu. '
            'Trả duration_seconds=6, aspect_ratio=9:16, text=Tiếng Việt rõ dấu và '
            'media_observed=false vì bạn chỉ nhận mô tả văn bản.'}]}],
        'generationConfig': {'temperature': 0, 'maxOutputTokens': 256,
            'responseMimeType': 'application/json',
            'responseSchema': {'type': 'OBJECT', 'properties': {
                'duration_seconds': {'type': 'INTEGER'},
                'aspect_ratio': {'type': 'STRING'}, 'text': {'type': 'STRING'},
                'media_observed': {'type': 'BOOLEAN'}},
                'required': ['duration_seconds','aspect_ratio','text','media_observed']}},
    }
request = urllib.request.Request(endpoint,
    data=json.dumps(payload, ensure_ascii=False).encode('utf-8') if payload else None,
    headers={'x-goog-api-key': key, 'Content-Type': 'application/json'})
start = time.perf_counter()
evidence = {'observed_at': datetime.now(timezone.utc).isoformat(),
    'key_present': True, 'key_source': source, 'model': args.model,
    'method': 'POST' if payload else 'GET', 'endpoint_without_credentials': endpoint,
    'billing_status': 'user-reported Free Tier; not independently observable with API key',
    'media_uploaded': False, 'automatic_retries': 0}
try:
    with urllib.request.urlopen(request, timeout=45) as response:
        evidence['http_status'] = response.status
        body = json.loads(response.read())
    if args.model:
        evidence['response'] = body
        candidates = body.get('candidates') or []
        parts = candidates[0].get('content', {}).get('parts', []) if candidates else []
        output = ''.join(p.get('text','') for p in parts if not p.get('thought'))
        try:
            parsed = json.loads(output)
            evidence['parsed_json'] = parsed
            evidence['synthetic_json_check'] = parsed == {
                'duration_seconds': 6, 'aspect_ratio': '9:16',
                'text': 'Tiếng Việt rõ dấu', 'media_observed': False}
        except (ValueError, TypeError):
            evidence['synthetic_json_check'] = False
    else:
        evidence['models'] = [{'name': m.get('name'),
            'supportedGenerationMethods': m.get('supportedGenerationMethods', [])}
            for m in body.get('models', [])]
        evidence['pagination_remaining'] = bool(body.get('nextPageToken'))
except urllib.error.HTTPError as exc:
    evidence['http_status'] = exc.code
    try:
        evidence['error'] = json.loads(exc.read())
    except (ValueError, OSError):
        evidence['error'] = 'HTTP error; unstructured body omitted'
except (urllib.error.URLError, OSError, TimeoutError) as exc:
    evidence['network_error_type'] = type(exc).__name__
evidence['elapsed_seconds'] = time.perf_counter() - start
serialized = json.dumps(evidence, ensure_ascii=False, indent=2)
for secret in set(values.values()) | {key}:
    serialized = serialized.replace(secret, '[REDACTED]')
serialized = re.sub(r'AIza[A-Za-z0-9_-]{20,}', '[REDACTED]', serialized)
dest = OUT / ('gemini-generate.json' if args.model else 'gemini-models.json')
dest.write_text(serialized, encoding='utf-8')
summary = {k: evidence[k] for k in ['key_present','key_source','model','http_status',
    'synthetic_json_check','network_error_type','elapsed_seconds'] if k in evidence}
if not args.model:
    summary['generation_models'] = [m['name'] for m in evidence.get('models', [])
        if 'generateContent' in m['supportedGenerationMethods']]
summary['evidence'] = str(dest.relative_to(ROOT))
print(json.dumps(summary, ensure_ascii=False))
raise SystemExit(0 if evidence.get('http_status') == 200 and
                 (not args.model or evidence.get('synthetic_json_check') is True) else 1)
