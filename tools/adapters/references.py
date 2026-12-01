"""Multi-reference local comparison; media rights are distinct from style inference."""
from tools.adapters.analysis import analyze
from tools.common import atomic_json,read_json,relative,digest,utc

def compare(project, references):
    if not references:raise ValueError('At least one reference required')
    results=[]
    for ref in references:
        if not ref['permission'] or not ref['license']:raise ValueError('Reference provenance/permission required')
        source=relative(project.root,ref['path'])
        record,hit=analyze(project,ref['path'],'reference')
        results.append({'id':ref['id'],'path':ref['path'],'sha256':digest(source),
            'license':ref['license'],'permission':ref['permission'],'cache_hit':hit,
            'measured':record['findings']['measured'],'inferred':{},
            'uncertainty':record['findings']['uncertainty']})
    report={'at':utc(),'references':results,'style_inference':'No automatic semantic/style conclusions; creative profile is explicitly authored.',
            'rights':'Reference comparison does not grant permission to reuse third-party assets.'}
    atomic_json(project.root/'references/comparison.json',report)
    return report
