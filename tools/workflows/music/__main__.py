"""Small command surface for existing Music workflow operations."""
import argparse
import json
from tools.common import read_json
from tools.scripts.workspace import Project
from tools.workflows.music.core import initialize,sync_manifest


def main():
    parser=argparse.ArgumentParser(description='Local Music workflow; approvals remain explicit')
    parser.add_argument('action',choices=['init','analyze','manifest','storyboard','propose','catalog','plan','lyrics-import','render','qa','package'])
    parser.add_argument('project');parser.add_argument('--mode',choices=['M01','M02','M03','M04','M05'],default='M02')
    parser.add_argument('--workflow-mode',choices=['Quick','Balanced','Creative Pro'],default='Balanced')
    parser.add_argument('--profile',choices=['9:16','16:9','1:1','4:5'],default='9:16')
    parser.add_argument('--fps',type=int,choices=[30,60],default=30)
    parser.add_argument('--seconds',type=float,default=20);parser.add_argument('--source');parser.add_argument('--destination',default='tiktok')
    parser.add_argument('--format',choices=['srt','lrc','ass']);parser.add_argument('--language',default='vi')
    parser.add_argument('--permission');parser.add_argument('--destinations',help='Comma-separated, explicit platform scopes')
    args=parser.parse_args()
    if args.action=='init':
        if args.seconds<=0:parser.error('--seconds must be positive')
        result={'project':str(initialize(args.project,mode=args.mode,workflow_mode=args.workflow_mode,profile=args.profile,fps=args.fps,duration_us=round(args.seconds*1_000_000)).root)}
    elif args.action=='catalog':
        from tools.workflows.music.effects import catalog
        from tools.workflows.music.workflow import WORKFLOWS
        result={'effects':catalog(),'workflow_modes':WORKFLOWS}
    else:
        p=Project(args.project)
        if args.action=='manifest':result=sync_manifest(p)
        elif args.action=='storyboard':
            from tools.workflows.music.storyboard import generate
            result={'storyboard':str(generate(p))}
        elif args.action=='propose':
            from tools.workflows.music.creative import propose
            result={'proposals':str(propose(p))}
        elif args.action=='plan':
            from tools.workflows.music.workflow import workflow_plan
            config=read_json(p.root/'music/music.json')
            result=workflow_plan(config.get('workflow_mode','Balanced'))
        elif args.action=='lyrics-import':
            if not args.source or not args.format or not args.permission or not args.destinations:
                parser.error('lyrics-import requires --source --format --permission --destinations')
            from tools.workflows.music.lyrics import import_transcript
            result=import_transcript(p,args.source,format=args.format,language=args.language,
                permission=args.permission,destinations=[x.strip() for x in args.destinations.split(',') if x.strip()])
        elif args.action=='analyze':
            if not args.source:parser.error('analyze requires --source relative to project')
            from tools.workflows.music.analysis import analyze
            value,hit=analyze(p,args.source);result={'cache_hit':hit,'duration_seconds':value['duration_seconds'],'tempo_bpm_estimate':value['tempo_bpm_estimate']}
        elif args.action=='render':
            from tools.workflows.music.render import render
            result={'output':str(render(p,destination=args.destination))}
        else:
            if not args.source:parser.error('qa/package require --source relative to project')
            from tools.workflows.music.quality import package,technical_qa
            result=technical_qa(p,args.source) if args.action=='qa' else {'package':str(package(p,args.source))}
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()
