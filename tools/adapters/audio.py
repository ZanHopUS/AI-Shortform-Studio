"""Approved narration alignment, original music/SFX and local sidechain mix."""
import hashlib
import math
import wave
from pathlib import Path
from tools.common import ROOT,atomic_json,canonical,digest,read_json,relative
from tools.adapters import media

def write_wave(path,samples,rate=48000):
    import numpy as np
    with wave.open(str(path),'wb') as out:
        out.setparams((1,2,rate,0,'NONE','not compressed'))
        out.writeframes((np.clip(samples,-.99,.99)*32767).astype('<i2').tobytes())

def speech_boundaries(aligned, source_seconds):
    for a,b in zip(aligned,aligned[1:]):
        if a['end_seconds'] > b['start_seconds']:
            raise ValueError('Overlapping speech segments require human alignment')
    boundaries=[0]+[(a['end_seconds']+b['start_seconds'])/2 for a,b in zip(aligned,aligned[1:])]+[source_seconds]
    for segment in aligned:
        for word in segment.get('words',[]):
            if any(word['start_seconds'] < boundary < word['end_seconds'] for boundary in boundaries[1:-1]):
                raise ValueError('Proposed cut crosses a recognized word')
    return boundaries

def prepare(project):
    project.require_approval('B')
    story=read_json(project.root/'creative/storyboard.json')
    transcript=read_json(project.root/'creative/transcript.json')
    if not transcript['corrected']:raise ValueError('Correct transcript before captions/audio')
    folder=project.root/'production/audio'
    voice_input=read_json(folder/'voice-input.json') if (folder/'voice-input.json').exists() else None
    voice=relative(project.root,voice_input['path']) if voice_input else next(folder.glob('voice-*.wav'))
    if voice_input and voice_input['sha256']!=digest(voice):raise ValueError('Voice input checksum mismatch')
    analysis=read_json(folder/'voice-asr.json')
    if analysis['input_sha256']!=digest(voice):raise ValueError('Voice alignment belongs to another input; analyze active voice first')
    aligned=analysis['findings']['segments']
    scenes=story['scenes']
    if len(aligned)!=len(scenes):raise ValueError('ASR scene alignment needs human timing correction')
    duration=sum(s['duration_frames'] for s in scenes)/story['fps']
    key=hashlib.sha256(canonical({'voice':digest(voice),'script':transcript,'asr':aligned,
        'implementation':digest(Path(__file__)),'ffmpeg':media.versions()['ffmpeg']}).encode()).hexdigest()
    work=folder/('mix-'+key[:12]);work.mkdir(exist_ok=True)
    target=work/'mix.wav';record=work/'mix.json'
    if target.exists() and record.exists() and read_json(record)['sha256']==digest(target):
        atomic_json(folder/'current-mix.json',{'path':target.relative_to(project.root).as_posix(),'sha256':digest(target),'voice_sha256':digest(voice)})
        return target,True
    source_seconds=float(media.metadata(voice)['format']['duration'])
    boundaries=speech_boundaries(aligned,source_seconds)
    import numpy as np
    chunks=[];alignment=[]
    for i,scene in enumerate(scenes):
        seconds=scene['duration_frames']/story['fps']
        start,end=boundaries[i:i+2]
        # Leave a margin for FFmpeg atempo rounding and avoid trimming speech.
        tempo=(end-start)/(seconds*.94)
        if not .5<=tempo<=1.5:raise ValueError('Narration tempo outside accepted bounds; request timing revision')
        path=work/(scene['id']+'.wav')
        # -t is an input option: limiting the stretched output cuts slowed speech.
        if not path.exists():
            media.command('ffmpeg',['-nostdin','-n','-ss',start,'-t',end-start,'-i',voice,
                '-af',f'atempo={tempo}', '-ar','48000','-ac','1',path])
        samples,_=media.pcm(path,48000)
        wanted=round(seconds*48000)
        if len(samples)>wanted:
            raise ValueError('Stretched narration exceeds scene; revise alignment instead of trimming speech')
        chunks.append(np.pad(samples,(0,wanted-len(samples))))
        alignment.append({'scene':scene['id'],'source_start':start,'source_end':end,'tempo':tempo,
            'output_start':scene['start_frame']/story['fps'],'output_duration':seconds})
    timed=work/'voice-timed.wav'
    if not timed.exists():write_wave(timed,np.concatenate(chunks))
    t=np.arange(round(duration*48000))/48000
    bed=.012*(np.sin(2*np.pi*220*t)+.45*np.sin(2*np.pi*330*t))*(.6+.4*np.sin(2*np.pi*.5*t)**2)
    effects=np.zeros_like(t)
    for i,scene in enumerate(scenes):
        dt=t-scene['start_frame']/story['fps']-.15
        mask=(dt>=0)&(dt<.13)
        effects[mask]+=.07*np.sin(2*np.pi*(660+i*70)*dt[mask])*np.exp(-dt[mask]*32)
    music=work/'music-original.wav';sfx=work/'sfx-original.wav'
    if not music.exists():write_wave(music,bed)
    if not sfx.exists():write_wave(sfx,effects)
    chain=f'[1:a][0:a]sidechaincompress=threshold=0.015:ratio=8:attack=10:release=180[duck];[0:a][duck][2:a]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000,apad,atrim=0:{duration}[a]'
    media.command('ffmpeg',['-nostdin','-n','-i',timed,'-i',music,'-i',sfx,
        '-filter_complex',chain,'-map','[a]','-ar','48000','-ac','2',target])
    pcm,_=media.pcm(target,48000)
    atomic_json(record,{'sha256':digest(target),'alignment':alignment,'duration_seconds':duration,
        'peak_dbfs':float(20*np.log10(max(np.max(np.abs(pcm)),1e-12))),
        'mix':'Original synthetic bed and SFX; sidechain duck from voice, loudnorm target -16 LUFS/-1.5 dBTP (not independently certified)',
        'stems':[p.relative_to(project.root).as_posix() for p in [voice,timed,music,sfx]],
        'rights':(voice_input['origin']+'; '+voice_input['permission'] if voice_input else 'Approved original script, user-authorized synthetic TTS')+'; music/SFX original local synthesis',
        'limitations':['ASR scene alignment is approximate; listening required before Gate C.']})
    atomic_json(folder/'current-mix.json',{'path':target.relative_to(project.root).as_posix(),'sha256':digest(target),'voice_sha256':digest(voice)})
    return target,False

def active_mix(project):
    folder=project.root/'production/audio';pointer=folder/'current-mix.json'
    if not pointer.exists():return next(folder.glob('mix-*/mix.wav'))
    record=read_json(pointer);path=relative(project.root,record['path'])
    if digest(path)!=record['sha256']:raise ValueError('Mix checksum mismatch')
    voice=folder/'voice-input.json'
    if voice.exists() and read_json(voice)['sha256']!=record['voice_sha256']:raise ValueError('Mix is stale for active narration')
    return path
