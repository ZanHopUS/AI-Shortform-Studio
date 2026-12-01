"""FFmpeg/FFprobe adapters. All heavy numerical/ASR imports are lazy."""
import json
from pathlib import Path
import re
import subprocess
from tools.common import digest, executable

VERSION = '1.0'

def command(name, args, binary=False):
    result = subprocess.run([executable(name),'-hide_banner',*map(str,args)],
        capture_output=True, timeout=180)
    if result.returncode:
        raise RuntimeError(f'{name} exit {result.returncode}: '+result.stderr.decode(errors='replace')[-1200:])
    return result.stdout if binary else result.stdout.decode('utf-8',errors='replace')

def versions():
    return {name:command(name,['-version']).splitlines()[0] for name in ('ffmpeg','ffprobe')}

def metadata(path, *, count_frames=True):
    scan=['-count_frames'] if count_frames else []
    result=json.loads(command('ffprobe',['-v','error',*scan,'-show_streams','-show_format','-of','json',path]))
    result['input_sha256']=digest(path)
    return result

def keyframes(path, output):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    # -n prevents overwriting extracted frames from another run.
    command('ffmpeg',['-nostdin','-n','-i',path,'-vf',"select=eq(pict_type\\,I),scale=270:-2",'-fps_mode','vfr',output/'key-%04d.png'])
    frames=json.loads(command('ffprobe',['-v','error','-select_streams','v:0','-skip_frame','nokey',
        '-show_frames','-show_entries','frame=best_effort_timestamp_time,key_frame','-of','json',path]))
    return {'frames':[{'time_seconds':float(x['best_effort_timestamp_time'])} for x in frames['frames']
                      if 'best_effort_timestamp_time' in x], 'files':[p.name for p in sorted(output.glob('key-*.png'))]}

def scenes(path, threshold=.30):
    """Hard-cut candidates from FFmpeg scene score; no semantic claims."""
    if not 0<threshold<1:
        raise ValueError('Scene threshold must be between zero and one')
    result=subprocess.run([executable('ffmpeg'),'-hide_banner','-nostdin','-i',str(path),
        '-vf',f"scale=160:-2,select=gt(scene\\,{threshold}),showinfo",'-an','-f','null','-'],capture_output=True,timeout=120)
    if result.returncode:
        raise RuntimeError('Scene detection decode failed')
    times=[float(t) for t in re.findall(r'pts_time:([\d.]+)',result.stderr.decode(errors='replace'))]
    duration=float(metadata(path)['format']['duration'])
    cuts=[0.0]+sorted(set(times))+[duration]
    return {'method':'ffmpeg-scene-score','threshold':threshold,'cut_candidates_seconds':times,
            'segments':[{'start_seconds':a,'end_seconds':b} for a,b in zip(cuts,cuts[1:]) if b>a]}

def pcm(path, rate=16000):
    import numpy as np
    data=command('ffmpeg',['-nostdin','-v','error','-i',path,'-vn','-ac','1','-ar',rate,'-f','f32le','pipe:1'],binary=True)
    return np.frombuffer(data,dtype='<f4').copy(),rate

def beats(path):
    import numpy as np
    from scipy.signal import find_peaks
    audio,rate=pcm(path)
    hop=160
    count=len(audio)//hop
    if count<2:
        return {'status':'unavailable','reason':'Audio too short','beat_seconds':[]}
    energy=np.sqrt(np.mean(audio[:count*hop].reshape(count,hop)**2,axis=1))
    onset=np.maximum(0,np.diff(energy,prepend=0))
    peaks,_=find_peaks(onset,height=max(float(onset.max())*.25,.003),distance=20)
    times=peaks*hop/rate
    return {'method':'rms-positive-onset-peaks','beat_seconds':times.tolist(),
        'estimated_bpm':float(60/np.median(np.diff(times))) if len(times)>2 else None,
        'uncertainty':'Onset candidates, not guaranteed musical beats; tested on synthetic clicks.'}

def asr(path, model_path, *, language='vi'):
    from faster_whisper import WhisperModel
    model=WhisperModel(str(model_path),device='cpu',compute_type='int8',cpu_threads=2,
        local_files_only=True)
    # FFmpeg decodes to ndarray, avoiding PyAV version-specific file-open APIs.
    audio,_=pcm(path)
    segments,info=model.transcribe(audio,language=language,beam_size=3,word_timestamps=True,
        vad_filter=False,condition_on_previous_text=False)
    result=[]
    for s in segments:
        result.append({'start_seconds':s.start,'end_seconds':s.end,'text':s.text.strip(),
            'words':[{'start_seconds':w.start,'end_seconds':w.end,'text':w.word.strip(),'probability':w.probability}
                     for w in (s.words or [])]})
    return {'language':info.language,'language_probability':info.language_probability,
            'segments':result,'text':' '.join(s['text'] for s in result)}

def reference(path):
    data=metadata(path)
    video=next((s for s in data['streams'] if s['codec_type']=='video'),None)
    return {'measured':{'duration_seconds':float(data['format']['duration']),
        'width':video.get('width') if video else None,'height':video.get('height') if video else None,
        'fps_rational':video.get('avg_frame_rate') if video else None,'scenes':scenes(path) if video else None},
        'inferred':{},'uncertainty':['No style/semantic inference without authorized Gemini or manual review.']}
