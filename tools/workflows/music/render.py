"""FFmpeg native image/line-caption route for explicitly approved Music timelines."""
import json
import hashlib
import re
import subprocess
import time
import tempfile
from pathlib import Path
from tools.common import atomic_json, canonical, digest, executable, read_json, relative, utc
from tools.adapters import media
from tools.scripts.production import srt
from tools.validators.timeline import timeline, round_half_up
from tools.workflows.music.lyrics import check, karaoke_available, require_rights as require_lyric_rights
from tools.validators.narration import tokens
from tools.workflows.music.mix import mix, mix_clips
from tools.workflows.music.effects import STYLE_FILTERS, TYPOGRAPHY, validate_selection


def ass_time(us):
    cs=(us+5000)//10000;minutes,cs=divmod(cs,6000);seconds,cs=divmod(cs,100)
    hours,minutes=divmod(minutes,60)
    return f'{hours}:{minutes:02d}:{seconds:02d}.{cs:02d}'


def beat_accent(events):
    """Subtle approved beat accents, bounded to avoid high-frequency flashes."""
    beats=sorted(e['start_us'] for e in events if e['params'].get('event')=='beat')
    if not beats or len(beats)>200 or any(b-a<350_000 for a,b in zip(beats,beats[1:])):
        raise ValueError('Beat events missing, excessive or too close')
    condition='+'.join(f'between(t,{b/1e6:.6f},{(b+80000)/1e6:.6f})' for b in beats)
    return "drawbox=x=iw*0.2:y=ih*0.8:w=iw*0.6:h=6:color=white@0.12:t=fill:enable='"+condition+"'"


