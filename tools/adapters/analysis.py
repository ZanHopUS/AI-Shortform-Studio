"""Hash-addressed per-project analysis with tool/options/dependency invalidation."""
import hashlib
import uuid
from pathlib import Path
from tools.common import ROOT, atomic_json, canonical, digest, read_json, relative, utc
from tools.validators.contracts import validate
from tools.adapters import media

def analyze(project, source, kind, options=None):
    path=relative(project.root,source)
    options=options or {}
    dependencies={'media_source':digest(Path(media.__file__)), 'adapter_source':digest(Path(__file__)),
                  'binaries':media.versions()}
    if kind in ('beats','asr'):
        import importlib.metadata
        for package in (['numpy','scipy'] if kind=='beats' else ['faster-whisper','ctranslate2']):
            dependencies[package]=importlib.metadata.version(package)
    if kind=='asr':
        model=relative(ROOT,options['model_path'])
        dependencies['model_files']={p.name:digest(p) for p in model.iterdir() if p.is_file()}
    fingerprint={'input':digest(path),'type':kind,'options':options,'dependencies':dependencies}
    key=hashlib.sha256(canonical(fingerprint).encode()).hexdigest()
    cached=relative(project.root,f'cache/analysis/{key}.json')
    if cached.exists():
        record=validate('summary',read_json(cached))
        raw=relative(project.root,record['raw_result'])
        intact=raw.is_file() and read_json(raw)==record['findings']
        if kind=='keyframes' and intact:
            intact=all((raw.parent/'frames'/name).is_file() for name in record['findings']['files'])
        if intact and record['cache_key']==key and record['input_sha256']==fingerprint['input']:
            atomic_json(project.root/'analysis/summary.json',record)
            return record,True
    output=relative(project.root,f'analysis/raw/{key}-{uuid.uuid4().hex[:8]}')
    output.mkdir(parents=True,exist_ok=True)
    if kind=='metadata': result=media.metadata(path)
    elif kind=='keyframes': result=media.keyframes(path,output/'frames')
    elif kind=='scenes': result=media.scenes(path,**options)
    elif kind=='beats': result=media.beats(path)
    elif kind=='asr': result=media.asr(path,model,language=options.get('language','vi'))
    elif kind=='reference': result=media.reference(path)
    else: raise ValueError('Unknown analysis type')
    raw=(output/'result.json').relative_to(project.root).as_posix()
    atomic_json(relative(project.root,raw),result)
    record={'schema_version':'1.0','input_sha256':fingerprint['input'],'analysis_type':kind,
        'tool':'local-'+kind,'tool_version':media.VERSION,'model':options.get('model_path'),
        'created_at':utc(),'status':'ok','findings':result,
        'uncertainty':(['Machine ASR requires human correction.'] if kind=='asr' else []),
        'raw_result':raw,'cache_key':key}
    validate('summary',record)
    atomic_json(cached,record)
    atomic_json(project.root/'analysis/summary.json',record)
    return record,False
