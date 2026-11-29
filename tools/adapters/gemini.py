"""Bounded Gemini REST adapter. No SDK, retries, billing or implicit uploads."""
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import time
import urllib.error
import urllib.request
from tools.common import ROOT, atomic_json, canonical, digest, read_json, relative, settings, utc
from tools.validators.contracts import validate

def load_key():
    for name in ('GEMINI_API_KEY','GOOGLE_API_KEY'):
        if os.environ.get(name):
            return os.environ[name]
    for filename in ('.env.local','env.local'):
        path=ROOT/filename
        if not path.exists(): continue
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            match=re.match(r'^\s*(?:export\s+)?(?:GEMINI_API_KEY|GOOGLE_API_KEY)\s*=\s*(.*?)\s*$',line)
            if match:
                value=match[1]
                if len(value)>1 and value[0]==value[-1] and value[0] in "\"'": value=value[1:-1]
                else: value=re.split(r'\s+#',value,maxsplit=1)[0].strip()
                if value: return value
    raise ValueError('Gemini key unavailable')

class QuotaGuard:
    """Single-writer persistent reservation. Daily UTC window is conservative.

    Local caps are user-configured safety caps, NOT claimed provider quotas.
    Reservation precedes I/O so failed calls count too. A lock blocks concurrency.
    """
    def __init__(self,path,limits=None,clock=time.time):
        self.path=Path(path)
        self.limits=limits or settings()['gemini']
        self.clock=clock

    def reserve(self, token_bound):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        lock=self.path.with_suffix('.lock')
        try: handle=lock.open('x')
        except FileExistsError: return False,'quota-guard-busy'
        try:
            now=self.clock()
            state=read_json(self.path) if self.path.exists() else {'calls':[],'cooldown_until':0}
            calls=[c for c in state['calls'] if now-c['at']<86400]
            minute=[c for c in calls if now-c['at']<60]
            if now<state['cooldown_until']: return False,'cooldown'
            if len(calls)>=self.limits['rpd']: return False,'local-rpd'
            if len(minute)>=self.limits['rpm']: return False,'local-rpm'
            if sum(c['reserved_tokens'] for c in minute)+token_bound>self.limits['tpm']: return False,'local-tpm'
            calls.append({'at':now,'reserved_tokens':token_bound})
            atomic_json(self.path,{'calls':calls,'cooldown_until':state['cooldown_until']})
            return True,'reserved'
        finally:
            handle.close()
            lock.unlink()

    def cooldown(self, seconds=60):
        # Used only by the single request owner immediately after reserve.
        state=read_json(self.path)
        state['cooldown_until']=self.clock()+min(max(float(seconds),60),3600)
        atomic_json(self.path,state)

def transport(model,payload,key,timeout):
    url='https://generativelanguage.googleapis.com/v1beta/models/'+model+':generateContent'
    req=urllib.request.Request(url,data=json.dumps(payload).encode(),
        headers={'Content-Type':'application/json','x-goog-api-key':key})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response:
            return response.status,json.loads(response.read()),{}
    except urllib.error.HTTPError as exc:
        # Do not persist raw provider errors, which may contain request metadata.
        return exc.code,{}, {'retry_after':exc.headers.get('Retry-After','60')}

