"""Six-second cuts/clicks fixture with exact ground truth, no external assets."""
import math
import struct
import wave
from tools.common import ROOT,atomic_json
from tools.adapters.media import command

def create():
    dest=ROOT/'artifacts/batch01/fixtures'
    dest.mkdir(parents=True,exist_ok=True)
    audio=dest/'clicks.wav'
    expected=[i*.5 for i in range(1,12)]
    if not audio.exists():
        with wave.open(str(audio),'wb') as out:
            out.setparams((1,2,48000,0,'NONE','not compressed'))
            samples=[]
            for i in range(6*48000):
                t=i/48000
                offset=t%0.5
                value=.6*math.sin(2*math.pi*1000*t)*max(0,1-offset/.035) if t>=.5 else 0
                samples.append(round(value*32767))
            out.writeframes(struct.pack('<'+'h'*len(samples),*samples))
    video=dest/'cuts-clicks.mp4'
    if not video.exists():
        command('ffmpeg',['-nostdin','-n','-f','lavfi','-i','color=c=red:s=270x480:r=30:d=2',
            '-f','lavfi','-i','color=c=blue:s=270x480:r=30:d=2',
            '-f','lavfi','-i','color=c=white:s=270x480:r=30:d=2','-i',audio,
            '-filter_complex','[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]',
            '-map','[v]','-map','3:a','-c:v','libx264','-g','30','-pix_fmt','yuv420p',
            '-c:a','aac','-ar','48000','-t','6',video])
    atomic_json(dest/'ground-truth.json',{'cuts_seconds':[2,4],'clicks_seconds':expected,
        'audio_origin':'synthetic original PCM clicks, no third-party assets'})
    print(video)

if __name__=='__main__':create()
