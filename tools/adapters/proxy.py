"""Bounded local proxies for large/long references; no implicit upload."""
import hashlib
from tools.common import atomic_json, canonical, digest, relative, read_json
from tools.adapters import media

def prepare(project, source, start=0, seconds=30):
    origin=relative(project.root,source)
    info=media.metadata(origin)
    duration=float(info['format']['duration'])
    if start<0 or start>=duration or not 0<seconds<=30:raise ValueError('Invalid proxy window')
    end=min(duration,start+seconds)
    key=hashlib.sha256(canonical({'hash':digest(origin),'start':start,'end':end,
        'profile':'360x640/350k/64k','ffmpeg':media.versions()['ffmpeg']}).encode()).hexdigest()
    folder=relative(project.root,'cache/proxy/'+key)
    target=folder/'proxy.mp4';record=folder/'mapping.json'
    if target.exists() and record.exists() and read_json(record)['sha256']==digest(target):return read_json(record),True
    folder.mkdir(parents=True,exist_ok=True)
    if target.exists():
        # Preserve corrupt/old output rather than deleting cache.
        import uuid
        target=folder/('proxy-'+uuid.uuid4().hex[:8]+'.mp4')
    media.command('ffmpeg',['-nostdin','-n','-ss',start,'-i',origin,'-t',end-start,
        '-vf','scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2',
        '-c:v','libx264','-b:v','350k','-maxrate','450k','-bufsize','900k','-pix_fmt','yuv420p',
        '-c:a','aac','-b:a','64k','-ar','48000','-movflags','+faststart',target])
    if target.stat().st_size>5*1024*1024:raise ValueError('Proxy exceeded upload cap; use local keyframes')
    result={'original':source,'original_sha256':digest(origin),'original_duration_seconds':duration,
        'proxy':target.relative_to(project.root).as_posix(),'sha256':digest(target),
        'original_start_seconds':start,'original_end_seconds':end,'proxy_start_seconds':0,
        'coverage':'complete' if start==0 and end==duration else 'partial-window',
        'limitations':['Downscaled/reencoded proxy; typography/audio fidelity reduced; unobserved intervals not analyzed.']}
    atomic_json(record,result)
    return result,False

def analyze_large(project, source, *, windows=None, upload_allowed=False, free_confirmed=False, requester=None):
    from tools.adapters.gemini import analyze_video
    windows=windows or [(0,30)]
    if not 1<=len(windows)<=2:raise ValueError('At most two explicit windows per invocation')
    results=[]
    for start,seconds in windows:
        mapping,hit=prepare(project,source,start,seconds)
        kwargs={'upload_allowed':upload_allowed,'free_confirmed':free_confirmed}
        if requester is not None:kwargs['requester']=requester
        record,cached=analyze_video(project,mapping['proxy'],**kwargs)
        results.append({'mapping':mapping,'proxy_cache_hit':hit,'analysis_cache_hit':cached,'analysis':record})
        if record['status']!='ok':break
    return {'original':source,'windows':results,'automatic_uploads':False,
            'note':'Only explicit consent allows requests; local quota guard can stop remaining windows.'}