def analyze_video(project,source,*,upload_allowed=False,free_confirmed=False,
                  requester=transport,limits=None,quota_path=None):
    config=limits or settings()['gemini']
    model=config['model']
    if not re.fullmatch(r'[a-zA-Z0-9._-]+',model): raise ValueError('Invalid model ID')
    media=relative(project.root,source)
    if media.suffix.lower()!='.mp4' or media.stat().st_size>5*1024*1024:
        raise ValueError('P3 probe accepts MP4 <=5 MiB only')
    prompt='Quan sát video này. Trả JSON với visible_text (mảng chuỗi), motion (chuỗi), audio (chuỗi), uncertainties (mảng chuỗi). Không suy đoán codec hoặc fps.'
    cache_key=hashlib.sha256(canonical({'hash':digest(media),'model':model,'prompt':prompt,
        'adapter':digest(Path(__file__)),'max_output':config['max_output_tokens']}).encode()).hexdigest()
    cache=relative(project.root,f'cache/gemini/{cache_key}.json')
    if cache.exists():
        from jsonschema.exceptions import ValidationError
        try:
            record=validate('summary',read_json(cache))
            raw=relative(project.root,record['raw_result'])
            seal=cache.with_suffix('.sha256')
            intact=(seal.is_file() and seal.read_text().strip()==digest(cache) and
                record['cache_key']==cache_key and record['input_sha256']==digest(media) and
                record['model']==model and record['status']=='ok' and
                raw.is_file() and read_json(raw)==record['findings'])
            if intact:
                atomic_json(project.root/'analysis/summary.json',record)
                return record,True
        except (OSError,ValueError,KeyError,TypeError,ValidationError):
            pass
    fallback={'source':'local-fallback','reason':'upload-or-free-tier-not-confirmed',
              'note':'No media interpretation by Gemini in this result.'}
    status='fallback'
    if upload_allowed and free_confirmed:
        guard=QuotaGuard(quota_path or ROOT/'artifacts/batch01/gemini-quota.json',config)
        # Conservative reservation, not a token measurement for multimodal inputs.
        reserved=8000+config['max_output_tokens']
        key=load_key() if requester is transport else 'simulation-no-key'
        allowed,reason=guard.reserve(reserved)
        fallback['reason']=reason
        if allowed:
            payload={'contents':[{'parts':[{'text':prompt},{'inline_data':{
                'mime_type':'video/mp4','data':base64.b64encode(media.read_bytes()).decode()}}]}],
                'generationConfig':{'responseMimeType':'application/json','maxOutputTokens':config['max_output_tokens'],
                    'temperature':0,'responseSchema':{'type':'OBJECT','properties':{
                        'visible_text':{'type':'ARRAY','items':{'type':'STRING'}},'motion':{'type':'STRING'},
                        'audio':{'type':'STRING'},'uncertainties':{'type':'ARRAY','items':{'type':'STRING'}}},
                        'required':['visible_text','motion','audio','uncertainties']}}}
            try:
                http,body,headers=requester(model,payload,key,config['timeout_seconds'])
                fallback={'source':'gemini-rest','http_status':http,'reason':'http-'+str(http)}
                if http==429:
                    try: retry=float(headers.get('retry_after','60'))
                    except (ValueError,TypeError): retry=60
                    guard.cooldown(retry)
                elif http==200:
                    candidates=body.get('candidates') or []
                    parts=candidates[0].get('content',{}).get('parts',[]) if candidates else []
                    parsed=json.loads(''.join(p.get('text','') for p in parts if not p.get('thought')))
                    if set(parsed)!={'visible_text','motion','audio','uncertainties'} or not all(
                        isinstance(parsed[k],str) for k in ('motion','audio')) or not all(
                        isinstance(parsed[k],list) and all(isinstance(x,str) for x in parsed[k]) for k in ('visible_text','uncertainties')):
                        raise ValueError('Malformed Gemini JSON')
                    fallback={'source':'gemini-rest','http_status':200,'observations':parsed,
                        'usage_metadata':body.get('usageMetadata'), 'model_version':body.get('modelVersion')}
                    status='ok'
            except (OSError,urllib.error.URLError,ValueError,IndexError,KeyError,TypeError) as exc:
                fallback={'source':'local-fallback','reason':type(exc).__name__}
    raw=f'analysis/raw/gemini-{cache_key}.json'
    # Replace any accidental echo of the API key; never log request/base64.
    text=json.dumps(fallback,ensure_ascii=False)
    if 'key' in locals(): text=text.replace(key,'[REDACTED]')
    safe=json.loads(re.sub(r'AIza[A-Za-z0-9_-]{20,}','[REDACTED]',text))
    atomic_json(relative(project.root,raw),safe)
    record={'schema_version':'1.0','input_sha256':digest(media),'analysis_type':'gemini-reference',
        'tool':'gemini-rest','tool_version':'1.0','model':model,'created_at':utc(),'status':status,
        'findings':safe,'uncertainty':['AI observations require human review; quota/billing not verified by API key.'],
        'raw_result':raw,'cache_key':cache_key}
    validate('summary',record)
    if status=='ok':
        atomic_json(cache,record)
        cache.with_suffix('.sha256').write_text(digest(cache),encoding='ascii')
    atomic_json(project.root/'analysis/summary.json',record)
    return record,False
