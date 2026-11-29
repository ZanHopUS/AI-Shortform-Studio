"""P3 CLI. Heavy tools are imported only by the selected adapter."""
import argparse
import json
from tools.scripts.workspace import Project
from tools.adapters.analysis import analyze
from tools.adapters.gemini import analyze_video

def main():
    p=argparse.ArgumentParser()
    p.add_argument('project')
    p.add_argument('source',help='Relative path inside the project')
    p.add_argument('kind',choices=['metadata','keyframes','scenes','beats','asr','reference','gemini'])
    p.add_argument('--model-path',default='.tools/models/whisper-base')
    p.add_argument('--allow-upload',action='store_true')
    p.add_argument('--confirm-free-tier',action='store_true')
    args=p.parse_args()
    project=Project(args.project)
    if args.kind=='gemini':
        record,hit=analyze_video(project,args.source,upload_allowed=args.allow_upload,free_confirmed=args.confirm_free_tier)
    else:
        options={'model_path':args.model_path} if args.kind=='asr' else {}
        record,hit=analyze(project,args.source,args.kind,options)
    print(json.dumps({'status':record['status'],'cache_hit':hit,'cache_key':record['cache_key'],
        'summary':str(project.root/'analysis/summary.json')},ensure_ascii=False))
    return 0 if record['status']=='ok' else 1

if __name__=='__main__':raise SystemExit(main())
