"""JSON Schema plus semantic timeline/path checks."""
from fractions import Fraction
from pathlib import Path
import re
from tools.common import ROOT, read_json, relative

def validate(kind, value):
    from jsonschema import Draft202012Validator, FormatChecker
    schema = read_json(ROOT / 'schemas' / (kind + '.schema.json'))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(value)
    def paths(item):
        if isinstance(item, dict):
            for key, v in item.items():
                if re.search(r'(api_key|secret|password|token)$', key, re.I):
                    raise ValueError('Secrets cannot be stored in contracts')
                if key in ('path', 'source', 'raw_result', 'composition') and v is not None:
                    relative(ROOT, v)
                paths(v)
        elif isinstance(item, list):
            for v in item:
                paths(v)
        elif isinstance(item,str) and re.search(r'AIza[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}',item):
            raise ValueError('Credential-like value cannot be stored in contracts')
    paths(value)
    if kind == 'manifest':
        scenes = sorted(value['scenes'], key=lambda s: s['start_frame'])
        if not scenes and value['duration_frames'] != 0:
            raise ValueError('Nonempty duration requires scenes')
        ids = set()
        previous = 0
        for scene in scenes:
            if scene['id'] in ids or scene['start_frame'] < previous:
                raise ValueError('Duplicate scene or overlapping timeline')
            if scene['start_frame'] != previous:
                raise ValueError('Unintentional gap in production timeline; represent intentional holds as explicit scenes')
            previous = scene['start_frame'] + scene['duration_frames']
            ids.add(scene['id'])
        if scenes and previous != value['duration_frames']:
            raise ValueError('Manifest duration differs from scene end')
        if any(s['start_frame'] + s['duration_frames'] > value['duration_frames'] for s in scenes):
            raise ValueError('Scene exceeds production duration')
        for track in value['audio_tracks']:
            if track['start_frame']+track['duration_frames']>value['duration_frames']:
                raise ValueError('Audio exceeds production duration')
        for caption in value['captions']:
            if not caption['start_frame']<caption['end_frame']<=value['duration_frames']:
                raise ValueError('Invalid exclusive caption range')
    if kind == 'hooks':
        ids=[h['id'] for h in value['candidates']]
        if len(set(ids))!=3 or (value['selected_id'] is not None and value['selected_id'] not in ids):
            raise ValueError('Hooks need unique IDs and valid selection')
    if kind == 'music' and value.get('track') and value['track']['start_us']>=value['track']['end_us']:
        raise ValueError('Music excerpt end must follow start')
    return value

def frame_to_sample(frame, fps, sample_rate=48000):
    """Exact rational mapping, round half up; end frames are exclusive."""
    if frame < 0 or sample_rate <= 0:
        raise ValueError('Invalid frame/sample rate')
    x = Fraction(frame * sample_rate * fps['den'], fps['num'])
    return (2 * x.numerator + x.denominator) // (2 * x.denominator)
