"""P2 JSON filesystem contracts, immutable checkpoints and recoverable views.

Single writer. checkpoint pointer is authoritative; resume repairs interrupted
materialization. Snapshots include only managed JSON, never original media.
"""
import argparse
import copy
from pathlib import Path
import re
import uuid
from tools.common import ROOT, atomic_json, canonical, read_json, relative, settings, utc
from tools.validators.contracts import validate

DIRECTORIES = ['input','references','analysis','creative','production/scenes',
    'production/audio','production/captions','production/hyperframes','production/capcut',
    'preview','revisions','reviews','output','analytics','cache','usage']
STATES = {
    'DRAFT': ['ANALYZING'], 'ANALYZING': ['CREATIVE_REVIEW'],
    'CREATIVE_REVIEW': ['STORYBOARD_REVIEW'], 'STORYBOARD_REVIEW': ['PRODUCING'],
    'PRODUCING': ['REVIEWING'], 'REVIEWING': ['REVISING','APPROVED'],
    'REVISING': ['REVIEWING'], 'APPROVED': ['EXPORTED'], 'EXPORTED': ['PUBLISHED'],
    'PUBLISHED': ['ARCHIVED'], 'ARCHIVED': []}
MANAGED = {'project.json':'project', 'production/manifest.json':'manifest',
    'assets.json':'assets', 'creative/hooks.json':'hooks', 'creative/style.json':'style',
    'analysis/summary.json':'summary', 'reviews/report.json':'review',
    'analytics/metrics.json':'analytics','creative/brief.json':'brief',
    'creative/storyboard.json':'storyboard','creative/transcript.json':'transcript',
    'production/scene-overrides.json':'overrides', 'music/music.json':'music',
    'production/timeline.json':'timeline','music/lyrics.json':'lyrics','music/translation.json':'lyrics'}
MUSIC_MANAGED={'music/music.json','production/timeline.json','music/lyrics.json','music/translation.json'}

IMPACTS = {'content': {'A','B','C'}, 'storyboard': {'B','C'},
           'production': {'C'}, 'metadata': set()}

def apply_impact(data, impact, reason):
    if impact not in IMPACTS: raise ValueError('Unknown revision impact')
    old=data['current_revision']
    data['current_revision']+=1
    kept=[]
    for approval in data['approvals']:
        if approval['gate'] not in IMPACTS[impact] and approval['revision']==old:
            kept.append({**approval,'revision':data['current_revision'],
                'carried_from_revision':approval.get('carried_from_revision',old)})
    data['approvals']=kept
    data.setdefault('revision_history',[]).append({'revision':data['current_revision'],
        'impact':impact,'reason':reason,'at':utc()})
    gates={a['gate'] for a in kept}
    if data['state'] not in ('DRAFT','ANALYZING'):
        if 'A' not in gates:data['state']='CREATIVE_REVIEW'
        elif 'B' not in gates:data['state']='STORYBOARD_REVIEW'
        elif impact!='metadata':data['state']='PRODUCING'

def project_paths(root, item):
    if isinstance(item,dict):
        for key,value in item.items():
            if key in ('path','source','raw_result','composition') and value is not None:
                relative(root,value)
            elif key=='dependencies':
                for path in value:relative(root,path)
            project_paths(root,value)
    elif isinstance(item,list):
        for value in item:project_paths(root,value)

