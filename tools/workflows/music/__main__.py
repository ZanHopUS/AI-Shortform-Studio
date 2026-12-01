"""Small command surface for existing Music workflow operations."""
import argparse
import json
from tools.common import read_json
from tools.scripts.workspace import Project
from tools.workflows.music.core import initialize,sync_manifest


def main():
    parser=argparse.ArgumentParser(description='Local Music workflow; approvals remain explicit')
    parser.add_argument('action',choices=['init','discover','ingest','prepare','advance','route-handoff','analyze','asr','manifest','storyboard','propose','catalog','plan','lyrics-import','render','qa','package','review','library-propose','library-search','library-promote','library-rollback'])
    parser.add_argument('project');parser.add_argument('--mode',choices=['M01','M02','M03','M04','M05'],default='M02')
    parser.add_argument('--workflow-mode',choices=['Quick','Balanced','Creative Pro'],default='Balanced')
    parser.add_argument('--profile',choices=['9:16','16:9','1:1','4:5'],default='9:16')
    parser.add_argument('--fps',type=int,choices=[30,60],default=30)
    parser.add_argument('--seconds',type=float,default=20);parser.add_argument('--source');parser.add_argument('--destination',default='tiktok')
    parser.add_argument('--format',choices=['srt','vtt','lrc','ass']);parser.add_argument('--language',default='vi')
    parser.add_argument('--excerpt-start-us',type=int)
    parser.add_argument('--permission');parser.add_argument('--destinations',help='Comma-separated, explicit platform scopes')
    parser.add_argument('--title');parser.add_argument('--url');parser.add_argument('--idea');parser.add_argument('--media-description')
    parser.add_argument('--author');parser.add_argument('--license')
    parser.add_argument('--restriction',action='append',default=[])
    parser.add_argument('--proposal',action='store_true')
    parser.add_argument('--translation',action='store_true')
    parser.add_argument('--output');parser.add_argument('--entry-id');parser.add_argument('--query',default='')
    args=parser.parse_args()
    if args.action=='init':
        if args.seconds<=0:parser.error('--seconds must be positive')
        result={'project':str(initialize(args.project,mode=args.mode,workflow_mode=args.workflow_mode,profile=args.profile,fps=args.fps,duration_us=round(args.seconds*1_000_000)).root)}
    elif args.action=='discover':
        from tools.workflows.music.intake import discovery
        result=discovery(args.title or '',args.url or '',args.idea or '',args.media_description or '')
    elif args.action=='catalog':
        from tools.workflows.music.effects import catalog
        from tools.workflows.music.workflow import WORKFLOWS
        result={'effects':catalog(),'workflow_modes':WORKFLOWS}
    else:
        p=Project(args.project)
        if args.action=='ingest':
            if not all((args.source,args.author,args.license,args.permission,args.destinations)):
                parser.error('ingest requires --source --author --license --permission --destinations')
            from tools.workflows.music.intake import ingest
            result=ingest(p,args.source,author=args.author,license_name=args.license,permission=args.permission,
                          destinations=args.destinations.split(','),source_url=args.url,restrictions=args.restriction)
        elif args.action=='prepare':
            if not args.source:parser.error('prepare requires --source pointing to a JSON recipe')
            from tools.workflows.music.production import prepare
            result=prepare(p,read_json(args.source),destination=args.destination)
        elif args.action=='advance':
            from tools.workflows.music.production import advance
            result=advance(p,destination=args.destination)
        elif args.action=='route-handoff':
            if not args.source:parser.error('route-handoff requires a JSON route description')
            from tools.workflows.music.production import route_handoff
            result=route_handoff(p,read_json(args.source),destination=args.destination)
        elif args.action=='manifest':result=sync_manifest(p)
        elif args.action=='storyboard':
            from tools.workflows.music.storyboard import generate
            result={'storyboard':str(generate(p,proposal=args.proposal))}
        elif args.action=='propose':
            from tools.workflows.music.creative import propose
            result={'proposals':str(propose(p,read_json(args.source) if args.source else None))}
        elif args.action=='plan':
            from tools.workflows.music.workflow import workflow_plan
            config=read_json(p.root/'music/music.json')
            result=workflow_plan(config.get('workflow_mode','Balanced'))
        elif args.action=='lyrics-import':
            if not args.source or not args.format or not args.permission or not args.destinations:
                parser.error('lyrics-import requires --source --format --permission --destinations')
            from tools.workflows.music.lyrics import import_transcript
            result=import_transcript(p,args.source,format=args.format,language=args.language,
                permission=args.permission,destinations=[x.strip() for x in args.destinations.split(',') if x.strip()],
                source_start_us=args.excerpt_start_us,translation=args.translation)
        elif args.action=='asr':
            if not args.source or args.language not in ('vi','en'):
                parser.error('asr requires --source and language vi or en')
            from tools.adapters.analysis import analyze
            row,hit=analyze(p,args.source,'asr',{'model_path':'.tools/models/whisper-base','language':args.language})
            result={'draft':row['raw_result'],'cache_hit':hit,'status':'machine draft; verify against the audio'}
        elif args.action=='analyze':
            if not args.source:parser.error('analyze requires --source relative to project')
            from tools.workflows.music.analysis import analyze
            value,hit=analyze(p,args.source);result={'cache_hit':hit,'duration_seconds':value['duration_seconds'],'tempo_bpm_estimate':value['tempo_bpm_estimate']}
        elif args.action=='render':
            from tools.workflows.music.render import render
            result={'output':str(render(p,destination=args.destination))}
        elif args.action=='review':
            if not args.source or not args.output:parser.error('review requires --source JSON and --output relative to project')
            from tools.workflows.music.quality import record_review
            result={'review':str(record_review(p,args.output,read_json(args.source)))}
        elif args.action.startswith('library-'):
            from tools.workflows.music import library
            if args.action=='library-search':
                result={'entries':library.search(p,args.query,include_proposals=args.proposal)}
            elif args.action=='library-propose':
                if not args.source:parser.error('library-propose requires --source JSON')
                result={'entry_id':library.propose(p,read_json(args.source))}
            else:
                if not args.entry_id or not args.author:parser.error('library promotion/rollback requires --entry-id and --author')
                action=library.promote if args.action=='library-promote' else library.rollback
                result=action(p,args.entry_id,args.author)
        else:
            if not args.source:parser.error('qa/package require --source relative to project')
            from tools.workflows.music.quality import package,technical_qa
            result=technical_qa(p,args.source) if args.action=='qa' else {'package':str(package(p,args.source))}
    print(json.dumps(result,ensure_ascii=True))


if __name__=='__main__':main()