def ass_caption(lyrics,width,height,typography='T01',bottom_margin_ratio=.16,horizontal_margin=80,translation=None,segment_options=None):
    validate_selection(typography=typography)
    if not .08<=bottom_margin_ratio<=.4:raise ValueError('Caption margin outside supported bounds')
    if not 0<=horizontal_margin<width//2:raise ValueError('Caption horizontal margin outside canvas')
    if typography in ('T02','T03') and not karaoke_available(lyrics):
        raise ValueError('Word/karaoke typography requires verified word timing')
    family=TYPOGRAPHY[typography]['font']
    font_size=max(24,round(width*(.051 if typography=='T05' else .043)))
    italic=1 if typography in ('T05','T06') else 0
    text='''[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Text,%s,%d,&H00F2F5F8,&H007DBEE8,&H00101010,&H80000000,0,%d,0,0,100,100,0,0,1,2,2,2,%d,%d,%d,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'''%(width,height,family,font_size,italic,horizontal_margin,horizontal_margin,round(height*bottom_margin_ratio))
    if typography in ('T02','T03'):
        text=text.replace('&H00F2F5F8,&H007DBEE8','&H007DBEE8,&H00F2F5F8')
    segment_options=segment_options or {}
    for line in check(lyrics)['segments']:
        if line['timing_source']=='asr-unverified':raise ValueError('Unverified lyric text/timing blocks render')
        options=segment_options.get(line['id'],{})
        line_type=options.get('typography',typography)
        validate_selection(typography=line_type)
        color=options.get('color','#F2F5F8')
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}',color):raise ValueError('Caption color must be #RRGGBB')
        bgr='&H'+color[5:7]+color[3:5]+color[1:3]
        def escape(value):return value.replace('\\','\\\\').replace('{','(').replace('}',')').replace('\n',r'\N')
        safe=escape(line['text']);tag=r'{\fn%s\1c%s\fs%d\fad(400,400)\blur1}'%(TYPOGRAPHY[line_type]['font'],bgr,font_size)
        if line_type=='T05':
            pulse_at_ms=options.get('pulse_at_ms')
            if pulse_at_ms is not None and (isinstance(pulse_at_ms,bool) or not isinstance(pulse_at_ms,int)
                    or pulse_at_ms<0 or pulse_at_ms+400>(line['end_us']-line['start_us'])//1000):
                raise ValueError('T05 pulse must fit inside its caption interval')
            if options.get('highlight_mode')=='uniform':
                if pulse_at_ms is None:
                    tag=r'{\fnGeorgia\i1\1c%s\fad(500,450)\blur2\t(0,500,\blur0.5)}'%bgr
                else:
                    peak=pulse_at_ms+100;settle=peak+300
                    tag=(r'{\fnGeorgia\i1\1c%s\fad(500,450)\blur0.8'
                         r'\t(%d,%d,\blur4)\t(%d,%d,\blur0.6)}')%(bgr,pulse_at_ms,peak,peak,settle)
                safe=escape(line['text'])
            else:
                match=re.match(r'^(\s*♪\s*)?(\S+)(.*)$',line['text'],re.S)
                if match:
                    marker,first,rest=match.groups();marker=marker or ''
                    safe=escape(marker)+r'{\1c&H7DBEE8&}'+escape(first)+r'{\1c%s}'%bgr+escape(rest)
                tag=r'{\fnGeorgia\i1\fad(500,450)\blur2\t(0,500,\blur0.5)}'
        if line_type=='T04':tag=r'{\fnArial\fad(400,400)\move(%d,%d,%d,%d,0,500)}'%(width//2,round(height*.88),width//2,round(height*.84))
        if line_type=='T06':tag=r'{\fnGeorgia\i1\fad(400,400)\blur0.6}'
        if line_type in ('T02','T03'):
            words=line['words']
            if tokens(' '.join(w['text'] for w in words))!=tokens(line['text']):raise ValueError('Timed words do not cover approved line')
            parts=[];previous=line['start_us'];effect='kf' if line_type=='T03' else 'k'
            for word in words:
                gap=max(0,(word['start_us']-previous+5000)//10000)
                if gap:parts.append(r'{\k%d}\h'%gap)
                length=max(1,(word['end_us']-word['start_us']+5000)//10000)
                parts.append('{\\%s%d}'%(effect,length)+escape(word['text'])+' ');previous=word['end_us']
            safe=''.join(parts).rstrip()
        text+=f"Dialogue: 0,{ass_time(line['start_us'])},{ass_time(line['end_us'])},Text,,0,0,0,,"+tag+safe+'\n'
    if translation:
        for line in check(translation)['segments']:
            if line['timing_source']=='asr-unverified':raise ValueError('Unverified translation timing blocks render')
            safe=line['text'].replace('\\','\\\\').replace('{','(').replace('}',')').replace('\n',r'\N')
            y=min(height-80,round(height*(1-bottom_margin_ratio+.045)))
            tag=r'{\an2\pos(%d,%d)\fs%d\fad(400,400)}'%(width//2,y,max(18,round(font_size*.7)))
            text+=f"Dialogue: 0,{ass_time(line['start_us'])},{ass_time(line['end_us'])},Text,,0,0,0,,"+tag+safe+'\n'
    return text


def render(project, *, destination='tiktok'):
    project.require_approval('B')
    state=project.data()
    if state.get('workflow')!='music':raise ValueError('Music project required')
    from tools.workflows.music.core import PROFILES
    settings=read_json(project.root/'music/music.json');standard=PROFILES[settings['profile']]
    actual=(state['profile']['width'],state['profile']['height']);waiver=settings.get('output_override')
    if actual!=standard and (not waiver or (waiver['width'],waiver['height'])!=actual or not waiver['approved_by'].strip()):
        raise ValueError('Non-default output resolution requires explicit user-approved override')
    value=timeline(read_json(project.root/'production/timeline.json'),project.root)
    if value['revision']!=state['current_revision']:raise ValueError('Timeline revision mismatch')
    from tools.workflows.music.core import sync_manifest
    sync_manifest(project)
    lyrics=check(read_json(project.root/'music/lyrics.json'))
    require_lyric_rights(lyrics,destination)
    if lyrics['revision']!=state['current_revision']:raise ValueError('Lyric revision mismatch')
    translation_path=project.root/'music/translation.json'
    translation=check(read_json(translation_path)) if translation_path.exists() else None
    if translation:
        if translation['revision']!=state['current_revision'] or translation['project_id']!=state['id']:raise ValueError('Translation identity/revision mismatch')
        require_lyric_rights(translation,destination)
    if value['fps']!=state['profile']['fps']:raise ValueError('Timeline FPS/profile mismatch')
    by_kind={kind:[t for t in value['tracks'] if t['kind']==kind]
             for kind in ('video','audio','text','event')}
    text_tracks=[t for t in value['tracks'] if t['kind']=='text']
    main_tracks=[t for t in text_tracks if t['id']!='translation'];translated_tracks=[t for t in text_tracks if t['id']=='translation']
    if (len(by_kind['video'])!=1 or not by_kind['audio'] or
        len(main_tracks)>1 or len(translated_tracks)>1 or (lyrics['segments'] and len(main_tracks)!=1) or
        bool(translation and translation['segments'])!=bool(translated_tracks)):
        raise ValueError('MVP renderer requires one video/audio, one primary text and optional translation track')
    audio_tracks=by_kind['audio'];audio=[e for t in audio_tracks for e in t['elements']]
    track=read_json(project.root/'music/music.json')['track']
    ledger=read_json(project.root/'assets.json')['assets'];song=next((a for a in ledger if a['id']==track['asset_id']),None)
    main_audio=[e for e in audio if song and e.get('source')==song['path']]
    if (not song or len(main_audio)!=1 or main_audio[0]['start_us']!=0 or
        main_audio[0]['end_us']!=value['duration_us'] or main_audio[0]['source_start_us']!=track['start_us'] or
        main_audio[0]['speed_num']!=main_audio[0]['speed_den'] or track['end_us']-track['start_us']!=value['duration_us']):
        raise ValueError('Approved music timeline/excerpt mismatch')
    if any(e['speed_num']!=e['speed_den'] for e in audio):raise ValueError('Audio speed edits are not supported by the native mixer')
    displayed=main_tracks[0]['elements'] if main_tracks else []
    if len(displayed)!=len(lyrics['segments']) or any(
        a['start_us']!=b['start_us'] or a['end_us']!=b['end_us'] or a['params'].get('text')!=b['text']
        for a,b in zip(displayed,lyrics['segments'])):
        raise ValueError('Approved text timeline/lyrics mismatch')
    if translated_tracks:
        translated=translated_tracks[0]['elements']
        if len(translated)!=len(translation['segments']) or any(a['start_us']!=b['start_us'] or a['end_us']!=b['end_us'] or a['params'].get('text')!=b['text'] for a,b in zip(translated,translation['segments'])):
            raise ValueError('Approved translation timeline mismatch')
    visual=sorted(by_kind['video'][0]['elements'],key=lambda e:e['start_us'])
    if not visual or visual[0]['start_us']!=0 or visual[-1]['end_us']!=value['duration_us'] or any(a['end_us']!=b['start_us'] for a,b in zip(visual,visual[1:])):
        raise ValueError('Video scenes must continuously cover the approved timeline without gaps')
    from tools.workflows.music.analysis import require_rights
    visual_records=[]
    metadata_by_path={}
    for shot in visual:
        shot_path=relative(project.root,shot['source'])
        if shot['speed_num']!=shot['speed_den']:raise ValueError('Visual speed edits not supported by the native renderer')
        shot_asset=next((a for a in ledger if a['path']==shot['source']),None)
        if not shot_asset or digest(shot_path)!=shot_asset['sha256']:raise ValueError('Visual asset checksum/rights ledger mismatch')
        if not shot_asset['permission'] or not shot_asset['license']:raise ValueError('Visual permission/license required')
        if shot_asset['provenance']!='Locally generated synthetic artwork':require_rights(project,shot_asset['id'],destination)
        if shot_path not in metadata_by_path:
            metadata_by_path[shot_path]=media.metadata(shot_path,count_frames=False)
        shot_info=metadata_by_path[shot_path]
        shot_video=next((s for s in shot_info['streams'] if s['codec_type']=='video'),None)
        if not shot_video:raise ValueError('Video scene has no video stream')
        visual_records.append((shot,shot_path,shot_info,shot_video))
    element,source,info,v=visual_records[0]
    multi_scene=len(visual_records)>1 or any(shot['params'].get('visual_fx') for shot in visual)
    w,h=state['profile']['width'],state['profile']['height']
    fit=element['params'].get('fit','exact')
    if multi_scene and any(shot['params'].get('fit','exact')!='exact' for shot,_,_,_ in visual_records):
        raise ValueError('Multi-shot rendering supports exact native dimensions only')
    if fit not in ('exact','native-center'):raise ValueError('Unsupported source fit')
    if fit=='exact' and (v['width'],v['height'])!=(w,h):raise ValueError('Source must match native profile; no silent upscale')
    if fit=='native-center' and (v['width']>w or v['height']>h):raise ValueError('Native source exceeds canvas')
    background=None
    if fit=='native-center':
        bgpath=element['params'].get('canvas_source');background=relative(project.root,bgpath)
        bgasset=next((a for a in read_json(project.root/'assets.json')['assets'] if a['path']==bgpath),None)
        if not bgasset or digest(background)!=bgasset['sha256'] or not bgasset['permission'] or not bgasset['license']:
            raise ValueError('Canvas asset not verified')
        if bgasset['provenance']!='Locally generated synthetic artwork':require_rights(project,bgasset['id'],destination)
        bginfo=media.metadata(background,count_frames=False);bgvideo=next(s for s in bginfo['streams'] if s['codec_type']=='video')
        if (bgvideo['width'],bgvideo['height'])!=(w,h):raise ValueError('Canvas must match native output profile')
    if len(audio)==1 and 'target_lufs' not in settings and 'creative_direction' not in settings:
        music,_=mix(project,destination=destination)
    else:
        clips=[]
        for item in audio:
            item_asset=next((a for a in ledger if a['path']==item.get('source')),None)
            if not item_asset:raise ValueError('Audio timeline source missing from asset ledger')
            role=item['params'].get('role','music' if item_asset['id']==track['asset_id'] else 'sfx')
            fades=item['params']
            clips.append({'asset_id':item_asset['id'],'role':role,'start_us':item['start_us'],
                'end_us':item['end_us'],'source_start_us':item['source_start_us'],
                'gain_db':fades.get('gain_db',-3.1 if role=='music' else 0),
                'fade_in_us':fades.get('fade_in_us',track.get('fade_in_us',0) if role=='music' else 0),
                'fade_out_us':fades.get('fade_out_us',track.get('fade_out_us',0) if role=='music' else 0)})
        music,_=mix_clips(project,clips,duration_us=value['duration_us'],destination=destination,
                         target_lufs=settings.get('target_lufs'))
    cap=project.root/'production/captions/music.ass';cap.parent.mkdir(parents=True,exist_ok=True)
    margins={e['params'].get('bottom_margin_ratio',.16) for e in displayed}
    if len(margins)>1:raise ValueError('MVP renderer requires a single caption placement')
    horizontal_margin=(w-v['width'])//2+20 if background else 80
    segment_options={e['id']:{k:e['params'][k] for k in ('typography','color','highlight_mode','pulse_at_ms') if k in e['params']} for e in displayed}
    text_styles={o.get('typography','T01') for o in segment_options.values()} or {'T01'}
    caption_text=ass_caption(lyrics,w,h,'T01',next(iter(margins),.16),horizontal_margin,translation,segment_options);cap.write_text(caption_text,encoding='utf-8',newline='\n')
    groups=[{'start':s['start_us']/1e6,'end':s['end_us']/1e6,'text':s['text']} for s in lyrics['segments']]
    (cap.parent/'music.srt').write_text(srt(groups),encoding='utf-8')
    if translation:
        groups=[{'start':s['start_us']/1e6,'end':s['end_us']/1e6,'text':s['text']} for s in translation['segments']]
        (cap.parent/'translation.srt').write_text(srt(groups),encoding='utf-8')
    fps=value['fps'];fps_text=f"{fps['num']}/{fps['den']}";duration=value['duration_us']/1e6
    output=project.root/'preview'/f"music-r{state['current_revision']}.mp4"
    is_image=source.suffix.lower() in ('.png','.jpg','.jpeg','.webp')
    args=[executable('ffmpeg'),'-nostdin','-hide_banner','-n'];scene_plan=None
    if multi_scene:
        from tools.workflows.music.composition import compile_sequence
        scene_plan=compile_sequence(project.root,visual,width=w,height=h,fps=fps)
    else:
        if is_image:
            if element['source_start_us']!=0:raise ValueError('Still image source offset must be zero')
            args+=['-loop','1','-framerate',fps_text]
        else:
            if float(info['format']['duration'])+0.001 < (element['source_start_us']+value['duration_us'])/1e6:
                raise ValueError('Visual clip is shorter than approved timeline')
            if element['source_start_us']:args+=['-ss',str(element['source_start_us']/1e6)]
        args+=['-i',str(source),'-i',str(music)]
        if background:args+=['-loop','1','-framerate',fps_text,'-i',str(background)]
    motion=element['params'].get('motion','intentional-still')
    if motion not in ('intentional-still','ken-burns','source-motion'):raise ValueError('Unverified motion primitive')
    if motion=='source-motion' and is_image:raise ValueError('Source motion requires video')
    font_files={'Arial':Path('C:/Windows/Fonts/arial.ttf'),'Georgia':Path('C:/Windows/Fonts/georgiai.ttf')}
    font_hashes={name:digest(font_files[name]) for name in sorted({TYPOGRAPHY[t]['font'] for t in text_styles})}
    inputs={'timeline':digest(project.root/'production/timeline.json'),'lyrics':digest(project.root/'music/lyrics.json'),
            'destination':destination,'composition':digest(Path(__file__).with_name('composition.py')),
            'translation':digest(translation_path) if translation else None,
            'source':digest(source),'audio':digest(music),'caption':digest(cap),'renderer':digest(Path(__file__)),
            'scene_sources':scene_plan['scenes'] if scene_plan else None,
            'background':digest(background) if background else None,
            'ffmpeg':media.versions()['ffmpeg'],'fonts':font_hashes,
            'profile':[w,h,fps_text],'motion':motion,'options':{'crf':18,'preset':'medium','threads':1},
            'gate_a':project.gate_hash('A'),'gate_b':project.gate_hash('B')}
    render_key=hashlib.sha256(canonical(inputs).encode()).hexdigest()
    if output.exists():
        receipt_path=output.with_suffix('.render.json')
        if receipt_path.exists():
            old=read_json(receipt_path)
            if old.get('render_key')==render_key and old.get('sha256')==digest(output):return output
        raise FileExistsError('Render exists with different dependencies; preserve previous output')
    filters=[]
    if motion=='ken-burns' and not multi_scene:filters.append(f"zoompan=z='min(zoom+0.0001,1.04)':d=1:s={w}x{h}:fps={fps_text}")
    visual_style=element['params'].get('visual_style','S07')
    if visual_style not in STYLE_FILTERS:raise ValueError('Unknown visual style')
    if STYLE_FILTERS[visual_style] and not multi_scene:filters.append(STYLE_FILTERS[visual_style])
    if read_json(project.root/'music/music.json')['mode']=='M04' and not multi_scene:
        events=[e for t in by_kind['event'] for e in t['elements']];filters.append(beat_accent(events))
    filters.append('ass=production/captions/music.ass')
    scene_cache_hits=[]
    if multi_scene:
        from tools.workflows.music.composition import materialize_scenes
        scene_inputs,scene_graph,scene_cache_hits=materialize_scenes(project.root,scene_plan['scene_jobs'],fps=fps)
        args+=scene_inputs+['-i',str(music)]
        music_input=len(visual_records)
        graph=scene_graph+f";[sequence]{','.join(filters)}[vout]"
        if read_json(project.root/'music/music.json')['mode']=='M04':
            events=[e for t in by_kind['event'] for e in t['elements']]
            accent=beat_accent(events)
            graph=graph.replace(',ass=production/captions/music.ass[',',ass=production/captions/music.ass,'+accent+'[')
        args+=['-filter_complex',graph,'-map','[vout]','-map',f'{music_input}:a:0']
    elif background:
        args+=['-filter_complex','[2:v][0:v]overlay=(W-w)/2:(H-h)/2:shortest=1,'+','.join(filters)+'[v]','-map','[v]','-map','1:a:0']
    else:args+=['-map','0:v:0','-map','1:a:0','-vf',','.join(filters)]
    args+=['-t',str(duration),'-r',fps_text,'-c:v','libx264','-preset','medium','-crf','18','-threads','1','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart','-progress','pipe:1','-nostats']
    import psutil
    if psutil.virtual_memory().available<1024**3:raise RuntimeError('Insufficient free RAM before render')
    stage=Path(tempfile.mkdtemp(prefix='.music-render-',dir=output.parent))/output.name
    start=time.monotonic();last=start;frame=-1;peak=0;cpu=0;reason=None
    with (project.root/'production/music-render.stdout.log').open('w+',encoding='utf8') as out,(project.root/'production/music-render.stderr.log').open('w',encoding='utf8') as err:
        process=subprocess.Popen([*args,str(stage)],cwd=project.root,stdout=out,stderr=err);observer=psutil.Process(process.pid)
        while process.poll() is None:
            try:
                peak=max(peak,observer.memory_info().rss);c=observer.cpu_times();cpu=c.user+c.system
            except psutil.Error:pass
            out.flush();pos=out.tell();out.seek(0);data=out.read();out.seek(pos)
            frames=re.findall(r'^frame=\s*(\d+)',data,re.M)
            if frames and int(frames[-1])>frame:frame=int(frames[-1]);last=time.monotonic()
            if psutil.virtual_memory().available<384*1024**2:reason='RAM safety threshold'
            elif time.monotonic()-last>90:reason='No frame progress for 90 seconds'
            elif time.monotonic()-start>900:reason='Render exceeded 15 minutes'
            if reason:
                process.terminate()
                try:process.wait(timeout=10)
                except subprocess.TimeoutExpired:process.kill();process.wait()
                break
            time.sleep(.25)
    metrics={'wall_seconds':round(time.monotonic()-start,3),'peak_rss_sampled_bytes':peak,'cpu_seconds_sampled':round(cpu,3),'last_frame':frame,'watchdog_reason':reason,'exit_code':process.returncode}
    atomic_json(project.root/'production/music-render.metrics.json',metrics)
    if process.returncode or reason:raise RuntimeError('FFmpeg render failed/stalled; logs retained')
    outinfo=media.metadata(stage);stream=next(s for s in outinfo['streams'] if s['codec_type']=='video')
    from fractions import Fraction
    expected=round_half_up(Fraction(value['duration_us']*fps['num'],1_000_000*fps['den']))
    if (stream['width'],stream['height'],int(stream['nb_read_frames']))!=(w,h,expected):raise ValueError('Output profile mismatch')
    media.command('ffmpeg',['-nostdin','-v','error','-xerror','-i',stage,'-map','0:v','-map','0:a','-f','null','-'])
    stage.rename(output)
    stage.parent.rmdir()
    source_dimensions=[[record[3]['width'],record[3]['height']] for record in visual_records]
    motions=[shot['params'].get('motion','intentional-still' if record[1].suffix.lower() in ('.png','.jpg','.jpeg','.webp') else 'source-motion')
             for shot,record in zip(visual,visual_records)]
    receipt={'revision':state['current_revision'],'sha256':digest(output),'output':output.relative_to(project.root).as_posix(),
             'source_sha256':digest(source),'mix_sha256':digest(music),'mix_path':music.relative_to(project.root).as_posix(),'caption_sha256':digest(cap),'timeline_sha256':digest(project.root/'production/timeline.json'),
             'width':w,'height':h,'fps':fps_text,'frames':expected,'created_at':utc(),'destination':destination,
             'source_dimensions':source_dimensions[0] if len(source_dimensions)==1 else source_dimensions,
             'source_scaled':any(m=='ken-burns' for m in motions),
             'scene_source_sha256':[record['sha256'] for record in scene_plan['scenes']] if scene_plan else [digest(source)],
             'resolution_upscaled':False,'canvas_fit':fit,
             'standard_profile_dimensions':list(standard),'user_approved_output_override':waiver,
             'gate_a_hash':project.gate_hash('A'),'gate_b_hash':project.gate_hash('B'),'native_profile':True,
             'render_key':render_key,'inputs':inputs,
             'metrics':metrics,'scene_cache_hits':scene_cache_hits,
             'limitations':['Manual listening, visual review, and Gate C required.','Line timing is not verified word-level karaoke.']}
    atomic_json(output.with_suffix('.render.json'),receipt)
    return output
