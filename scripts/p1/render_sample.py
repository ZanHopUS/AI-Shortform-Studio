"""Render/validate a synthetic 6s P1 fallback using installed Pillow + FFmpeg.
No network, installation, TTS or third-party media. Existing runs are preserved.
"""
from pathlib import Path
import array
import hashlib
import json
import math
import subprocess
import threading
import time
import wave
from datetime import datetime, timezone
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
import imageio_ffmpeg
import psutil

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/p1' / datetime.now(timezone.utc).strftime('sample-%Y%m%dT%H%M%S%fZ')
OUT.mkdir(parents=True, exist_ok=False)
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, SECONDS = 1080, 1920, 30, 6
font_path = Path('C:/Windows/Fonts/arial.ttf')
bold_path = Path('C:/Windows/Fonts/arialbd.ttf')
fonts = {s: ImageFont.truetype(str(bold_path), s) for s in [28,36,46,64,90]}

def centered(draw, text, y, size, fill):
    box = draw.textbbox((0,0), text, font=fonts[size])
    x = (W - (box[2]-box[0])) / 2
    assert x > 70, (text, box)
    draw.text((x,y), text, font=fonts[size], fill=fill)

def frame(t):
    im = Image.new('RGB',(W,H),(12,20,38))
    d = ImageDraw.Draw(im)
    for y in range(160,1740,120):
        d.line((70,y,1010,y), fill=(22,34,55), width=2)
    centered(d,'P1 / KIỂM THỬ CỤC BỘ',230,36,'#67e8c8')
    centered(d,'Ý tưởng nhỏ',365,90,'white')
    centered(d,'Chuyển động lớn',480,90,'white')
    # Deterministic orbit and a growing bar: every frame is explicitly seekable.
    cx, cy = 540, 930
    radius = 190
    d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline='#25475d',width=7)
    angle = t * math.tau / 3 - math.pi/2
    x,y = cx + radius*math.cos(angle), cy + radius*math.sin(angle)
    d.line((cx,cy,x,y),fill='#67e8c8',width=10)
    d.ellipse((x-27,y-27,x+27,y+27),fill='#67e8c8')
    d.rounded_rectangle((cx-110,cy-80,cx+110,cy+80),radius=35,fill='#16384b')
    centered(d,f'{min(100,round(t/SECONDS*100)):02d}%',cy-48,64,'white')
    d.rounded_rectangle((110,1250,970,1268),radius=9,fill='#25475d')
    if t > 0:
        d.rounded_rectangle((110,1250,110+860*t/SECONDS,1268),radius=9,fill='#67e8c8')
    centered(d,'Tiếng Việt • Đủ dấu • Rõ chữ',1370,46,'white')
    centered(d,'Ă Â Ê Ô Ơ Ư Đ / ă â ê ô ơ ư đ',1450,36,'#a9bdd0')
    centered(d,'1080 × 1920  /  30 fps  /  6 giây',1580,28,'#a9bdd0')
    return im

# Quiet original test tones, with fade at both ends; no licensed audio needed.
audio = OUT / 'tone.wav'
samples = array.array('h')
for i in range(48000*SECONDS):
    t = i/48000
    env = min(1,t/.15,(SECONDS-t)/.25)
    samples.append(round(32767*.10*env*math.sin(math.tau*(440 if t<3 else 660)*t)))
with wave.open(str(audio),'wb') as w:
    w.setparams((1,2,48000,0,'NONE','not compressed'))
    w.writeframes(samples.tobytes())
video = OUT / 'p1-vertical-vi.mp4'
cmd = [FF,'-hide_banner','-nostdin','-n','-f','rawvideo','-pix_fmt','rgb24',
       '-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(audio),
       '-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast',
       '-crf','20','-pix_fmt','yuv420p','-threads','2','-c:a','aac','-b:a','128k',
       '-ar','48000','-t',str(SECONDS),'-movflags','+faststart',str(video)]
start = time.perf_counter()
proc = psutil.Process()
initial_cpu = proc.cpu_times()
stop = threading.Event()
metrics = {'peak_tree_rss_bytes_sampled':0, 'peak_system_used_bytes_sampled':0,
           'minimum_system_available_bytes_sampled':psutil.virtual_memory().available,
           'encoder_cpu_seconds_observed':0, 'sampling_seconds':.1}
