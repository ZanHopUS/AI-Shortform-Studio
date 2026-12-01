"""Compile a gap-free sequence of verified native-size shots into an FFmpeg graph."""
from tools.adapters import media
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from tools.common import atomic_json, canonical, digest, read_json, relative
from fractions import Fraction
from tools.validators.timeline import round_half_up
from tools.workflows.music.effects import STYLE_FILTERS

def compile_sequence(project_root, elements, *, width, height, fps):
    if not elements:raise ValueError('At least one video element is required')
    ordered=sorted(elements,key=lambda x:x['start_us'])
    if ordered[0]['start_us']!=0 or ordered[-1]['end_us']<=0:
        raise ValueError('Video sequence must begin at timeline zero')
    for left,right in zip(ordered,ordered[1:]):
        if left['end_us']!=right['start_us']:
            raise ValueError('Unintended gap/overlap in video sequence')
    fps_text=f'{fps["num"]}/{fps["den"]}';args=[];filters=[];labels=[];records=[];scenes=[]
    rate=Fraction(fps['num'],fps['den'])
    def frame(us):
        return round_half_up(us*rate/1_000_000)
    for i,item in enumerate(ordered):
        input_start=len(args)
        path=relative(project_root,item['source'])
        frames=frame(item['end_us'])-frame(item['start_us'])
        if frames<=0:raise ValueError('Scene shorter than one output frame')
        duration=float(frames/rate)
        info=media.metadata(path,count_frames=False);stream=next((s for s in info['streams'] if s['codec_type']=='video'),None)
        if not stream:raise ValueError('Each video timeline element needs a video/image stream')
        if (stream['width'],stream['height'])!=(width,height):
            raise ValueError('Multi-shot native renderer requires source dimensions to match the approved output; no implicit resize')
        is_image=path.suffix.lower() in ('.png','.jpg','.jpeg','.webp')
        source_start=item['source_start_us']/1e6
        if is_image and item['source_start_us']!=0:raise ValueError('Still image source offset must be zero')
        requested=(item['end_us']-item['start_us'])/1e6
        if not is_image and float(info['format']['duration'])+0.001<source_start+requested:
            raise ValueError('Video source interval is shorter than its timeline element')
        motion=item['params'].get('motion','intentional-still' if is_image else 'source-motion')
        if motion not in ('intentional-still','ken-burns','source-motion') or (motion=='source-motion' and is_image):
            raise ValueError('Unsupported motion primitive for source type')
        if is_image:args+=['-loop','1','-framerate',fps_text,'-t',f'{duration:.6f}','-i',path]
        else:
            if source_start:args+=['-ss',f'{source_start:.6f}']
            args+=['-t',f'{duration+float(1/rate):.6f}','-i',path]
        chain=f'[{i}:v]setpts=PTS-STARTPTS,fps={fps_text},tpad=stop=1:stop_mode=clone,trim=end_frame={frames},setsar=1'
        if motion=='ken-burns':chain+=f",zoompan=z='min(zoom+0.0001,1.04)':d=1:s={width}x{height}:fps={fps_text}"
        style=item['params'].get('visual_style','S07')
        if style not in STYLE_FILTERS:raise ValueError('Unknown visual style')
        if STYLE_FILTERS[style]:chain+=','+STYLE_FILTERS[style]
        effects=item['params'].get('visual_fx',[])
        if not isinstance(effects,list) or len(effects)>2:
            raise ValueError('Visual effects must be a list of up to two known primitives')
        for effect in effects:
            if effect.get('type')=='vignette':
                strength=effect.get('angle',0.35)
                if isinstance(strength,bool) or not isinstance(strength,(float,int)) or not .1<=strength<=.7:
                    raise ValueError('Vignette angle must be between 0.1 and 0.7')
                chain+=f',vignette=angle={strength:.3f}'
            else:
                raise ValueError('Unverified visual effect')
        transition=item['params'].get('transition','cut')
        if transition=='TR01':transition='fade-through-black'
        if transition not in ('cut','fade-through-black'):raise ValueError('Transition is not implemented by the native renderer')
        automatic_fade=min(180_000,int(duration*500_000)) if transition=='fade-through-black' else 0
        fade_in=item['params'].get('fade_in_us',automatic_fade)/1e6
        fade_out=item['params'].get('fade_out_us',automatic_fade)/1e6
        if fade_in<0 or fade_out<0 or fade_in+fade_out>min(duration,.8):
            raise ValueError('Scene fades exceed the supported non-overlapping range')
        if fade_in:chain+=f',fade=t=in:st=0:d={fade_in:.6f}'
        if fade_out:chain+=f',fade=t=out:st={duration-fade_out:.6f}:d={fade_out:.6f}'
        label=f'v{i}';chain+=f'[{label}]';filters.append(chain);labels.append(f'[{label}]')
        records.append({'source':item['source'],'sha256':info['input_sha256'],'source_dimensions':[stream['width'],stream['height']],
            'start_us':item['start_us'],'end_us':item['end_us'],'source_start_us':item['source_start_us'],
            'motion':motion,'style':style,'visual_fx':effects,'transition':transition,'frames':frames,
            'fade_in_us':int(fade_in*1e6),'fade_out_us':int(fade_out*1e6)})
        scenes.append({'input_args':args[input_start:],'filter':chain.removeprefix(f'[{i}:v]').removesuffix(f'[{label}]'),
                       'record':records[-1]})
    filters.append(''.join(labels)+f'concat=n={len(labels)}:v=1:a=0,format=yuv420p[sequence]')
    return {'input_args':args,'filter_complex':';'.join(filters),'output_label':'sequence','scenes':records,
        'scene_jobs':scenes,
        'duration_us':ordered[-1]['end_us']}


