"""Render native independent HyperFrames scenes; assemble only validated parts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import psutil
from tools.common import ROOT,atomic_json,canonical,digest,executable,read_json,relative,settings
from tools.scripts.production import build,caption_groups
from tools.scripts.workspace import Project
from tools.adapters.media import command,metadata,versions

OPTIONS={'width':1080,'height':1920,'fps':30,'workers':1,'quality':'standard',
         'browser_gpu':False,'watchdog_seconds':75,'min_available_bytes':384*1024*1024}

def scene_project(project,index):
    project.require_approval('B')
    info=build(project,'final')
    original=relative(project.root,info['folder'])
    story=read_json(project.root/'creative/storyboard.json');scene=story['scenes'][index]
    transcript=read_json(project.root/'creative/transcript.json')
    start=scene['start_frame']/story['fps'];duration=scene['duration_frames']/story['fps']
    groups=[{**g,'start':max(0,g['start']-start),'end':min(duration,g['end']-start)} for g in caption_groups(transcript,story['fps']) if g['end']>start and g['start']<start+duration]
    folder=project.root/'production/independent-scenes'/scene['id'];(folder/'compositions').mkdir(parents=True,exist_ok=True);(folder/'assets').mkdir(exist_ok=True)
    for name in ['gsap.min.js','motion.js']:shutil.copyfile(original/'assets'/name,folder/'assets'/name)
    shutil.copyfile(original/'compositions'/(scene['id']+'.html'),folder/'compositions/scene.html')
    host=(f'<div id="{scene["id"]}" class="clip" data-composition-id="{scene["id"]}" data-composition-src="compositions/scene.html" data-start="0" data-duration="{duration}" data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')
    markup=[];tweens=[]
    from html import escape
    for i,g in enumerate(groups):
        markup.append(f'<div id="cap-{i}" class="clip caption" data-start="{g["start"]}" data-duration="{g["end"]-g["start"]}"><span id="text-{i}">{escape(g["text"])}</span></div>')
        tweens.append(f"tl.fromTo('#text-{i}',{{opacity:0,y:12}},{{opacity:1,y:0,duration:.12}},{g['start']});tl.to('#text-{i}',{{opacity:0,duration:.1}},{g['end']-.1});")
    caption_style="@font-face{font-family:StudioLocal;src:local('Arial');font-weight:700}#root{position:absolute;inset:0;font-family:StudioLocal;color:#fff}.caption{position:absolute;top:1120px;left:110px;width:850px;text-align:center;font-weight:700;font-size:50px;line-height:1.25}.caption span{display:inline-block;background:#183b52;border-radius:12px;padding:12px 20px}"
    (folder/'compositions/captions.html').write_text(f'<template><style>{caption_style}</style><div id="root" data-composition-id="captions" data-width="1080" data-height="1920">'+''.join(markup)+"</div><script>const tl=gsap.timeline({paused:true});"+''.join(tweens)+"window.__timelines.captions=tl;</script></template>",encoding='utf-8')
    captions=f'<div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{duration}" data-track-index="1" data-track-kind="captions" data-width="1080" data-height="1920"></div>'
    html=f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><script src="assets/gsap.min.js"></script><script src="assets/motion.js"></script><style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#102238}}#root{{position:relative;width:100%;height:100%}}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{duration}" data-fps="30" data-width="1080" data-height="1920">{host}{captions}</div><script>window.__timelines=window.__timelines||{{}};window.__timelines.main=gsap.timeline({{paused:true}});</script></body></html>'''
    (folder/'index.html').write_text(html,encoding='utf-8')
    inputs={'index':digest(folder/'index.html'),'scene':digest(folder/'compositions/scene.html'),
        'captions':digest(folder/'compositions/captions.html'),'gsap':digest(folder/'assets/gsap.min.js'),
        'motion':digest(folder/'assets/motion.js'),'font':digest(Path('C:/Windows/Fonts/arial.ttf')),
        'chrome':digest(Path(settings()['chrome'])),'tools':versions(),'cli':'0.9.106','options':OPTIONS,
        'scene_frames':scene['duration_frames']}
    key=hashlib.sha256(canonical(inputs).encode()).hexdigest()
    return scene,folder,key,inputs

def render(project,index):
    scene,folder,key,inputs=scene_project(project,index)
    out=project.root/'cache/scene-video'/key;out.mkdir(parents=True,exist_ok=True)
    video=out/'scene.mp4';receipt=out/'receipt.json'
    if video.exists() and receipt.exists():
        saved=read_json(receipt)
        if saved['sha256']==digest(video) and saved['key']==key:
            return {**saved,'cache_hit':True}
    if video.exists():raise FileExistsError('Unverified cache file exists; preserve evidence')
    if psutil.virtual_memory().available<1536*1024*1024:raise RuntimeError('Insufficient available RAM for native scene; no render started')
    env=os.environ.copy();env.update({'HYPERFRAMES_NO_TELEMETRY':'1','DO_NOT_TRACK':'1','HYPERFRAMES_SKIP_SKILLS':'1','HYPERFRAMES_NO_UPDATE_CHECK':'1',
        'HYPERFRAMES_FFMPEG_PATH':executable('ffmpeg'),'HYPERFRAMES_FFPROBE_PATH':executable('ffprobe'),'PUPPETEER_EXECUTABLE_PATH':settings()['chrome']})
    cli=[shutil.which('node'),str(ROOT/'.agents/skills/hyperframes/scripts/plugin-cli.mjs'),'--cli-version','0.9.106','render',str(folder),
        '--workers','1','--fps','30','--quality','standard','--browser-gpu=false','--output',str(video)]
    started=time.monotonic();last_progress=started;last_frame=-1;peak=0;cpu={};reason=None
    with (out/'stdout.log').open('w+',encoding='utf-8') as stdout,(out/'stderr.log').open('w+',encoding='utf-8') as stderr:
        child=subprocess.Popen(cli,env=env,stdout=stdout,stderr=stderr);observer=psutil.Process(child.pid)
        while child.poll() is None:
            rss=0
            try:members=[observer]+observer.children(recursive=True)
            except psutil.Error:members=[]
            for p in members:
                try:
                    rss+=p.memory_info().rss;c=p.cpu_times();cpu[p.pid]=c.user+c.system
                except psutil.Error:pass
            peak=max(peak,rss)
            stdout.flush();pos=stdout.tell();stdout.seek(0);lines=stdout.read();stdout.seek(pos)
            found=re.findall(r'"code":"capture","done":(\d+)',lines)
            if found and int(found[-1])>last_frame:last_frame=int(found[-1]);last_progress=time.monotonic()
            if psutil.virtual_memory().available<OPTIONS['min_available_bytes']:reason='memory safety threshold'
            elif time.monotonic()-last_progress>OPTIONS['watchdog_seconds']:reason='no capture frame progress for 75 seconds'
            if reason:
                for p in reversed(members):
                    try:p.terminate()
                    except psutil.Error:pass
                try:child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    for p in reversed(members):
                        try:p.kill()
                        except psutil.Error:pass
                    child.wait()
                break
            time.sleep(.25)
    result={'scene':scene['id'],'key':key,'inputs':inputs,'exit_code':child.returncode,'last_frame':last_frame,
        'wall_seconds':time.monotonic()-started,'peak_tree_rss_bytes_sampled':peak,'cpu_seconds_sampled':sum(cpu.values()),'watchdog_reason':reason,'cache_hit':False}
    if reason or child.returncode:
        atomic_json(out/'failure.json',result)
        raise RuntimeError(f'Scene render stopped: {reason or child.returncode}; logs {out}')
    meta=metadata(video);stream=next(s for s in meta['streams'] if s['codec_type']=='video')
    if (stream['width'],stream['height'],stream['avg_frame_rate'],int(stream['nb_read_frames']))!=(1080,1920,'30/1',scene['duration_frames']):
        atomic_json(out/'failure.json',{**result,'reason':'profile mismatch'})
        raise ValueError('Scene output profile mismatch')
    command('ffmpeg',['-nostdin','-v','error','-xerror','-i',video,'-f','null','-'])
    result.update(sha256=digest(video),path=video.relative_to(project.root).as_posix(),frames=int(stream['nb_read_frames']))
    atomic_json(receipt,result);return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--project',default='rest-api-vi');a.add_argument('--scene',type=int,default=0)
    args=a.parse_args();print(json.dumps(render(Project(args.project),args.scene),ensure_ascii=False))
