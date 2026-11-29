"""P5 approved scene compilation/cache and official HyperFrames render handoff."""
import argparse
from html import escape
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import zipfile
from tools.common import ROOT,atomic_json,canonical,digest,executable,read_json,relative,settings,utc
from tools.scripts.workspace import Project
from tools.validators.contracts import validate
from tools.adapters.audio import active_mix

PROFILES={'draft':(360,640),'preview':(540,960),'final':(1080,1920)}

def caption_groups(transcript,fps):
    if not transcript['corrected']:raise ValueError('Uncorrected transcript cannot produce subtitles')
    groups=[]
    for segment in transcript['segments']:
        words=segment['text'].split();chunks=[' '.join(words[i:i+5]) for i in range(0,len(words),5)]
        start=segment['start_frame']/fps+.1;end=segment['end_frame']/fps
        length=(end-start)/len(chunks)
        for i,text in enumerate(chunks):groups.append({'text':text,'start':start+i*length,'end':start+(i+1)*length})
    return groups

def srt(groups):
    def stamp(seconds):
        ms=round(seconds*1000);hours,ms=divmod(ms,3600000);minutes,ms=divmod(ms,60000);secs,ms=divmod(ms,1000)
        return f'{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}'
    return '\n'.join(f"{i+1}\n{stamp(g['start'])} --> {stamp(g['end'])}\n{g['text']}\n" for i,g in enumerate(groups))

def scaled(css,scale):
    return re.sub(r'(\d+(?:\.\d+)?)px',lambda m:f'{float(m[1])*scale:g}px',css)

def scene_html(scene,width,height,fps,footage=None,topic='REST API'):
    sid=scene['id'];duration=scene['duration_frames']/fps;scale=width/1080
    title=escape(scene['title']);body=escape(scene['body']);accent=scene['accent']
    if not re.fullmatch(r'#[a-fA-F0-9]{6}',accent):raise ValueError('Invalid accent color')
    css=f'''@font-face{{font-family:StudioLocal;src:local('Arial');font-weight:700}}#root{{position:absolute;inset:0;background:#102238;color:#f6fafc;font-family:StudioLocal;font-weight:700}}
    #{sid}-label{{position:absolute;left:110px;top:170px;color:{accent};font-size:30px}}
    #{sid}-title{{position:absolute;left:110px;top:265px;width:850px;font-size:78px;line-height:1.2}}
    #{sid}-panel{{position:absolute;left:110px;top:610px;width:850px;height:310px}}
    #{sid}-panel-inner{{height:100%;background:#1c3b56;border:2px solid #426781;border-radius:32px;padding:36px}}
    .node{{display:inline-flex;width:300px;height:140px;align-items:center;justify-content:center;border:3px solid {accent};border-radius:24px;font-size:42px}}
    .right{{float:right}}.arrow{{color:{accent};font-size:60px;position:absolute;left:390px;top:90px}}
    #{sid}-packet{{position:absolute;left:190px;top:150px;width:36px;height:36px;border-radius:50%;background:{accent}}}
    #{sid}-accent{{background:{accent};height:12px;width:100%;margin-top:30px;transform-origin:left}}
    #{sid}-body{{position:absolute;top:970px;left:110px;width:850px;font-size:40px;line-height:1.35;color:{accent};white-space:pre-wrap}}
    #{sid}-footer{{position:absolute;left:110px;top:1470px;font-size:28px;color:#adc5d9}}
    .stack{{font-size:48px;line-height:1.6}}.big{{font-size:70px;color:{accent}}}'''
    if scene['component']=='kinetic':panel=f'<div class="big">REST API</div><div class="stack">ĐẶT MÓN →</div><div id="{sid}-accent"></div>'
    elif scene['component'] in ('request','response'):
        left,right=('APP','SERVER') if scene['component']=='request' else ('SERVER','APP')
        panel=f'<div class="node">{left}</div><div class="node right">{right}</div><span class="arrow">→</span><div id="{sid}-packet"></div>'
    elif scene['component']=='resource':panel=f'<div class="node">GET /orders</div><div class="node right">POST /orders</div><div id="{sid}-accent"></div>'
    elif scene['component']=='stateless':panel=f'<div class="stack">REQ 1 + thông tin<br>REQ 2 + thông tin</div><div id="{sid}-accent"></div>'
    else:panel=f'<div class="stack">Resource → Request<br>→ Response</div><div id="{sid}-accent"></div>'
    if topic != 'REST API':
        panel=f'<div class="stack">{title}</div><div id="{sid}-accent"></div>'
    if footage:
        panel=f'<video id="{sid}-footage" class="clip" src="{escape(footage)}" data-start="0" data-duration="{duration}" muted playsinline style="width:100%;height:100%;object-fit:contain"></video><div id="{sid}-accent"></div>'
    # Root host clocks determine presence; animate children of timed clips.
    panel_timing='' if footage else f'class="clip" data-start="0" data-duration="{duration}"'
    return f'''<template><style>{scaled(css,scale)}</style><div id="root" data-composition-id="{sid}" data-width="{width}" data-height="{height}">
    <div id="{sid}-label" class="clip" data-start="0" data-duration="{duration}">{escape(topic)} / {sid.upper()}</div>
    <div id="{sid}-title" class="clip" data-start="0" data-duration="{duration}"><div id="{sid}-title-inner">{title}</div></div>
    <div id="{sid}-panel" {panel_timing}><div id="{sid}-panel-inner">{panel}</div></div>
    <pre id="{sid}-body" class="clip" data-start="0" data-duration="{duration}">{body}</pre>
    <div id="{sid}-footer" class="clip" data-start="0" data-duration="{duration}">VÍ DỤ MINH HỌA · TIẾNG VIỆT · 9:16</div>
    </div><script>window.__timelines[{json.dumps(sid)}]=StudioMotion.timeline({json.dumps(sid)},{json.dumps('kinetic' if topic != 'REST API' or footage else scene['component'])},{scale},{duration},[]);</script></template>'''

