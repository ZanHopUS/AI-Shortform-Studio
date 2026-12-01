"""Project-local Music learning records with explicit promotion and rollback."""
import hashlib
import re

from tools.common import atomic_json, canonical, read_json, utc


TOPICS = {'concept','template','style','reference','typography','animation','effects',
          'feedback','qa','analytics','capability','fallback'}


def _root(project):
    if project.data().get('workflow')!='music':
        raise ValueError('Music project required')
    return project.root/'music/library'


def propose(project, entry):
    """Store observations separately from interpretations. No entry promotes itself."""
    root=_root(project)
    if entry.get('topic') not in TOPICS:
        raise ValueError('Unknown knowledge topic')
    for field in ('title','observation'):
        if not isinstance(entry.get(field),str) or not entry[field].strip():
            raise ValueError(f'{field} is required')
    evidence=entry.get('evidence',[])
    if not isinstance(evidence,list) or not all(isinstance(item,str) and item.strip() for item in evidence):
        raise ValueError('Evidence must be a list of references')
    item={key:entry[key] for key in ('topic','title','observation')}
    item.update(evidence=evidence,inference=entry.get('inference'),revision=project.data()['current_revision'])
    ident=hashlib.sha256(canonical(item).encode()).hexdigest()[:24]
    target=root/'entries'/f'{ident}.json'
    if not target.exists():
        atomic_json(target,item)
    return ident


def _change(project, ident, actor, action):
    if not isinstance(actor,str) or not actor.strip():
        raise ValueError('Explicit human reviewer required')
    if not re.fullmatch(r'[0-9a-f]{24}',ident):
        raise ValueError('Invalid library entry ID')
    root=_root(project)
    entry=read_json(root/'entries'/f'{ident}.json')
    target=root/'index.json'
    index=read_json(target) if target.exists() else {'events':[]}
    if action=='promote':
        project.require_approval('C')
        if not entry['evidence'] or entry['revision']!=project.data()['current_revision']:
            raise ValueError('Promotion requires evidence on the accepted revision')
    history=[event for event in index['events'] if event['entry_id']==ident]
    if action=='rollback' and (not history or history[-1]['action']!='promote'):
        raise ValueError('Entry is not active')
    index['events'].append({'action':action,'entry_id':ident,'actor':actor.strip(),
                            'version':len(index['events'])+1,'at':utc()})
    atomic_json(target,index)
    return index['events'][-1]


def promote(project,ident,actor):
    return _change(project,ident,actor,'promote')


def rollback(project,ident,actor):
    return _change(project,ident,actor,'rollback')


def search(project, query='', *, include_proposals=False):
    root=_root(project)
    index=root/'index.json'
    current={event['entry_id']:event for event in read_json(index)['events']} if index.exists() else {}
    results=[]
    for path in sorted((root/'entries').glob('*.json')):
        event=current.get(path.stem)
        active=bool(event and event['action']=='promote')
        if not active and not include_proposals:
            continue
        item=read_json(path)
        haystack=' '.join(item[key] for key in ('topic','title','observation')).casefold()
        if all(word in haystack for word in query.casefold().split()):
            results.append({'id':path.stem,'active':active,'review':event,**item})
    return results
