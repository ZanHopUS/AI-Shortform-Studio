"""Prepare a reviewable Unified Timeline and drive existing Music lifecycle steps."""
from pathlib import Path

from tools.adapters import media
from tools.common import atomic_json, digest, read_json, relative
from tools.validators.contracts import validate
from tools.validators.timeline import timeline
from tools.workflows.music.analysis import require_rights
from tools.workflows.music.core import sync_manifest


def route_for(*, template=None, finishing=False, private=False):
    eligible = bool(template and template.get('free_verified') is True
                    and template.get('rights_verified') is True and template.get('selected_by_user') is True
                    and template.get('evidence') and template.get('page_url'))
    if private:
        return {'route':'custom','reason':'Local-only media', 'engine':'ffmpeg', 'next':'studio'}
    if eligible and not finishing:
        return {'route':'template','reason':'Selected template with recorded cost and rights review',
                'engine':None,'next':'user applies template and exports in CapCut'}
    if finishing:
        return {'route':'hybrid','reason':'Local composition with optional native finishing',
                'engine':'ffmpeg','next':'studio then manual CapCut import'}
    return {'route':'custom','reason':'Deterministic local composition','engine':'ffmpeg','next':'studio'}


def route_handoff(project, route_inputs, *, destination):
    """Describe an actual handoff, retaining licensed inputs and provider boundaries."""
    from tools.workflows.music.intake import public_url
    route=route_for(template=route_inputs.get('template'),finishing=route_inputs.get('finishing',False),
                    private=route_inputs.get('private',False))
    state=project.data()
    if state.get('workflow')!='music':
        raise ValueError('Music project required')
    selected=[]
    for asset in read_json(project.root/'assets.json')['assets']:
        require_rights(project,asset['id'],destination)
        if digest(relative(project.root,asset['path']))!=asset['sha256']:
            raise ValueError(f"Asset checksum mismatch: {asset['id']}")
        selected.append(asset)
    plan={**route,'destination':destination,'revision':state['current_revision'],'assets':selected,
          'studio_authority':'production/timeline.json'}
    if route['route']=='template':
        template=route_inputs['template']
        plan['template']={'page_url':public_url(template['page_url']),'evidence':template['evidence']}
        plan['user_actions']=['Open the approved template, replace media and review the edit.',
                              'Export to a local file for Studio technical and platform QA.']
    if route['route']=='hybrid':
        plan['user_actions']=['Import the Studio MP4, WAV and SRT into CapCut.',
                              'Keep the editable Studio source separate and export a review copy.']
    plan['collaborative_editing']=['Fetch the current cloud snapshot and compare its base.',
        'Preserve user changes, apply supported text operations, then read the saved snapshot.',
        'Stop on stale version or conflict.']
    target=project.root/'production/capcut'/f"handoff-plan-r{state['current_revision']}.json"
    if target.exists() and read_json(target)!=plan:
        raise FileExistsError('Preserve previous handoff plan and revise the project explicitly')
    atomic_json(target,plan)
    return {'path':str(target),**route}


