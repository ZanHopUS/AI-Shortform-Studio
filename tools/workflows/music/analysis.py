"""Lazy, hash-cached local audio estimates; model results are not human labels."""
import hashlib
import os
import sys
from pathlib import Path
from tools.common import ROOT, atomic_json, canonical, digest, read_json, relative
from tools.adapters.media import pcm, versions


def energy_sections(windows):
    """Describe measured energy bands; these are not inferred verse/chorus labels."""
    if not windows:return []
    levels=sorted(float(x['rms']) for x in windows)
    lo=levels[(len(levels)-1)//3];hi=levels[(2*(len(levels)-1))//3];sections=[]
    for item in windows:
        value=float(item['rms']);band='low' if value<lo else 'high' if value>hi else 'medium'
        start=int(item['start_seconds']);end=start+2
        if sections and sections[-1]['band']==band and sections[-1]['end_seconds']==start:sections[-1]['end_seconds']=end
        else:sections.append({'start_seconds':start,'end_seconds':end,'band':band})
    return sections


def suggest_excerpts(payload,duration_seconds=20):
    """Candidates from energy measurements only; no claimed musical/lyric judgment."""
    if duration_seconds<=0 or payload['duration_seconds']<duration_seconds:raise ValueError('Excerpt duration invalid')
    windows=payload['waveform_2s_rms'];count=max(1,round(duration_seconds/2));candidates=[]
    for i in range(0,len(windows)-count+1,count):
        part=windows[i:i+count];start=part[0]['start_seconds']
        if start+duration_seconds<=payload['duration_seconds']:
            candidates.append({'start_seconds':start,'end_seconds':start+duration_seconds,
                               'mean_rms':sum(x['rms'] for x in part)/len(part),
                               'limitation':'Energy-only candidate; listen and verify vocal boundaries before approval.'})
    # Rank all measured windows; chronological truncation hid late climaxes.
    return sorted(candidates, key=lambda item: (-item['mean_rms'], item['start_seconds']))[:3]


def analyze(project, source):
    path=relative(project.root,source)
    deps=ROOT/'.tools/music-deps'
    if not deps.exists():raise RuntimeError('Librosa dependencies unavailable in .tools/music-deps')
    os.environ.setdefault('NUMBA_CACHE_DIR',str(ROOT/'.tools/music-numba-cache'))
    if str(deps) not in sys.path:sys.path.insert(0,str(deps))
    import librosa
    import numpy as np
    inputs={'sha256':digest(path),'librosa':librosa.__version__,'versions':versions(),
            'implementation':digest(Path(__file__)),'sample_rate':22050,'hop_length':512}
    key=hashlib.sha256(canonical(inputs).encode()).hexdigest();cache=project.root/'cache/music-analysis'/f'{key}.json'
    if cache.exists():
        try:
            record=read_json(cache);payload=record.get('payload')
            if (record.get('key')==key and record.get('inputs')==inputs and isinstance(payload,dict) and
                record.get('seal')==hashlib.sha256(canonical(payload).encode()).hexdigest()):return payload,True
        except (OSError,ValueError,TypeError,AttributeError):
            # Damaged entries are misses; atomically rewrite only after fresh analysis.
            pass
    y,sr=pcm(path,22050);hop=512
    onset=librosa.onset.onset_detect(y=y,sr=sr,hop_length=hop,units='time')
    tempo,beats=librosa.beat.beat_track(y=y,sr=sr,hop_length=hop,units='time',trim=False)
    energy=librosa.feature.rms(y=y,hop_length=hop)[0]
    spec=np.abs(librosa.stft(y,n_fft=2048,hop_length=hop));freq=librosa.fft_frequencies(sr=sr,n_fft=2048)
    bass=spec[freq<=200].mean(axis=0)
    windows=[]
    for t in range(0,len(y)//sr,2):
        portion=y[t*sr:min((t+2)*sr,len(y))];windows.append({'start_seconds':t,'rms':float(np.sqrt(np.mean(portion**2)))})
    payload={'input_sha256':inputs['sha256'],'duration_seconds':float(len(y)/sr),'sample_rate':sr,
             'tempo_bpm_estimate':float(np.asarray(tempo).reshape(-1)[0]),'beat_seconds':beats.tolist(),
             'onset_seconds':onset.tolist(),'energy_mean':float(energy.mean()),'bass_mean':float(bass.mean()),
             'waveform_2s_rms':windows,'energy_sections':energy_sections(windows),
             'limitations':['Automatic beat/tempo/onset estimates need manual listening.','No vocal boundaries or lyrics inferred.']}
    atomic_json(cache,{'key':key,'inputs':inputs,'payload':payload,'seal':hashlib.sha256(canonical(payload).encode()).hexdigest()})
    return payload,False


def require_rights(project, asset_id, destination):
    rights=read_json(project.root/'music/music.json')['rights']
    if not any(r['asset_id']==asset_id and r['permission'].strip() and destination in r['destinations'] for r in rights):
        raise ValueError('No verified rights for asset and destination')
