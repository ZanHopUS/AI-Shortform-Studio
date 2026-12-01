"""Initialize Music contracts without migrating existing Knowledge projects."""
from tools.common import atomic_json, read_json
from tools.scripts.workspace import Project
from tools.validators.contracts import validate
from tools.validators.timeline import timeline
from tools.validators.timeline import round_half_up
from fractions import Fraction
import hashlib

PROFILES={'9:16':(1080,1920),'16:9':(1920,1080),'1:1':(1080,1080),'4:5':(1080,1350)}


def initialize(name, *, mode='M02', workflow_mode='Balanced', profile='9:16', fps=30, duration_us=20_000_000, base=None):
    if profile not in PROFILES or mode not in ('M01','M02','M03','M04','M05') or workflow_mode not in ('Quick','Balanced','Creative Pro') or fps not in (30,60) or duration_us<=0:
        raise ValueError('Invalid music configuration')
    p=Project.create(name,base)
    state=p.data();state['workflow']='music';state['profile']['width'],state['profile']['height']=PROFILES[profile]
    state['profile']['fps']={'num':fps,'den':1}
    state['timeline_authority']={'engine':'ffmpeg','composition':'production/timeline.json'}
    manifest=read_json(p.root/'production/manifest.json');manifest['profile']=state['profile']
    music={'schema_version':'1.0','project_id':name,'revision':1,'mode':mode,'workflow_mode':workflow_mode,'profile':profile,'rights':[]}
    value={'schema_version':'2.0','project_id':name,'revision':1,'workflow':'music','timebase':'microseconds',
           'fps':state['profile']['fps'],'duration_us':duration_us,'tracks':[]}
    validate('music',music);timeline(value,p.root)
    atomic_json(p.root/'music/music.json',music);atomic_json(p.root/'production/timeline.json',value)
    atomic_json(p.root/'music/lyrics.json',{'schema_version':'1.0','project_id':name,'revision':1,
        'language':'und','source':'input/none','segments':[]})
    atomic_json(p.root/'production/manifest.json',manifest);p._save(state);p.checkpoint('music-initialized')
    return p


def sync_manifest(project):
    """Derive the legacy v1 manifest; the v2 timeline remains authoritative."""
    state=project.data();value=timeline(read_json(project.root/'production/timeline.json'),project.root)
    if state.get('workflow')!='music' or value['revision']!=state['current_revision']:
        raise ValueError('Music timeline identity/revision mismatch')
    fps=value['fps']
    def frame(us):return round_half_up(Fraction(us*fps['num'],1_000_000*fps['den']))
    assets=read_json(project.root/'assets.json')['assets'];lookup={a['path']:a['id'] for a in assets}
    scenes=[];audio=[];captions=[];used=set()
    for track in value['tracks']:
        for item in track['elements']:
            start,end=frame(item['start_us']),frame(item['end_us'])
            if end<=start:raise ValueError('Timeline element shorter than one output frame')
            source=item.get('source');asset=lookup.get(source)
            if source and not asset:raise ValueError('Manifest source missing from asset ledger')
            if asset:used.add(asset)
            canvas=item['params'].get('canvas_source')
            canvas_asset=lookup.get(canvas) if canvas else None
            if canvas and not canvas_asset:raise ValueError('Canvas missing from asset ledger')
            if canvas_asset:used.add(canvas_asset)
            if track['kind']=='video':scenes.append({'id':item['id'],'version':state['scene_versions'].get(item['id'],1),'start_frame':start,'duration_frames':end-start,'source':source,'engine':'ffmpeg','dependencies':[],'asset_ids':[x for x in (asset,canvas_asset) if x]})
            elif track['kind']=='audio':audio.append({'id':item['id'],'source':source,'start_frame':start,'duration_frames':end-start,'gain_db':0})
            elif track['kind']=='text':captions.append({'text':item['params']['text'],'start_frame':start,'end_frame':end})
    result={'schema_version':'1.0','project_id':state['id'],'revision':state['current_revision'],'profile':state['profile'],
            'duration_frames':frame(value['duration_us']),'scenes':scenes,'audio_tracks':audio,'captions':captions,'asset_ids':sorted(used)}
    validate('manifest',result);atomic_json(project.root/'production/manifest.json',result)
    return result


def from_legacy(manifest, root, workflow='knowledge'):
    """Non-mutating v1 import; absent legacy source offsets are flagged as assumptions."""
    validate('manifest',manifest)
    if workflow not in ('music','knowledge','chess') or manifest['duration_frames']<=0:
        raise ValueError('Nonempty supported legacy timeline required')
    from tools.validators.timeline import frame_us
    fps=manifest['profile']['fps']
    def ident(prefix,value):return prefix+hashlib.sha256(str(value).encode()).hexdigest()[:16]
    def element(prefix,source_id,start,duration,source,params):
        entry={'id':ident(prefix,source_id),'start_us':frame_us(start,fps),'end_us':frame_us(start+duration,fps),
               'source_start_us':0,'speed_num':1,'speed_den':1,'dependencies':[],
               'params':{**params,'legacy_source_offset':'assumed_zero; verify before production'}}
        if source:entry['source']=source
        return entry
    tracks=[]
    scenes=[element('lv-',s['id'],s['start_frame'],s['duration_frames'],s['source'],
                    {'legacy_id':s['id'],'legacy_engine':s['engine'],'legacy_version':s['version'],
                     'legacy_dependencies':s['dependencies'],'legacy_asset_ids':s['asset_ids']}) for s in manifest['scenes']]
    if scenes:tracks.append({'id':'legacy-video','kind':'video','elements':scenes})
    for i,a in enumerate(manifest['audio_tracks']):
        tracks.append({'id':f'legacy-audio-{i+1}','kind':'audio','elements':[element('la-',a['id'],a['start_frame'],a['duration_frames'],a['source'],{'legacy_id':a['id'],'gain_db':a['gain_db']})]})
    for i,c in enumerate(manifest['captions']):
        tracks.append({'id':f'legacy-text-{i+1}','kind':'text','elements':[element('lt-',i,c['start_frame'],c['end_frame']-c['start_frame'],None,{'text':c['text']})]})
    value={'schema_version':'2.0','project_id':manifest['project_id'],'revision':manifest['revision'],'workflow':workflow,
           'timebase':'microseconds','fps':fps,'duration_us':frame_us(manifest['duration_frames'],fps),'tracks':tracks}
    return timeline(value,root)