def prepare(project, recipe, *, destination):
    """Build the draft plan before human approval. Repeating the same plan is safe."""
    state = project.data()
    if state.get('workflow') != 'music':
        raise ValueError('Music project required')
    if state['state'] not in ('DRAFT','ANALYZING','CREATIVE_REVIEW'):
        raise ValueError('Start a content revision before replacing the creative plan')
    if any(a['revision'] == state['current_revision'] for a in state['approvals']):
        raise ValueError('An approved creative scope must be revised explicitly')
    music_path = project.root/'music/music.json'
    timeline_path = project.root/'production/timeline.json'
    config, value = read_json(music_path), read_json(timeline_path)
    duration = value['duration_us']
    assets = {entry['id']:entry for entry in read_json(project.root/'assets.json')['assets']}
    metadata_by_id = {}

    def source(asset_id, stream_kind):
        require_rights(project,asset_id,destination)
        asset = assets[asset_id]
        path = relative(project.root,asset['path'])
        if asset_id not in metadata_by_id:
            metadata_by_id[asset_id] = media.metadata(path,count_frames=False)
        info = metadata_by_id[asset_id]
        if info['input_sha256'] != asset['sha256']:
            raise ValueError('Asset checksum mismatch')
        stream = next((item for item in info['streams'] if item['codec_type']==stream_kind),None)
        if not stream:
            raise ValueError(f'Asset lacks {stream_kind}: {asset_id}')
        return asset['path'], stream, float(info['format'].get('duration',0))

    def element(ident, start, end, *, path=None, offset=0, params=None):
        result = {'id':ident,'start_us':start,'end_us':end,'source_start_us':offset,
                  'speed_num':1,'speed_den':1,'dependencies':[],'params':params or {}}
        if path:
            result['source'] = path
        return result

    song = recipe['song']
    song_start = song.get('start_us',0)
    song_path, _, song_duration = source(song['asset_id'],'audio')
    if song_start < 0 or song_start+duration > round(song_duration*1_000_000):
        raise ValueError('Song excerpt is outside source duration')
    config['track'] = {'asset_id':song['asset_id'],'start_us':song_start,'end_us':song_start+duration,
                       'fade_in_us':song.get('fade_in_us',0),'fade_out_us':song.get('fade_out_us',0)}
    if config['track']['fade_in_us']+config['track']['fade_out_us']>duration:
        raise ValueError('Fades exceed excerpt duration')
    direction = recipe['creative_direction']
    config['creative_direction'] = direction
    if 'target_lufs' in recipe:
        config['target_lufs']=recipe['target_lufs']
    else:
        config.pop('target_lufs',None)
    if direction['route'] == 'template':
        raise ValueError('Template route is edited in CapCut. Use local intake for independent deliverables.')
    tracks = [t for t in value['tracks'] if t['kind']=='text']
    shots = []
    position = 0
    for index, shot in enumerate(recipe['shots'],1):
        path, stream, source_duration = source(shot['asset_id'],'video')
        dimensions = (stream['width'],stream['height'])
        if dimensions != (state['profile']['width'],state['profile']['height']):
            raise ValueError('Prepare visual sources at the selected output size before adding shots')
        end = position+shot['duration_us']
        offset = shot.get('source_start_us',0)
        still = Path(path).suffix.lower() in ('.png','.jpg','.jpeg','.webp')
        if not still and offset+shot['duration_us']>round(source_duration*1_000_000):
            raise ValueError('Shot exceeds the source duration')
        params = {'motion':'intentional-still' if still else 'source-motion',
                  **{k:shot[k] for k in ('visual_style','motion','transition','fade_in_us','fade_out_us','visual_fx') if k in shot}}
        shots.append(element(f'shot-{index}',position,end,path=path,offset=offset,params=params))
        position = end
    if not shots or position != duration:
        raise ValueError('Shots must exactly cover the timeline duration')
    tracks.append({'id':'video-main','kind':'video','elements':shots})
    tracks.append({'id':'audio-music','kind':'audio','elements':[
        element('music-main',0,duration,path=song_path,offset=song_start,params={'role':'music'})]})
    for index, clip in enumerate(recipe.get('audio',[]),1):
        path, _, seconds = source(clip['asset_id'],'audio')
        start, end = clip['start_us'],clip['end_us']
        offset = clip.get('source_start_us',0)
        if offset+end-start > round(seconds*1_000_000):
            raise ValueError('Audio clip exceeds source duration')
        params = {key:clip[key] for key in ('role','gain_db','fade_in_us','fade_out_us') if key in clip}
        if params.get('role') not in ('voice','narration','vocal','original','sfx'):
            raise ValueError('Extra audio requires a supported role other than the main music stem')
        tracks.append({'id':f'audio-extra-{index}','kind':'audio',
                       'elements':[element(f'audio-clip-{index}',start,end,path=path,offset=offset,params=params)]})
    beats = recipe.get('reviewed_beats_us',[])
    if beats:
        tracks.append({'id':'events-beats','kind':'event','elements':[
            element(f'beat-{index}',beat,min(duration,beat+50_000),params={'event':'beat'})
            for index,beat in enumerate(beats,1)]})
    if config['mode']=='M04':
        from tools.workflows.music.render import beat_accent
        beat_accent(tracks[-1]['elements'] if beats else [])
    value['tracks'] = tracks
    validate('music',config)
    timeline(value,project.root)
    atomic_json(music_path,config)
    atomic_json(timeline_path,value)
    sync_manifest(project)
    if state['state']=='DRAFT':
        project.transition('ANALYZING')
    if project.data()['state']=='ANALYZING':
        project.transition('CREATIVE_REVIEW')
    project.checkpoint('music-plan-prepared')
    return {'next':'gate-a','revision':state['current_revision'],'shots':len(shots),'route':direction['route']}


def advance(project, *, destination):
    """Run until the next human gate. Reuse immutable output on resume."""
    from tools.workflows.music.quality import package, verify_handoff
    from tools.workflows.music.render import render
    from tools.workflows.music.storyboard import generate

    data = project.data()
    if data.get('workflow') != 'music':
        raise ValueError('Music project required')
    status, revision = data['state'], data['current_revision']
    if status in ('DRAFT','ANALYZING'):
        return {'next':'prepare'}
    if status in ('APPROVED','EXPORTED','PUBLISHED','ARCHIVED'):
        project.require_approval('C')
        return {'next':'done','revision':revision}
    if status == 'CREATIVE_REVIEW':
        if not any(approval['gate']=='A' for approval in data['approvals']):
            return {'next':'gate-a','revision':revision}
        project.require_approval('A')
        project.transition('STORYBOARD_REVIEW')
        status = 'STORYBOARD_REVIEW'
    if status == 'STORYBOARD_REVIEW':
        project.require_approval('A')
        path = project.root/'creative'/f'storyboard-r{revision}.html'
        if not path.exists():
            path = generate(project)
        if not any(approval['gate']=='B' for approval in data['approvals']):
            return {'next':'gate-b','storyboard':str(path),'sha256':digest(path)}
        project.require_approval('B')
        project.transition('PRODUCING')
        status = 'PRODUCING'
    if status not in ('PRODUCING','REVIEWING','REVISING'):
        raise ValueError(f'Unsupported Music state: {status}')
    if status=='REVIEWING':
        project.require_approval('B')
        for receipt in sorted((project.root/'output').glob('mvp-music-*/handoff.json')):
            record=read_json(receipt)
            if (record.get('revision')==revision and record.get('destination')==destination
                    and record.get('technical_qa',{}).get('passed') is True
                    and verify_handoff(project,receipt.parent,record)):
                return _review_step(project,receipt.parent,revision)
    output = render(project,destination=destination)
    folder = package(project,output.relative_to(project.root).as_posix())
    if status != 'REVIEWING':
        project.transition('REVIEWING')
    return _review_step(project,folder,revision)


def _review_step(project,folder,revision):
    if any(approval['gate']=='C' for approval in project.data()['approvals']):
        project.require_approval('C')
        project.transition('APPROVED')
        return {'next':'done','revision':revision,'handoff':str(folder)}
    return {'next':'gate-c','revision':revision,'handoff':str(folder),'sha256':digest(folder/'video.mp4')}
