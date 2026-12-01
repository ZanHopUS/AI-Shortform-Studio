"""Compile a gap-free sequence of verified native-size shots into an FFmpeg graph."""
from tools.adapters import media
from tools.common import relative
from tools.workflows.music.effects import STYLE_FILTERS

def compile_sequence(project_root, elements, *, width, height, fps):
    if not elements:raise ValueError('At least one video element is required')
    ordered=sorted(elements,key=lambda x:x['start_us'])
    if ordered[0]['start_us']!=0 or ordered[-1]['end_us']<=0:
        raise ValueError('Video sequence must begin at timeline zero')
    for left,right in zip(ordered,ordered[1:]):
        if left['end_us']!=right['start_us']:
            raise ValueError('Unintended gap/overlap in video sequence')
    fps_text=f'{fps["num"]}/{fps["den"]}';args=[];filters=[];labels=[];records=[]
    for i,item in enumerate(ordered):
        path=relative(project_root,item['source']);duration=(item['end_us']-item['start_us'])/1e6
        info=media.metadata(path);stream=next((s for s in info['streams'] if s['codec_type']=='video'),None)
        if not stream:raise ValueError('Each video timeline element needs a video/image stream')
        if (stream['width'],stream['height'])!=(width,height):
            raise ValueError('Multi-shot native renderer requires source dimensions to match the approved output; no implicit resize')
        is_image=path.suffix.lower() in ('.png','.jpg','.jpeg','.webp')
        source_start=item['source_start_us']/1e6
        if is_image and item['source_start_us']!=0:raise ValueError('Still image source offset must be zero')
        if not is_image and float(info['format']['duration'])+0.001<source_start+duration:
            raise ValueError('Video source interval is shorter than its timeline element')
        motion=item['params'].get('motion','intentional-still' if is_image else 'source-motion')
        if motion not in ('intentional-still','ken-burns','source-motion') or (motion=='source-motion' and is_image):
            raise ValueError('Unsupported motion primitive for source type')
        if is_image:args+=['-loop','1','-framerate',fps_text,'-t',f'{duration:.6f}','-i',path]
        else:
            if source_start:args+=['-ss',f'{source_start:.6f}']
            args+=['-t',f'{duration:.6f}','-i',path]
        chain=f'[{i}:v]trim=duration={duration:.6f},setpts=PTS-STARTPTS,fps={fps_text},setsar=1'
        if motion=='ken-burns':chain+=f",zoompan=z='min(zoom+0.0001,1.04)':d=1:s={width}x{height}:fps={fps_text}"
        style=item['params'].get('visual_style','S07')
        if style not in STYLE_FILTERS:raise ValueError('Unknown visual style')
        if STYLE_FILTERS[style]:chain+=','+STYLE_FILTERS[style]
        transition=item['params'].get('transition','cut')
        if transition=='TR01':transition='fade-through-black'
        if transition not in ('cut','fade-through-black'):raise ValueError('Transition is not implemented by the native renderer')
        automatic_fade=.18 if transition=='fade-through-black' else 0
        fade_in=item['params'].get('fade_in_us',automatic_fade)/1e6
        fade_out=item['params'].get('fade_out_us',automatic_fade)/1e6
        if fade_in<0 or fade_out<0 or fade_in+fade_out>min(duration,.8):
            raise ValueError('Scene fades exceed the supported non-overlapping range')
        if fade_in:chain+=f',fade=t=in:st=0:d={fade_in:.6f}'
        if fade_out:chain+=f',fade=t=out:st={duration-fade_out:.6f}:d={fade_out:.6f}'
        label=f'v{i}';chain+=f'[{label}]';filters.append(chain);labels.append(f'[{label}]')
        records.append({'source':item['source'],'sha256':info['input_sha256'],'source_dimensions':[stream['width'],stream['height']],
            'start_us':item['start_us'],'end_us':item['end_us'],'source_start_us':item['source_start_us'],
            'motion':motion,'style':style,'transition':transition,
            'fade_in_us':int(fade_in*1e6),'fade_out_us':int(fade_out*1e6)})
    filters.append(''.join(labels)+f'concat=n={len(labels)}:v=1:a=0,format=yuv420p[sequence]')
    return {'input_args':args,'filter_complex':';'.join(filters),'output_label':'sequence','scenes':records,
        'duration_us':ordered[-1]['end_us']}