def materialize_scenes(project_root, jobs, *, fps):
    """Render scene pixels losslessly, reusing only checksum-verified cache entries."""
    root=project_root/'cache/music-scenes'
    root.mkdir(parents=True,exist_ok=True)
    version=media.versions()['ffmpeg']
    renderer=digest(Path(__file__))
    inputs, labels, hits = [], [], []
    fps_text=f'{fps["num"]}/{fps["den"]}'
    for index, job in enumerate(jobs):
        fingerprint={'source_sha256':job['record']['sha256'], 'source_start_us':job['record']['source_start_us'],
                     'filter':job['filter'],'frames':job['record']['frames'],'ffmpeg':version,'implementation':renderer}
        key=hashlib.sha256(canonical(fingerprint).encode()).hexdigest()
        target=root/f'{key}.mp4'
        receipt=target.with_suffix('.json')
        hit=False
        try:
            hit=target.is_file() and read_json(receipt)=={'inputs':fingerprint,'sha256':digest(target)}
        except (OSError, ValueError):
            pass
        if not hit:
            with TemporaryDirectory(dir=root) as folder:
                stage=Path(folder)/'scene.mp4'
                media.command('ffmpeg',['-nostdin','-n',*job['input_args'],'-map','0:v:0','-an',
                    '-vf',job['filter'], '-frames:v',job['record']['frames'],'-r',fps_text,
                    '-filter_threads',1,'-c:v','libx264','-preset','ultrafast','-crf',0,
                    '-threads',1,'-pix_fmt','yuv420p',stage])
                info=media.metadata(stage)
                stream=next(stream for stream in info['streams'] if stream['codec_type']=='video')
                if int(stream['nb_read_frames'])!=job['record']['frames']:
                    raise ValueError('Scene cache output frame count differs from timeline')
                stage.replace(target)
                atomic_json(receipt,{'inputs':fingerprint,'sha256':info['input_sha256']})
        inputs.extend(('-i',str(target)))
        labels.append(f'[{index}:v]')
        hits.append(hit)
    graph=''.join(labels)+f'concat=n={len(labels)}:v=1:a=0,format=yuv420p[sequence]'
    return inputs, graph, hits
