"""Structured FFprobe export gate plus full decode and sampled frame motion."""
from fractions import Fraction
import math
from pathlib import Path
from tools.adapters import media

def validate_media(path, *, width=1080,height=1920,fps='30/1',seconds=6,min_foreground_fraction=None):
    info=media.metadata(path)
    video=next(s for s in info['streams'] if s['codec_type']=='video')
    audio=next((s for s in info['streams'] if s['codec_type']=='audio'),None)
    expected_frames=round(seconds*float(Fraction(fps)))
    checks={'dimensions':video['width']==width and video['height']==height,
        'fps':Fraction(video['avg_frame_rate'])==Fraction(fps),
        'duration':abs(float(info['format']['duration'])-seconds)<=.05,
        'frame_count':int(video['nb_read_frames'])==expected_frames,
        'video_codec':video['codec_name']=='h264','pixel_format':video['pix_fmt']=='yuv420p',
        'audio_profile':bool(audio and audio['codec_name']=='aac' and int(audio['sample_rate'])==48000)}
    media.command('ffmpeg',['-nostdin','-v','error','-xerror','-i',path,'-map','0:v','-map','0:a','-f','null','-'])
    checks['full_decode']=True
    import numpy as np
    pcm,rate=media.pcm(path)
    peak=float(np.max(np.abs(pcm))) if len(pcm) else 0
    checks['audio_non_silent']=peak>.001
    checks['audio_not_clipped']=peak<1
    thumbnails=[]
    # For the explicit motion-graphics coverage gate, sample six interval
    # midpoints instead of landing on scene entrances (e.g. t=12 for 6x4s).
    times=[seconds*(i+.5)/6 for i in range(6)] if min_foreground_fraction is not None else [.5,seconds/2,seconds-.5]
    for t in times:
        raw=media.command('ffmpeg',['-nostdin','-v','error','-ss',t,'-i',path,'-frames:v','1','-vf','scale=108:192',
            '-pix_fmt','rgb24','-f','rawvideo','pipe:1'],binary=True)
        thumbnails.append(np.frombuffer(raw,dtype=np.uint8).reshape(192,108,3))
    differences=[float(np.abs(a.astype(float)-b).mean()) for a,b in zip(thumbnails,thumbnails[1:])]
    checks['motion_sampled']=min(differences)>.05
    checks['no_black_sampled']=all(float(frame.mean())>3 for frame in thumbnails)
    foreground=[]
    if min_foreground_fraction is not None:
        for frame in thumbnails:
            pixels=frame.reshape(-1,3)
            # Dominant rounded color approximates the flat motion-graphic backdrop.
            colors,counts=np.unique((pixels//8)*8,axis=0,return_counts=True)
            background=colors[counts.argmax()].astype(float)
            foreground.append(float((np.max(np.abs(pixels.astype(float)-background),axis=1)>24).mean()))
        checks['visual_content_coverage']=min(foreground)>=min_foreground_fraction
    return {'passed':all(checks.values()),'checks':checks,'metadata':info,
        'sample_times_seconds':times,'sampled_frame_mae':differences,'sampled_foreground_fraction':foreground,'audio_peak_dbfs':20*math.log10(peak) if peak else None,
        'limitations':['Sampled black/motion checks do not inspect every frame.','Audio listening and human visual approval still required.']}
