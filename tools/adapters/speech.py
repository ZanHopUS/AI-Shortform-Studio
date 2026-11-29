"""Replaceable supplied-audio / Gemini Free Tier TTS, explicit consent only."""
import base64
import hashlib
import json
from pathlib import Path
import shutil
import wave
from tools.common import ROOT, atomic_json, canonical, digest, read_json, relative, settings, utc
from tools.adapters.gemini import QuotaGuard, load_key, transport

def supplied(project, source, permission):
    if not permission.strip():raise ValueError('Audio permission/provenance required')
    project.require_approval('B')
    origin=relative(project.root,source)
    dest=relative(project.root,'production/audio/supplied-'+digest(origin)[:12]+origin.suffix)
    if not dest.exists():shutil.copyfile(origin,dest)
    atomic_json(dest.with_suffix('.rights.json'),{'origin':source,'permission':permission,'sha256':digest(dest)})
    atomic_json(project.root/'production/audio/voice-input.json',{'path':dest.relative_to(project.root).as_posix(),'sha256':digest(dest),'origin':'supplied licensed audio','permission':permission})
    return dest

def synthesize(project, *, authorized=False, requester=transport):
    project.require_approval('B')
    if not authorized:raise ValueError('TTS request requires explicit user authorization')
    story=read_json(project.root/'creative/storyboard.json')
    text=' '.join(s['narration'] for s in story['scenes'])
    model='gemini-2.5-flash-preview-tts'
    fingerprint=hashlib.sha256(canonical({'text':text,'model':model,'voice':'Kore'}).encode()).hexdigest()
    folder=project.root/'production/audio'
    audio=folder/f'voice-{fingerprint[:12]}.wav'
    evidence=audio.with_suffix('.json')
    if audio.exists() and evidence.exists() and read_json(evidence).get('sha256')==digest(audio):
        atomic_json(folder/'voice-input.json',{'path':audio.relative_to(project.root).as_posix(),'sha256':digest(audio),'origin':'authorized Gemini TTS','permission':'explicit user TTS consent'})
        return audio,True
    attempt=folder/'tts-attempt.json'
    if attempt.exists():raise ValueError('One authorized TTS attempt already used; no automatic retry')
    config=settings()['gemini']
    guard=QuotaGuard(ROOT/'artifacts/batch01/gemini-quota.json',config)
    allowed,reason=guard.reserve(len(text.encode())+2048)
    if not allowed:raise ValueError('Local quota guard: '+reason)
    atomic_json(attempt,{'at':utc(),'model':model,'input_sha256':fingerprint,'authorized_attempt':1})
    payload={'contents':[{'parts':[{'text':'Đọc rõ ràng bằng tiếng Việt, giọng thân thiện, nhịp nhanh vừa phải, khoảng 24 giây. Chỉ đọc nguyên văn nội dung sau, không thêm lời: '+text}]}],
        'generationConfig':{'responseModalities':['AUDIO'],'maxOutputTokens':2048,
            'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':'Kore'}}}}}
    key=load_key() if requester is transport else 'test-no-secret'
    try:
        code,body,headers=requester(model,payload,key,90)
        if code==429:guard.cooldown()
        if code!=200:
            atomic_json(evidence,{'http_status':code,'model':model,'retry':False})
            raise ValueError('TTS returned HTTP '+str(code))
        parts=(body.get('candidates') or [{}])[0].get('content',{}).get('parts',[])
        inline=next(p.get('inlineData',p.get('inline_data')) for p in parts if 'inlineData' in p or 'inline_data' in p)
        pcm=base64.b64decode(inline['data'],validate=True)
        mime=inline.get('mimeType',inline.get('mime_type',''))
        if 'audio/' not in mime or len(pcm)%2:raise ValueError('Unexpected TTS audio encoding')
        rate=24000
        import re
        match=re.search(r'rate=(\d+)',mime)
        if match:rate=int(match[1])
        with wave.open(str(audio),'wb') as out:
            out.setparams((1,2,rate,0,'NONE','not compressed'));out.writeframes(pcm)
        atomic_json(evidence,{'http_status':code,'model':model,'model_version':body.get('modelVersion'),
            'usage_metadata':body.get('usageMetadata'),'sha256':digest(audio),'rate':rate,
            'duration_seconds':len(pcm)/2/rate,'provenance':'Gemini synthetic voice, original approved script; user-authorized Free Tier request',
            'input_sha256':fingerprint,'retry':False})
        atomic_json(folder/'voice-input.json',{'path':audio.relative_to(project.root).as_posix(),'sha256':digest(audio),'origin':'authorized Gemini TTS','permission':'explicit user TTS consent'})
        return audio,False
    except (OSError,StopIteration,KeyError,TypeError) as exc:
        raise ValueError('TTS unavailable: '+type(exc).__name__) from None
