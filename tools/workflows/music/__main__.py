"""Small command surface for existing Music workflow operations."""
import argparse
import json
from tools.scripts.workspace import Project
from tools.workflows.music.core import initialize,sync_manifest


def main():
    parser=argparse.ArgumentParser(description='Local Music workflow; approvals remain explicit')
    parser.add_argument('action',choices=['init','analyze','manifest','storyboard','render','qa','package'])
    parser.add_argument('project');parser.add_argument('--mode',choices=['M01','M02','M03','M04','M05'],default='M02')
    parser.add_argument('--profile',choices=['9:16','16:9','1:1','4:5'],default='9:16')
    parser.add_argument('--seconds',type=float,default=20);parser.add_argument('--source');parser.add_argument('--destination',default='tiktok')
    args=parser.parse_args()
    if args.action=='init':
        if args.seconds<=0:parser.error('--seconds must be positive')
        result={'project':str(initialize(args.project,mode=args.mode,profile=args.profile,duration_us=round(args.seconds*1_000_000)).root)}
    else:
        p=Project(args.project)
        if args.action=='manifest':result=sync_manifest(p)
        elif args.action=='storyboard':
            from tools.workflows.music.storyboard import generate
            result={'storyboard':str(generate(p))}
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
