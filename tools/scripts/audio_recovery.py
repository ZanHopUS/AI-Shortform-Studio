"""Remux a production-only narration revision without rerendering pictures."""
import argparse
import hashlib
import shutil
from tools.common import atomic_json, canonical, digest, relative, utc
from tools.adapters import media
from tools.adapters.audio import active_mix
from tools.scripts.mvp_export import checked_preview, package
from tools.scripts.workspace import Project


def video_stream_hash(path):
    return media.command('ffmpeg',['-nostdin','-v','error','-i',path,'-map','0:v:0',
                                   '-c:v','copy','-f','hash','-hash','sha256','-']).strip()


def recover(project, suffix, old_mix):
    original, prior, source, _, duration, fps = checked_preview(project,suffix,prior_audio_mix=old_mix)
    revision=project.data()['current_revision']
    mix=active_mix(project)
    target=project.root/'preview'/f'preview-audio-r{revision}.mp4'
    new_source=project.root/'production'/f'hyperframes-preview-audio-r{revision}'
    if target.exists() or new_source.exists():
        raise FileExistsError('Recovery output already exists; preserve it')
    # Preserve the exact approved image sources while recording the new mix.
    shutil.copytree(source,new_source)
    shutil.copyfile(mix,new_source/'assets/mix.wav')
    media.command('ffmpeg',['-nostdin','-n','-i',original,'-i',mix,'-map','0:v:0','-map','1:a:0',
                            '-c:v','copy','-c:a','aac','-ar','48000','-b:a','192k',target])
    original_hash=video_stream_hash(original);new_hash=video_stream_hash(target)
    if original_hash != new_hash:raise ValueError('Video bitstream changed during remux')
    inputs={'scenes':prior['scene_keys'],'captions':digest(new_source/'compositions/captions.html'),
            'root':digest(new_source/'index.html'),'mix':digest(mix),'cli':'0.9.106','profile':'preview'}
    receipt={**prior,'project_revision':revision,'folder':new_source.relative_to(project.root).as_posix(),
             'render_key':hashlib.sha256(canonical(inputs).encode()).hexdigest(),
             'sha256':digest(target),'output':target.relative_to(project.root).as_posix(),
             'derived_from_sha256':digest(original),'video_stream_sha256':new_hash,
             'operation':'FFmpeg video stream copy with new local narration mix','created_at':utc()}
    atomic_json(target.with_suffix('.render.json'),receipt)
    folder=package(project,f'-audio-r{revision}')
    return folder


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('project');parser.add_argument('--suffix',required=True)
    parser.add_argument('--old-mix',required=True)
    args=parser.parse_args();print(recover(Project(args.project),args.suffix,args.old_mix))