class Project:
    def __init__(self, name, base=None):
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,62}', name):
            raise ValueError('Use a lowercase portable project ID')
        self.root = relative(base or relative(ROOT, settings()['projects_dir']), name)

    @classmethod
    def create(cls, name, base=None):
        self = cls(name, base)
        self.root.mkdir(parents=True, exist_ok=False)
        for directory in DIRECTORIES:
            relative(self.root, directory).mkdir(parents=True, exist_ok=True)
        profile = {'width':1080,'height':1920,'fps':{'num':30,'den':1},'sample_rate':48000}
        atomic_json(self.root/'project.json', {
            'schema_version':'1.0','id':name,'created_at':utc(),'updated_at':utc(),
            'state':'DRAFT','current_revision':1,'route':'hyperframes-first',
            'timeline_authority':{'engine':'hyperframes','composition':'production/hyperframes/index.html'},
            'approvals':[], 'profile':profile,'outputs':[], 'scene_versions':{}, 'export_version':0})
        atomic_json(self.root/'production/manifest.json', {
            'schema_version':'1.0','project_id':name,'revision':1,'profile':profile,
            'duration_frames':0,'scenes':[],'audio_tracks':[],'captions':[],'asset_ids':[]})
        atomic_json(self.root/'assets.json', {'schema_version':'1.0','assets':[]})
        self.checkpoint('initialized')
        return self

    def data(self):
        return validate('project', read_json(self.root/'project.json'))

    def _save(self, data):
        data['updated_at'] = utc()
        validate('project', data)
        atomic_json(self.root/'project.json', data)

    def gate_hash(self, gate):
        import hashlib
        scopes={'A':['creative/brief.json','creative/hooks.json'],
                'B':['creative/storyboard.json','creative/style.json','creative/transcript.json'],
                'C':['production/manifest.json']}
        if self.data().get('workflow')=='music':
            scopes['A']+=['music/music.json','assets.json']
            scopes['B']+=['production/timeline.json','music/lyrics.json','music/translation.json']
            scopes['C']+=['production/timeline.json','music/music.json','music/lyrics.json','music/translation.json','assets.json']
        documents={}
        for name in scopes[gate]:
            path=relative(self.root,name)
            if path.exists():
                value=read_json(path)
                documents[name]={k:v for k,v in value.items() if k not in ('revision','approval','updated_at')}
        return hashlib.sha256(canonical(documents).encode()).hexdigest()

    def require_approval(self, gate):
        p=self.data()
        self._check_music_assets(p)
        gates={'A':['A'],'B':['A','B'],'C':['A','B','C']}[gate]
        for required in gates:
            matches=[a for a in p['approvals'] if a['gate']==required and a['revision']==p['current_revision'] and
                       a.get('scope_hash',self.gate_hash(required))==self.gate_hash(required)]
            if not matches:
                raise ValueError('Missing/stale approval '+required)
            if required == 'C':
                from tools.common import digest
                valid=False
                for approval in matches:
                    try:
                        folder=relative(self.root,approval['handoff'])
                        record=read_json(folder/'handoff.json')
                        valid=(record['revision']==p['current_revision'] and record['technical_qa']['passed'] is True and
                               digest(folder/'video.mp4')==approval['output_sha256']==record['files']['video.mp4'])
                        if valid and approval.get('handoff_sha256'):
                            valid=digest(folder/'handoff.json')==approval['handoff_sha256']
                        if valid and p.get('workflow')=='music':
                            from tools.workflows.music.quality import verify_handoff
                            valid=verify_handoff(self,folder,record)
                    except (KeyError,ValueError,OSError):valid=False
                    if valid:break
                if not valid:raise ValueError('Approved output is missing or modified')

    def _check_music_assets(self, data):
        if data.get('workflow')!='music':return
        from tools.common import digest
        for asset in read_json(self.root/'assets.json')['assets']:
            if digest(relative(self.root,asset['path']))!=asset['sha256']:
                raise ValueError('Music asset changed after approval: '+asset['id'])
        for name in ('music/lyrics.json','music/translation.json'):
            lyric_path=self.root/name
            if lyric_path.exists():
                lyrics=read_json(lyric_path)
                if lyrics.get('source_sha256') and digest(relative(self.root,lyrics['source']))!=lyrics['source_sha256']:
                    raise ValueError('Lyrics source changed after approval')

    def checkpoint(self, label):
        documents = {}
        workflow=self.data().get('workflow')
        for name, kind in MANAGED.items():
            if name in MUSIC_MANAGED and workflow!='music':continue
            path = relative(self.root, name)
            if path.exists():
                documents[name] = validate(kind, read_json(path))
                project_paths(self.root,documents[name])
        p = documents['project.json']
        if p['id']!=self.root.name or documents['production/manifest.json']['project_id']!=p['id']:
            raise ValueError('Project/manifest identity mismatch')
        if documents['production/manifest.json']['revision'] != p['current_revision']:
            raise ValueError('Project/manifest revision mismatch')
        if documents['production/manifest.json']['profile'] != p['profile']:
            raise ValueError('Project/manifest profile mismatch')
        if p.get('workflow')=='music':
            from tools.validators.timeline import timeline
            if not {'music/music.json','production/timeline.json'}.issubset(documents):raise ValueError('Music contracts missing')
            for name in ('music/music.json','production/timeline.json'):
                if documents[name]['project_id']!=p['id'] or documents[name]['revision']!=p['current_revision']:
                    raise ValueError('Music project/revision mismatch')
            timeline(documents['production/timeline.json'],self.root)
            for name in ('music/lyrics.json','music/translation.json'):
              if name in documents:
                from tools.workflows.music.lyrics import check
                lyrics=documents[name]
                if lyrics['project_id']!=p['id'] or lyrics['revision']!=p['current_revision']:raise ValueError('Lyrics project/revision mismatch')
                check(lyrics)
        identifier = 'cp-' + uuid.uuid4().hex
        import hashlib
        hashes = {name:hashlib.sha256(canonical(v).encode()).hexdigest() for name,v in documents.items()}
        snapshot = {'id':identifier,'label':label,'created_at':utc(),'documents':documents,'hashes':hashes}
        atomic_json(self.root/'revisions'/f'{identifier}.json', snapshot)
        atomic_json(self.root/'revisions/current.json', {'checkpoint':identifier})
        return identifier

    def restore(self, identifier):
        if not re.fullmatch(r'cp-[a-f0-9]{32}', identifier):
            raise ValueError('Invalid checkpoint ID')
        snap = read_json(self.root/'revisions'/f'{identifier}.json')
        import hashlib
        required={'project.json','production/manifest.json','assets.json'}
        if not required.issubset(snap['documents']):
            raise ValueError('Checkpoint missing required documents')
        project=snap['documents']['project.json']
        manifest=snap['documents']['production/manifest.json']
        if project['id']!=self.root.name or manifest['project_id']!=project['id'] or manifest['revision']!=project['current_revision'] or manifest['profile']!=project['profile']:
            raise ValueError('Checkpoint identity/revision/profile mismatch')
        # Validate every document before touching materialized state.
        for name, data in snap['documents'].items():
            if name not in MANAGED:
                raise ValueError('Snapshot contains unmanaged file')
            validate(MANAGED[name], data)
            project_paths(self.root,data)
            if hashlib.sha256(canonical(data).encode()).hexdigest() != snap['hashes'][name]:
                raise ValueError('Checkpoint checksum mismatch')
        if project.get('workflow')=='music':
            from tools.validators.timeline import timeline
            for name in ('music/music.json','production/timeline.json'):
                if name not in snap['documents'] or snap['documents'][name]['project_id']!=project['id'] or snap['documents'][name]['revision']!=project['current_revision']:
                    raise ValueError('Music checkpoint identity/revision mismatch')
            timeline(snap['documents']['production/timeline.json'],self.root)
            for name in ('music/lyrics.json','music/translation.json'):
              if name in snap['documents']:
                from tools.workflows.music.lyrics import check
                lyrics=snap['documents'][name]
                if lyrics['project_id']!=project['id'] or lyrics['revision']!=project['current_revision']:raise ValueError('Lyrics checkpoint mismatch')
                check(lyrics)
        atomic_json(self.root/'revisions/current.json', {'checkpoint':identifier})
        for name in MANAGED:
            if name in MUSIC_MANAGED and project.get('workflow')!='music':continue
            if name in snap['documents']:
                atomic_json(relative(self.root,name),snap['documents'][name])
            elif relative(self.root,name).exists():
                # Only derived managed JSON is removed; originals are never included.
                relative(self.root,name).unlink()
        return self.data()

    def resume(self):
        return self.restore(read_json(self.root/'revisions/current.json')['checkpoint'])

    def rollback(self, identifier):
        before = self.data()
        self.checkpoint('before-rollback')
        restored = copy.deepcopy(read_json(self.root/'revisions'/f'{identifier}.json')['documents']['project.json'])
        self.restore(identifier)
        restored['current_revision'] = max(before['current_revision'],restored['current_revision']) + 1
        restored['scene_versions'] = {s:max(before['scene_versions'].get(s,0),restored['scene_versions'].get(s,0))
                                      for s in set(before['scene_versions'])|set(restored['scene_versions'])}
        restored['export_version'] = max(before['export_version'],restored['export_version'])
        restored['approvals'] = []
        # Historical approvals never grant current approval after rollback.
        if restored['state'] in ('APPROVED','EXPORTED','PUBLISHED','ARCHIVED'):
            restored['state'] = 'REVIEWING'
        self._save(restored)
        manifest = read_json(self.root/'production/manifest.json')
        manifest['revision'] = restored['current_revision']
        atomic_json(self.root/'production/manifest.json', manifest)
        if restored.get('workflow')=='music':
            for name in ('music/music.json','production/timeline.json','music/lyrics.json','music/translation.json'):
                path=self.root/name
                if path.exists():record=read_json(path);record['revision']=restored['current_revision'];atomic_json(path,record)
        return self.checkpoint('rollback')

    def revise(self, scene_id=None, impact='content', reason='revision'):
        p = self.data()
        apply_impact(p,impact,reason)
        if scene_id:
            if not re.fullmatch(r'[a-z0-9-]+',scene_id):
                raise ValueError('Invalid scene ID')
            p['scene_versions'][scene_id] = p['scene_versions'].get(scene_id,0)+1
        self._save(p)
        m = read_json(self.root/'production/manifest.json')
        m['revision'] = p['current_revision']
        atomic_json(self.root/'production/manifest.json',m)
        if p.get('workflow')=='music':
            for name in ('music/music.json','production/timeline.json','music/lyrics.json','music/translation.json'):
                path=self.root/name
                if path.exists():record=read_json(path);record['revision']=p['current_revision'];atomic_json(path,record)
        return self.checkpoint('revision')

    def save_scene(self, scene_id, html, start_frame, duration_frames, impact='storyboard'):
        """New immutable HTML version; manifest and project become a new revision."""
        if not re.fullmatch(r'[a-z0-9-]+',scene_id): raise ValueError('Invalid scene ID')
        p=self.data()
        version=p['scene_versions'].get(scene_id,0)+1
        source=f'production/scenes/{scene_id}/v{version:04d}.html'
        # A crash before pointer commit can leave an immutable orphan version.
        # Skip it on resume rather than overwrite or permanently block recovery.
        while relative(self.root,source).exists():
            version+=1
            source=f'production/scenes/{scene_id}/v{version:04d}.html'
        m=read_json(self.root/'production/manifest.json')
        scene={'id':scene_id,'version':version,'start_frame':start_frame,
            'duration_frames':duration_frames,'source':source,'engine':p['timeline_authority']['engine'],
            'dependencies':[],'asset_ids':[]}
        m['scenes']=[s for s in m['scenes'] if s['id']!=scene_id]+[scene]
        m['duration_frames']=max(s['start_frame']+s['duration_frames'] for s in m['scenes'])
        m['revision']=p['current_revision']+1
        validate('manifest',m)
        dest=relative(self.root,source);dest.parent.mkdir(parents=True,exist_ok=True)
        # No user media/source file is overwritten.
        with dest.open('x',encoding='utf-8') as stream:stream.write(html)
        apply_impact(p,impact,'save scene '+scene_id)
        p['scene_versions'][scene_id]=version
        self._save(p)
        atomic_json(self.root/'production/manifest.json',m)
        self.checkpoint('scene-version')
        return source

    def approve(self, gate, actor, handoff=None):
        p = self.data()
        self._check_music_assets(p)
        if gate not in {'A','B','C'} or not actor.strip():
            raise ValueError('Explicit actor and approval gate required')
        required = {'A':'CREATIVE_REVIEW','B':'STORYBOARD_REVIEW','C':'REVIEWING'}
        if p['state'] != required[gate]:
            raise ValueError('Approval in wrong state')
        if gate == 'C':
            from tools.common import digest
            from tools.scripts.mvp_export import checked_preview
            self.require_approval('B')
            if not handoff or not handoff.startswith('output/mvp-'):
                raise ValueError('Gate C requires the specific reviewed MVP handoff path')
            selected=relative(self.root,handoff)
            review = self.root/'reviews/report.json'
            if review.exists():
                report = validate('review',read_json(review))
                if report['revision'] == p['current_revision'] and (report['status'] == 'fail' or any(i['severity']=='critical' for i in report['issues'])):
                    raise ValueError('Gate C blocked by unresolved review findings')
            verified = False
            for path in (self.root/'output').glob('mvp-*/handoff.json'):
                if path.parent.resolve()!=selected:continue
                record = read_json(path)
                video = path.parent/'video.mp4'
                if (record.get('revision') == p['current_revision'] and record.get('technical_qa', {}).get('passed') is True
                    and video.is_file() and record.get('files', {}).get('video.mp4') == digest(video)):
                    if p.get('workflow')=='music':
                        from tools.workflows.music.quality import verify_handoff,require_no_critical_review_issue
                        require_no_critical_review_issue(self,record['files']['video.mp4'])
                        try:verified=verify_handoff(self,path.parent,record)
                        except (ValueError,OSError,KeyError):verified=False
                    else:
                        for receipt_path in (self.root/'preview').glob('preview*.render.json'):
                            receipt = read_json(receipt_path)
                            name = receipt_path.name
                            suffix = name[len('preview'):-len('.render.json')]
                            if receipt.get('sha256') != record.get('source_sha256'):continue
                            try:checked_preview(self,suffix)
                            except (ValueError, OSError, KeyError, StopIteration):continue
                            verified = True
                            break
                if verified:break
            if not verified:
                raise ValueError('Gate C requires a current checksum-verified MVP handoff with passing technical QA')
        approval={'gate':gate,'actor':actor,'revision':p['current_revision'],'at':utc(),
                  'scope_hash':self.gate_hash(gate)}
        if gate=='C':approval.update(handoff=handoff,output_sha256=digest(selected/'video.mp4'),handoff_sha256=digest(selected/'handoff.json'))
        p['approvals'].append(approval)
        self._save(p)
        self.checkpoint('approval-'+gate)

    def transition(self, target, manual=False):
        p = self.data()
        if target not in STATES[p['state']]:
            raise ValueError('Illegal lifecycle transition')
        gate = {'STORYBOARD_REVIEW':'A','PRODUCING':'B','APPROVED':'C','EXPORTED':'C'}.get(target)
        if gate and not any(a['gate']==gate and a['revision']==p['current_revision'] for a in p['approvals']):
            raise ValueError('Missing revision-bound human approval')
        if gate:self.require_approval(gate)
        if target=='PUBLISHED' and not manual:
            raise ValueError('Publishing must be manually recorded')
        p['state'] = target
        self._save(p)
        return self.checkpoint('state-' + target.lower())

    def reserve_export(self, extension='mp4'):
        if extension != 'mp4':
            raise ValueError('Only MP4 export contract implemented')
        p = self.data()
        p['export_version'] += 1
        name = f"output/export-r{p['current_revision']:04d}-v{p['export_version']:04d}.mp4"
        while relative(self.root,name).exists():
            p['export_version']+=1
            name=f"output/export-r{p['current_revision']:04d}-v{p['export_version']:04d}.mp4"
        p['outputs'].append({'path':name,'revision':p['current_revision'],'version':p['export_version'],'status':'reserved'})
        self._save(p)
        self.checkpoint('reserve-export')
        return name

def main():
    parser = argparse.ArgumentParser(description='P2 local project operations')
    parser.add_argument('action',choices=['init','checkpoint','resume','rollback','transition','revise','approve'])
    parser.add_argument('project')
    parser.add_argument('--value')
    parser.add_argument('--impact',choices=list(IMPACTS))
    parser.add_argument('--reason')
    parser.add_argument('--actor')
    parser.add_argument('--handoff')
    args = parser.parse_args()
    p = Project.create(args.project) if args.action=='init' else Project(args.project)
    if args.action=='checkpoint': print(p.checkpoint(args.value or 'manual'))
    elif args.action=='resume': print(p.resume()['state'])
    elif args.action=='rollback': print(p.rollback(args.value))
    elif args.action=='transition': print(p.transition(args.value))
    elif args.action=='revise':
        if not args.impact or not args.reason:parser.error('revise requires --impact and --reason')
        print(p.revise(args.value,impact=args.impact,reason=args.reason))
    elif args.action=='approve':
        if args.value not in ('A','B','C') or not args.actor:parser.error('approve requires --value A/B/C and --actor after actual human approval')
        p.approve(args.value,args.actor,args.handoff);print('approval recorded')
    else: print(p.root)

if __name__=='__main__':
    main()
