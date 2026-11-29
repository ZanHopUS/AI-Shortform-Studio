"""Local, explicit manual review, metrics and usage records."""
import argparse
import json
import re
from tools.common import atomic_json, read_json, utc
from tools.scripts.workspace import Project
from tools.validators.contracts import validate


def record(project, kind, value):
    revision = project.data()['current_revision']
    if kind in ('analytics', 'review'):
        value = validate(kind, value)
        if value['revision'] != revision:
            raise ValueError('Record revision differs from current project')
        directory = 'analytics' if kind == 'analytics' else 'reviews'
        name = 'metrics.json' if kind == 'analytics' else 'report.json'
        path = project.root/directory/name
        if path.exists():
            raise FileExistsError('Record exists; retain it and revise explicitly')
        atomic_json(path, value)
        project.checkpoint('manual-'+kind)
        return path
    if kind != 'usage':
        raise ValueError('Unknown record type')
    required = {'task','model','started_at','ended_at','usage','limits','caveats'}
    if set(value) != required or not isinstance(value['task'], str) or not value['task'].strip():
        raise ValueError('Usage requires task, model, started_at, ended_at, usage, limits, caveats')
    if any(not isinstance(value[k], (str,type(None))) for k in ('model','started_at','ended_at','caveats')):
        raise ValueError('Usage metadata must be strings or null')
    if any(not isinstance(value[k], (dict,type(None))) for k in ('usage','limits')):
        raise ValueError('Usage/limits must be objects or null')
    serialized = json.dumps(value,ensure_ascii=False)
    if re.search(r'AIza[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|api[_ -]?key|password|secret', serialized,re.I):
        raise ValueError('Credentials are not allowed in usage records')
    path = project.root/'usage/ledger.jsonl'
    with path.open('a',encoding='utf-8',newline='\n') as f:
        f.write(json.dumps({'recorded_at':utc(),'revision':revision,**value},ensure_ascii=False)+'\n')
    return path


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('project');parser.add_argument('kind',choices=['analytics','review','usage']);parser.add_argument('input_json')
    args=parser.parse_args()
    print(record(Project(args.project),args.kind,read_json(args.input_json)))