def monitor():
    while not stop.is_set():
        rss=proc.memory_info().rss
        cpu=0
        for p in proc.children(recursive=True):
            try:
                rss+=p.memory_info().rss
                c=p.cpu_times(); cpu+=c.user+c.system
            except psutil.Error:
                pass
        vm=psutil.virtual_memory()
        metrics['peak_tree_rss_bytes_sampled']=max(metrics['peak_tree_rss_bytes_sampled'],rss)
        metrics['encoder_cpu_seconds_observed']=max(metrics['encoder_cpu_seconds_observed'],cpu)
        metrics['peak_system_used_bytes_sampled']=max(metrics['peak_system_used_bytes_sampled'],vm.used)
        metrics['minimum_system_available_bytes_sampled']=min(metrics['minimum_system_available_bytes_sampled'],vm.available)
        stop.wait(.1)
thread=threading.Thread(target=monitor,daemon=True); thread.start()
with (OUT/'render.log').open('w',encoding='utf-8') as log:
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log)
    try:
        for i in range(FPS*SECONDS):
            p.stdin.write(frame(i/FPS).tobytes())
    finally:
        p.stdin.close()
    rc=p.wait()
stop.set(); thread.join()
metrics['render_wall_seconds']=time.perf_counter()-start
final_cpu=proc.cpu_times()
metrics['python_cpu_seconds']=final_cpu.user+final_cpu.system-initial_cpu.user-initial_cpu.system
metrics['cpu_percent_one_core_equivalent_approx']=100*(metrics['python_cpu_seconds']+metrics['encoder_cpu_seconds_observed'])/metrics['render_wall_seconds']
assert rc==0, f'Encoder failed: {rc}; see render.log'

commands={'render':cmd}
def qa(name,args):
    commands[name]=[FF]+args
    r=subprocess.run(commands[name],capture_output=True,text=True,errors='replace',timeout=120)
    (OUT/f'{name}.log').write_text(r.stdout+r.stderr,encoding='utf-8')
    assert r.returncode==0, (name,r.returncode)
    return r.stdout+r.stderr
qa('decode',['-hide_banner','-nostdin','-v','error','-xerror','-i',str(video),'-map','0:v','-map','0:a','-f','null','-'])
qa('media-info',['-hide_banner','-nostdin','-i',str(video),'-map','0:v','-c','copy','-f','null','-'])
qa('signal',['-hide_banner','-nostdin','-i',str(video),'-vf','blackdetect=d=0.1:pix_th=0.02',
             '-af','silencedetect=n=-50dB:d=0.2,volumedetect','-f','null','-'])
frames=[]
for j,t in enumerate([0.5,2,3.5,5.5]):
    dest=OUT/f'frame-{j+1}.png'
    qa(f'extract-{j+1}',['-hide_banner','-nostdin','-n','-ss',str(t),'-i',str(video),'-frames:v','1',str(dest)])
    with Image.open(dest) as im:
        assert im.size==(W,H)
        frames.append(im.copy())
sheet=Image.new('RGB',(1080,530),'#0c1426')
sd=ImageDraw.Draw(sheet)
for j,im in enumerate(frames):
    im.thumbnail((270,480)); sheet.paste(im,(j*270,35))
    sd.text((j*270+12,8),f't = {[0.5,2,3.5,5.5][j]}s',font=fonts[28],fill='white')
sheet.save(OUT/'contact-sheet.jpg',quality=92)
motion=[sum(ImageStat.Stat(ImageChops.difference(frames[i],frames[i+1])).mean)/3 for i in range(3)]
assert min(motion)>0.05, motion
(OUT/'captions.srt').write_text('1\n00:00:00,000 --> 00:00:03,000\nÝ tưởng nhỏ — Chuyển động lớn\n\n2\n00:00:03,000 --> 00:00:06,000\nTiếng Việt • Đủ dấu • Rõ chữ\n',encoding='utf-8')
result={'route':'Pillow frames + installed FFmpeg (HyperFrames NOT executed)',
        'output':str(video.relative_to(ROOT)), 'render_exit_code':rc,
        'expected':{'width':W,'height':H,'fps':FPS,'seconds':SECONDS,'frames':FPS*SECONDS},
        'metrics':metrics,'decoded_frames_mean_absolute_difference':motion,
        'full_av_decode':'PASS','ffprobe':'BLOCKED; see environment.json',
        'visual_review':'PENDING; inspect decoded contact sheet',
        'audio_review':'synthetic tone; listening NOT TESTED',
        'font':str(font_path),'bold_font_sha256':hashlib.sha256(bold_path.read_bytes()).hexdigest(),
        'video_sha256':hashlib.sha256(video.read_bytes()).hexdigest(),
        'bytes':video.stat().st_size,'commands':commands}
(OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(OUT),'metrics':metrics,'motion':motion},ensure_ascii=False))