def build(project,profile):
    project.require_approval('B')
    width,height=PROFILES[profile];story=validate('storyboard',read_json(project.root/'creative/storyboard.json'))
    topic=validate('brief',read_json(project.root/'creative/brief.json'))['topic']
    transcript=validate('transcript',read_json(project.root/'creative/transcript.json'))
    groups=caption_groups(transcript,story['fps'])
    mix=active_mix(project)
    folder=project.root/('production/hyperframes-'+profile)
    for part in ['assets','compositions']:(folder/part).mkdir(parents=True,exist_ok=True)
    gsap=ROOT/'.tools/hyperframes/node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js'
    library=ROOT/'library/components/motion.js'
    for origin,name in [(gsap,'gsap.min.js'),(library,'motion.js'),(mix,'mix.wav')]:
        target=folder/'assets'/name
        if not target.exists() or digest(target)!=digest(origin):shutil.copyfile(origin,target)
    assets=read_json(project.root/'assets.json')['assets']
    for asset in assets:
        if not asset['permission'] or not asset['license'] or digest(relative(project.root,asset['path']))!=asset['sha256']:
            raise ValueError('Missing rights or modified asset: '+asset['id'])
    overrides_path=project.root/'production/scene-overrides.json'
    overrides=read_json(overrides_path)['scenes'] if overrides_path.exists() else {}
    hits=[];misses=[];scene_hashes={};hosts=[]
    for scene in story['scenes']:
        scene={**scene,**overrides.get(scene['id'],{})}
        footage=None;asset_hash=None
        if scene.get('media_asset'):
            asset=next(a for a in assets if a['id']==scene['media_asset'])
            if not asset['permission'] or not asset['license']:raise ValueError('Unlicensed footage')
            origin=relative(project.root,asset['path']);asset_hash=digest(origin)
            footage='assets/'+asset_hash[:12]+origin.suffix
            if not (folder/footage).exists():shutil.copyfile(origin,folder/footage)
        fingerprint={'scene':scene,'topic':topic,'profile':profile,'fps':story['fps'],'compiler':digest(Path(__file__)),
            'library':digest(library),'gsap':digest(gsap),'asset':asset_hash,
            'font':digest(Path('C:/Windows/Fonts/arial.ttf'))}
        key=hashlib.sha256(canonical(fingerprint).encode()).hexdigest()
        cached=project.root/'cache/scenes'/key
        cached.mkdir(parents=True,exist_ok=True)
        source=cached/'scene.html';seal=cached/'source.sha256'
        if source.exists() and seal.exists() and seal.read_text()==digest(source):hits.append(scene['id'])
        else:
            source.write_text(scene_html(scene,width,height,story['fps'],footage,topic),encoding='utf-8')
            seal.write_text(digest(source));misses.append(scene['id'])
        shutil.copyfile(source,folder/'compositions'/(scene['id']+'.html'))
        scene_hashes[scene['id']]=key
        hosts.append(f'<div id="{scene["id"]}" class="clip" data-composition-id="{scene["id"]}" data-composition-src="compositions/{scene["id"]}.html" data-start="{scene["start_frame"]/story["fps"]}" data-duration="{scene["duration_frames"]/story["fps"]}" data-track-index="0" data-track-kind="graphics" data-width="{width}" data-height="{height}"></div>')
    duration=max(s['start_frame']+s['duration_frames'] for s in story['scenes'])/story['fps']
    capmarkup=[];captweens=[]
    for i,g in enumerate(groups):
        capmarkup.append(f'<div id="cap-{i}" class="clip caption" data-start="{g["start"]}" data-duration="{g["end"]-g["start"]}"><span id="cap-text-{i}">{escape(g["text"])}</span></div>')
        captweens.append(f"tl.fromTo('#cap-text-{i}',{{opacity:0,y:12}},{{opacity:1,y:0,duration:.12}},{g['start']});tl.to('#cap-text-{i}',{{opacity:0,duration:.1}},{g['end']-.1});")
    capcss=scaled("@font-face{font-family:StudioLocal;src:local('Arial');font-weight:700}#root{position:absolute;inset:0;font-family:StudioLocal;color:#fff}.caption{position:absolute;top:1120px;left:110px;width:850px;text-align:center;font-weight:700;font-size:50px;line-height:1.25}.caption span{display:inline-block;background:#183b52;border-radius:12px;padding:12px 20px}",width/1080)
    (folder/'compositions/captions.html').write_text(f'<template><style>{capcss}</style><div id="root" data-composition-id="captions" data-width="{width}" data-height="{height}">'+''.join(capmarkup)+"</div><script>const tl=gsap.timeline({paused:true});"+''.join(captweens)+"window.__timelines.captions=tl;</script></template>",encoding='utf-8')
    html=f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><script src="assets/gsap.min.js"></script><script src="assets/motion.js"></script>
    <style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{width}px;height:{height}px;overflow:hidden;background:#102238}}#root{{position:relative;width:100%;height:100%}}</style></head><body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{duration}" data-fps="30" data-width="{width}" data-height="{height}">{''.join(hosts)}
    <div id="captions" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{duration}" data-track-index="2" data-track-kind="captions" data-width="{width}" data-height="{height}"></div>
    <audio id="mixed-audio" class="clip" src="assets/mix.wav" data-start="0" data-duration="{duration}" data-track-index="1" data-volume="1"></audio></div>
    <script>window.__timelines=window.__timelines||{{}};window.__timelines.main=gsap.timeline({{paused:true}});</script></body></html>'''
    (folder/'index.html').write_text(html,encoding='utf-8')
    atomic_json(folder/'hyperframes.json',{'paths':{'blocks':'compositions','assets':'assets'}})
    from tools.adapters.media import versions
    chrome=Path(settings()['chrome'])
    renderkey=hashlib.sha256(canonical({'scenes':scene_hashes,'captions':digest(folder/'compositions/captions.html'),
        'root':digest(folder/'index.html'),'mix':digest(mix),'cli':'0.9.106','profile':profile,
        'render_options':{'workers':1,'fps':30,'quality':'standard','browser_gpu':False},
        'chrome_sha256':digest(chrome),'media_versions':versions()}).encode()).hexdigest()
    result={'profile':profile,'folder':folder.relative_to(project.root).as_posix(),'scene_cache_hits':hits,
        'scene_cache_misses':misses,'scene_keys':scene_hashes,'render_key':renderkey,'duration_seconds':duration,
        'cache_scope':'compiled HTML sources; composition render remains full for audio/caption correctness'}
    atomic_json(project.root/'cache'/f'build-{profile}.json',result)
    manifest={'schema_version':'1.0','project_id':project.data()['id'],'revision':project.data()['current_revision'],
        'profile':project.data()['profile'],'duration_frames':round(duration*story['fps']),
        'scenes':[{'id':s['id'],'version':project.data()['scene_versions'].get(s['id'],1),
            'start_frame':s['start_frame'],'duration_frames':s['duration_frames'],
            'source':'production/hyperframes-final/compositions/'+s['id']+'.html','engine':'hyperframes',
            'dependencies':['library-local/motion.js'],'asset_ids':[]} for s in story['scenes']],
        'audio_tracks':[{'id':'mixed','source':mix.relative_to(project.root).as_posix(),'start_frame':0,'duration_frames':round(duration*story['fps']),'gain_db':0}],
        'captions':[{'text':g['text'],'start_frame':round(g['start']*story['fps']),'end_frame':round(g['end']*story['fps'])} for g in groups],
        'asset_ids':[a['id'] for a in assets]}
    # Authoritative production source uses final coordinates, even when building a draft.
    atomic_json(project.root/'production/manifest.json',validate('manifest',manifest))
    state=project.data();state['timeline_authority']['composition']='production/hyperframes-final/index.html'
    for scene in story['scenes']:state['scene_versions'].setdefault(scene['id'],1)
    project._save(state)
    (project.root/'production/captions/corrected.srt').write_text(srt(groups),encoding='utf-8')
    return result

def run_hyperframes(project,profile,action='render',suffix='',supersample=False):
    project.require_approval('B')
    if supersample and profile!='final':raise ValueError('Supersampling is only supported for final')
    build_info=build(project,'preview' if supersample else profile)
    folder=relative(project.root,build_info['folder'])
    target=project.root/'preview'/f'{profile}{suffix}.mp4'
    receipt=target.with_suffix('.render.json')
    if action=='render' and target.exists():
        if receipt.exists() and read_json(receipt).get('sha256')==digest(target) and read_json(receipt).get('render_key')==build_info['render_key']:
            return {**read_json(receipt),'render_cache_hit':True}
        raise FileExistsError('Existing render is from another revision; provide a new suffix')
    env=os.environ.copy();env.update({'HYPERFRAMES_NO_TELEMETRY':'1','DO_NOT_TRACK':'1','HYPERFRAMES_SKIP_SKILLS':'1','HYPERFRAMES_NO_UPDATE_CHECK':'1',
        'HYPERFRAMES_FFMPEG_PATH':executable('ffmpeg'),'HYPERFRAMES_FFPROBE_PATH':executable('ffprobe'),
        'PUPPETEER_EXECUTABLE_PATH':settings()['chrome']})
    command=[shutil.which('node'),str(ROOT/'.agents/skills/hyperframes/scripts/plugin-cli.mjs'),'--cli-version','0.9.106',action,str(folder)]
    if action=='render':
        command+=['--workers','1','--fps','30','--quality','standard','--browser-gpu=false','--output',str(target)]
        if supersample:command+=['--resolution','portrait']
    elif action=='snapshot':command+=['--at','2,6,10,14,18,22','--json']
    else:command+=['--json']
    import psutil
    logs=ROOT/'artifacts/batch02';logs.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter();last_progress=started;last_frame=-1;capture_started=False;peak=0;cpu={}
    with (logs/f'{profile}{suffix}-{action}.stdout.log').open('w+',encoding='utf-8') as stdout,(logs/f'{profile}{suffix}-{action}.stderr.log').open('w',encoding='utf-8') as stderr:
        process=subprocess.Popen(command,env=env,stdout=stdout,stderr=stderr)
        observer=psutil.Process(process.pid)
        while process.poll() is None:
            rss=0
            try:members=[observer]+observer.children(recursive=True)
            except psutil.Error:members=[]
            for member in members:
                try:
                    rss+=member.memory_info().rss;c=member.cpu_times();cpu[member.pid]=c.user+c.system
                except psutil.Error:pass
            peak=max(peak,rss)
            stdout.flush();position=stdout.tell();stdout.seek(0);progress=stdout.read();stdout.seek(position)
            if not capture_started and '"code":"start_browsers"' in progress:
                capture_started=True;last_progress=time.perf_counter()
            frames=re.findall(r'"code":"capture","done":(\d+)',progress)
            if frames and int(frames[-1])>last_frame:
                last_frame=int(frames[-1]);last_progress=time.perf_counter()
            stalled=action=='render' and capture_started and time.perf_counter()-last_progress>75
            if stalled or time.perf_counter()-started>900:
                for member in reversed(members):
                    try:member.terminate()
                    except psutil.Error:pass
                try:process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    for member in reversed(members):
                        try:member.kill()
                        except psutil.Error:pass
                    process.wait()
                raise TimeoutError('Render capture made no progress for 75 seconds; logs preserved' if stalled else 'Render exceeded 15 minutes; logs preserved')
            time.sleep(.1)
    result={**build_info,'output_profile':profile,'supersample':supersample,'action':action,'exit_code':process.returncode,'wall_seconds':time.perf_counter()-started,
        'peak_tree_rss_bytes_sampled':peak,'tree_cpu_seconds_sampled':sum(cpu.values()),'render_cache_hit':False,
        'sampling_seconds':.1,'project_revision':project.data()['current_revision']}
    atomic_json(logs/f'{profile}{suffix}-{action}.json',result)
    if process.returncode:raise RuntimeError('HyperFrames failed; inspect '+str(logs))
    if action=='render':
        result['sha256']=digest(target);result['output']=target.relative_to(project.root).as_posix()
        atomic_json(receipt,result)
        state=project.data();state['export_version']+=1
        state['outputs'].append({'path':result['output'],'revision':state['current_revision'],
            'version':state['export_version'],'status':'rendered'})
        project._save(state);project.checkpoint('render-'+profile+suffix)
    return result

def handoff(project,suffix=''):
    project.require_approval('B')
    final=project.root/'preview'/f'final{suffix}.mp4'
    from tools.validators.media import validate_media
    manifest=read_json(project.root/'production/manifest.json')
    fps=manifest['profile']['fps']; duration=manifest['duration_frames']*fps['den']/fps['num']
    qa=validate_media(final,width=manifest['profile']['width'],height=manifest['profile']['height'],fps=f"{fps['num']}/{fps['den']}",seconds=duration,min_foreground_fraction=.02)
    if not qa['passed']:raise ValueError('Failed media QA; handoff is blocked')
    receipt=read_json(final.with_suffix('.render.json'))
    build_info=build(project,'preview' if receipt.get('supersample') else 'final')
    if receipt['project_revision']!=project.data()['current_revision'] or receipt['render_key']!=build_info['render_key'] or receipt['sha256']!=digest(final):raise ValueError('Final source/output revision mismatch')
    folder=project.root/'output'/('handoff-'+receipt['sha256'][:12]);folder.mkdir(exist_ok=True)
    shutil.copyfile(final,folder/'rest-api-final.mp4')
    shutil.copyfile(active_mix(project),folder/'mix.wav')
    shutil.copyfile(project.root/'production/captions/corrected.srt',folder/'captions.srt')
    source=relative(project.root,build_info['folder'])
    with zipfile.ZipFile(folder/'editable-source.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for name in ['index.html','hyperframes.json',*[p.relative_to(source).as_posix() for p in (source/'compositions').glob('*.html')],*[p.relative_to(source).as_posix() for p in (source/'assets').iterdir() if p.is_file()]]:
            archive.write(source/name,name)
        for name in ['brief','storyboard','style','transcript']:archive.write(project.root/'creative'/f'{name}.json','creative/'+name+'.json')
        archive.write(project.root/'assets.json','assets-rights.json')
        mix=active_mix(project)
        for stem in read_json(mix.with_name('mix.json'))['stems']:
            archive.write(relative(project.root,stem),'audio-stems/'+Path(stem).name)
        archive.writestr('README.txt','Editable HyperFrames HTML/GSAP. Requires HyperFrames 0.9.106, Chrome and local Arial. No fonts redistributed. MP4 is flattened; no CapCut layer round-trip. Final human approval pending.\n')
    atomic_json(folder/'handoff.json',{'source_revision':receipt['project_revision'],'current_project_revision':project.data()['current_revision'],'render_key':receipt['render_key'],
        'files':{p.name:digest(p) for p in folder.iterdir() if p.is_file() and p.name!='handoff.json'},
        'status':'human-final-approval-pending','capcut':'manual file import; no editable CapCut timeline promised'})
    return folder

def revise_element(project,seconds,element,value):
    project.require_approval('B')
    story=read_json(project.root/'creative/storyboard.json')
    scene=next((s for s in story['scenes'] if s['start_frame']/story['fps']<=seconds<(s['start_frame']+s['duration_frames'])/story['fps']),None)
    if scene is None or element!='accent' or value not in read_json(project.root/'creative/style.json')['colors']:
        raise ValueError('Only an accent from the approved palette can be a production-only edit; other changes need storyboard revision')
    path=project.root/'production/scene-overrides.json'
    overrides=read_json(path) if path.exists() else {'schema_version':'1.0','scenes':{}}
    overrides['scenes'][scene['id']]={'accent':value}
    atomic_json(path,overrides)
    project.revise(scene['id'],impact='production',reason=f'{seconds}s #{scene["id"]} accent {value}')
    return scene['id']

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['build','check','snapshot','render','handoff']);parser.add_argument('--project',default='rest-api-vi');parser.add_argument('--profile',choices=PROFILES,default='draft');parser.add_argument('--suffix',default='');parser.add_argument('--supersample',action='store_true')
    args=parser.parse_args();project=Project(args.project)
    value=build(project,args.profile) if args.action=='build' else str(handoff(project,args.suffix)) if args.action=='handoff' else run_hyperframes(project,args.profile,args.action,args.suffix,args.supersample)
    print(json.dumps(value,ensure_ascii=False))
