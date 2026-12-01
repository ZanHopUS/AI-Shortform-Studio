"""Versioned shared timeline validation and exact source/output time mapping."""
from fractions import Fraction
from tools.common import relative
from tools.validators.contracts import validate


def timeline(value, root):
    validate('timeline',value)
    ids=set()
    for track in value['tracks']:
        if track['id'] in ids:raise ValueError('Duplicate track/element ID')
        ids.add(track['id']);previous=0
        for item in sorted(track['elements'],key=lambda x:x['start_us']):
            if item['id'] in ids:raise ValueError('Duplicate track/element ID')
            ids.add(item['id'])
            if item['start_us'] < previous or not item['start_us'] < item['end_us'] <= value['duration_us']:
                raise ValueError('Invalid or overlapping half-open range')
            previous=item['end_us']
            if item.get('source'):relative(root,item['source'])
            end=source_time(item,item['end_us'])
            if 'source_end_us' in item and end>item['source_end_us']:
                raise ValueError('Source interval is too short')
    for track in value['tracks']:
        for item in track['elements']:
            if item['id'] in item['dependencies'] or any(d not in ids for d in item['dependencies']):
                raise ValueError('Invalid dependency')
    graph={e['id']:e['dependencies'] for t in value['tracks'] for e in t['elements']}
    def visit(node,stack,seen):
        if node in stack:raise ValueError('Dependency cycle')
        if node in seen:return
        stack.add(node)
        for dependency in graph.get(node,[]):visit(dependency,stack,seen)
        stack.remove(node);seen.add(node)
    seen=set()
    for node in graph:visit(node,set(),seen)
    return value


def source_time(element, output_us):
    if not element['start_us']<=output_us<=element['end_us']:raise ValueError('Time outside element')
    return Fraction(element['source_start_us'])+Fraction((output_us-element['start_us'])*element['speed_num'],element['speed_den'])


def output_time(element, source_us):
    result=Fraction(element['start_us'])+Fraction((source_us-element['source_start_us'])*element['speed_den'],element['speed_num'])
    if not element['start_us']<=result<=element['end_us']:raise ValueError('Source time outside element')
    return result


def round_half_up(value):
    value=Fraction(value)
    if value<0:raise ValueError('Negative time')
    return (2*value.numerator+value.denominator)//(2*value.denominator)


def frame_us(frame, fps):
    return round_half_up(Fraction(frame*1_000_000*fps['den'],fps['num']))


def sample_at(time_us, rate):
    return round_half_up(Fraction(time_us*rate,1_000_000))
