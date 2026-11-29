"""QA and package a verified Preview without rerendering its source."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

from tools.common import ROOT, atomic_json, canonical, digest, read_json, relative, settings, utc
from tools.adapters import media
from tools.adapters.audio import active_mix
from tools.scripts.production import caption_groups, scene_html, srt
from tools.scripts.workspace import Project
from tools.validators.contracts import validate
from tools.validators.media import validate_media


def checked_preview(project, suffix, *, prior_audio_mix=None):
    project.require_approval('B')
    if suffix and not __import__('re').fullmatch(r'-[a-zA-Z0-9-]+', suffix):
        raise ValueError('Invalid suffix')
    video = project.root / 'preview' / f'preview{suffix}.mp4'
    receipt = read_json(video.with_suffix('.render.json'))
    state = project.data()
    allowed_revision = state['current_revision']
    if prior_audio_mix is not None:
        history=state.get('revision_history',[])
        if not history or history[-1]['revision'] != allowed_revision or history[-1]['impact'] != 'production':
            raise ValueError('Prior audio source requires a production revision')
        allowed_revision-=1
    if receipt['profile'] != 'preview' or receipt['project_revision'] != allowed_revision or receipt['sha256'] != digest(video):
        raise ValueError('Preview revision or checksum mismatch')
    source = relative(project.root, receipt['folder'])
    mix = relative(project.root,prior_audio_mix) if prior_audio_mix is not None else active_mix(project)
    if digest(source/'assets/mix.wav') != digest(mix):
        raise ValueError('Preview mix changed')
    story = validate('storyboard', read_json(project.root/'creative/storyboard.json'))
    topic = validate('brief', read_json(project.root/'creative/brief.json'))['topic']
    override_path = project.root/'production/scene-overrides.json'
    overrides = read_json(override_path)['scenes'] if override_path.exists() else {}
    assets = {a['id']: a for a in read_json(project.root/'assets.json')['assets']}
    if set(receipt['scene_keys']) != {scene['id'] for scene in story['scenes']}:
        raise ValueError('Preview storyboard scene set changed')
    for name, dependency in [('motion.js', ROOT/'library/components/motion.js'),
        ('gsap.min.js', ROOT/'.tools/hyperframes/node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js')]:
        if digest(source/'assets'/name) != digest(dependency):
            raise ValueError('Preview dependency changed: '+name)
    for scene, key in receipt['scene_keys'].items():
        if not __import__('re').fullmatch(r'[a-zA-Z0-9_-]+', scene) or not __import__('re').fullmatch(r'[a-f0-9]{64}', key):
            raise ValueError('Invalid scene cache identifier')
        cache = relative(project.root, 'cache/scenes/'+key)
        item = cache/'scene.html'
        if (not item.is_file() or not (cache/'source.sha256').is_file() or
            (cache/'source.sha256').read_text() != digest(item) or
            digest(item) != digest(source/'compositions'/f'{scene}.html')):
            raise ValueError('Scene source cache mismatch: '+scene)
        spec = next(s for s in story['scenes'] if s['id'] == scene)
        spec = {**spec, **overrides.get(scene,{})}
        footage = None
        if spec.get('media_asset'):
            asset = assets[spec['media_asset']]
            origin = relative(project.root,asset['path'])
            if not asset['permission'] or not asset['license'] or digest(origin) != asset['sha256']:
                raise ValueError('Asset rights or checksum mismatch')
            footage = 'assets/'+asset['sha256'][:12]+origin.suffix
            if digest(relative(source,footage)) != asset['sha256']:
                raise ValueError('Preview footage checksum mismatch')
        if item.read_text(encoding='utf-8') != scene_html(spec,540,960,story['fps'],footage,topic):
            raise ValueError('Current scene differs from cached Preview: '+scene)
    inputs = {'scenes':receipt['scene_keys'], 'captions':digest(source/'compositions/captions.html'),
              'root':digest(source/'index.html'), 'mix':digest(mix), 'cli':'0.9.106', 'profile':'preview'}
    legacy = hashlib.sha256(canonical(inputs).encode()).hexdigest()
    inputs.update(render_options={'workers':1,'fps':30,'quality':'standard','browser_gpu':False},
                  chrome_sha256=digest(Path(settings()['chrome'])), media_versions=media.versions())
    current = hashlib.sha256(canonical(inputs).encode()).hexdigest()
    if receipt['render_key'] not in (legacy, current):
        raise ValueError('Preview source fingerprint mismatch')
    manifest = validate('manifest', read_json(project.root/'production/manifest.json'))
    if manifest['revision'] != state['current_revision']:
        raise ValueError('Manifest revision mismatch')
    fps = manifest['profile']['fps']
    duration = manifest['duration_frames']*fps['den']/fps['num']
    return video, receipt, source, mix, duration, f"{fps['num']}/{fps['den']}"


def package(project, suffix='', upscale=False):
    video, receipt, source, mix, duration, fps = checked_preview(project, suffix)
    qa = validate_media(video, width=540, height=960, fps=fps, seconds=duration, min_foreground_fraction=.02)
    if not qa['passed']:
        raise ValueError('Preview failed technical QA')
    label = '1080-upscaled' if upscale else '540-native-preview'
    out = project.root/'output'/('mvp-'+label+'-'+receipt['sha256'][:12])
    out.mkdir(parents=True, exist_ok=False)
    result = out/'video.mp4'
    if upscale:
        media.command('ffmpeg', ['-nostdin','-n','-i',video,'-vf','scale=1080:1920:flags=lanczos',
                                  '-c:v','libx264','-pix_fmt','yuv420p','-c:a','copy',result])
        output_qa = validate_media(result, width=1080, height=1920, fps=fps, seconds=duration, min_foreground_fraction=.02)
        if not output_qa['passed']:
            atomic_json(out/'FAILED-QA.json', output_qa)
            raise ValueError('Upscaled output failed technical QA; evidence retained')
    else:
        shutil.copyfile(video, result)
        output_qa = qa
    shutil.copyfile(mix, out/'mix.wav')
    story = read_json(project.root/'creative/storyboard.json')
    transcript = read_json(project.root/'creative/transcript.json')
    (out/'captions.srt').write_text(srt(caption_groups(transcript,story['fps'])),encoding='utf-8')
    with zipfile.ZipFile(out/'editable-source.zip','x',zipfile.ZIP_DEFLATED) as z:
        for name in ['index.html','hyperframes.json']:
            z.write(source/name,name)
        for directory in ['compositions','assets']:
            for item in (source/directory).iterdir():
                if item.is_file(): z.write(item,item.relative_to(source).as_posix())
        for name in ['brief','hooks','storyboard','style','transcript']:
            z.write(project.root/'creative'/f'{name}.json','creative/'+name+'.json')
        z.write(project.root/'assets.json','assets-rights.json')
        z.writestr('README.txt','Editable HyperFrames preview source; flattened MP4; Gate C pending. Local Arial required.\n')
    report = {'created_at':utc(),'revision':receipt['project_revision'],'render_key':receipt['render_key'],
              'source_sha256':digest(video),'source_resolution':'540x960','output_resolution':'1080x1920' if upscale else '540x960',
              'upscaled':upscale,'native_full_hd':False,'source_profile':'preview','status':'human-final-approval-pending',
              'technical_qa':output_qa,'files':{p.name:digest(p) for p in out.iterdir() if p.is_file()},
              'limitations':['Human must review and listen before Gate C.','CapCut MP4 is flattened.']}
    atomic_json(out/'handoff.json',report)
    return out


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('project');parser.add_argument('--suffix',default='');parser.add_argument('--upscale',action='store_true')
    args=parser.parse_args()
    print(json.dumps({'handoff':str(package(Project(args.project),args.suffix,args.upscale))},ensure_ascii=False))
