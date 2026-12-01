"""Parse user-authorized captions; absent timings never become invented karaoke."""
import re
import copy
from html import unescape
from tools.common import digest,relative
from tools.validators.narration import tokens
from tools.validators.contracts import validate
from tools.workflows.music.effects import validate_selection


def check(document):
    validate('lyrics',document);last=0;ids=set()
    for segment in document['segments']:
        if segment['id'] in ids or segment['start_us']<last or segment['end_us']<=segment['start_us']:
            raise ValueError('Invalid lyric interval or duplicate ID')
        ids.add(segment['id']);last=segment['end_us'];previous=segment['start_us']
        for word in segment['words']:
            if word['start_us']<previous or not word['start_us']<word['end_us']<=segment['end_us']:
                raise ValueError('Invalid word timing')
            previous=word['end_us']
    return document


def srt_time(us):
    ms=(us+500)//1000;seconds,ms=divmod(ms,1000);minutes,seconds=divmod(seconds,60);hours,minutes=divmod(minutes,60)
    return f'{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}'


def to_srt(document):
    check(document)
    return '\n'.join(f"{i}\n{srt_time(s['start_us'])} --> {srt_time(s['end_us'])}\n{s['text']}\n" for i,s in enumerate(document['segments'],1))


def from_srt(text,project_id,revision=1,language='vi'):
    blocks=re.split(r'\n\s*\n',text.strip().replace('\r\n','\n'));out=[]
    def parse(v):
        m=re.fullmatch(r'(\d+):(\d\d):(\d\d)[,.](\d{3})',v)
        if not m:raise ValueError('Invalid SRT time')
        h,minute,sec,ms=map(int,m.groups())
        if minute>=60 or sec>=60:raise ValueError('Invalid SRT time')
        return ((h*60+minute)*60+sec)*1_000_000+ms*1000
    for i,block in enumerate(blocks):
        lines=block.splitlines()
        if len(lines)<3 or not lines[0].isdigit() or ' --> ' not in lines[1]:raise ValueError('Invalid SRT block')
        a,b=lines[1].split(' --> ',1)
        out.append({'id':f'line-{i+1}','start_us':parse(a),'end_us':parse(b),'text':'\n'.join(lines[2:]),'timing_source':'imported','words':[]})
    return check({'schema_version':'1.0','project_id':project_id,'revision':revision,'language':language,'source':'user-provided SRT','segments':out})


def from_vtt(text, project_id, revision=1, language='vi'):
    """Import WebVTT cues and normalize common rolling-caption duplicates."""
    blocks = re.split(r'\n[ \t]*\n', text.strip().replace('\r\n', '\n'))
    if not blocks[0].startswith('WEBVTT'):
        raise ValueError('Missing WEBVTT header')

    def timestamp(value):
        match = re.fullmatch(r'(?:(\d+):)?([0-5]\d):([0-5]\d)\.(\d{3})', value)
        if not match:
            raise ValueError(f'Invalid WebVTT timestamp: {value}')
        hours, minutes, seconds, millis = (int(part or 0) for part in match.groups())
        return ((hours*60+minutes)*60+seconds)*1_000_000+millis*1000

    segments = []
    for block in blocks[1:]:
        lines = block.splitlines()
        if not lines or lines[0].split()[0] in ('NOTE', 'STYLE', 'REGION'):
            continue
        timing = 0 if '-->' in lines[0] else 1
        if timing >= len(lines) or '-->' not in lines[timing]:
            raise ValueError('Missing WebVTT cue timing')
        left, right = lines[timing].split('-->', 1)
        start, end = timestamp(left.strip()), timestamp(right.strip().split(' ', 1)[0])
        if end <= start or (segments and start < segments[-1]['start_us']):
            raise ValueError('Invalid or out-of-order WebVTT cue')
        body = unescape(re.sub(r'<[^>]*>', '', '\n'.join(lines[timing+1:]))).strip()
        body = '\n'.join(dict.fromkeys(line.strip() for line in body.splitlines() if line.strip()))
        if not body:
            continue
        if segments and start <= segments[-1]['end_us']:
            previous = segments[-1]
            if body == previous['text']:
                previous['end_us'] = max(previous['end_us'], end)
                continue
            if body.startswith(previous['text']+'\n'):
                body = body[len(previous['text'])+1:]
            if start < previous['end_us']:
                if start == previous['start_us']:
                    raise ValueError('Ambiguous simultaneous WebVTT cues require correction')
                previous['end_us'] = start
        segments.append({'id':f'line-{len(segments)+1}', 'start_us':start, 'end_us':end,
                         'text':body, 'timing_source':'imported', 'words':[]})
    if not segments:
        raise ValueError('No WebVTT cues with text')
    return check({'schema_version':'1.0', 'project_id':project_id, 'revision':revision,
                  'language':language, 'source':'user-provided VTT', 'segments':segments})


def excerpt(document, start_us, duration_us):
    """Map full-song captions to clip time. A partially cut word loses karaoke eligibility."""
    if start_us < 0 or duration_us <= 0:
        raise ValueError('Invalid transcript excerpt')
    result = copy.deepcopy(check(document))
    end_us = start_us + duration_us
    result['segments'] = [line for line in result['segments']
                          if line['start_us'] < end_us and line['end_us'] > start_us]
    for line in result['segments']:
        if line['start_us'] < start_us or line['end_us'] > end_us:
            line['words'] = []
        line['start_us'] = max(start_us, line['start_us']) - start_us
        line['end_us'] = min(end_us, line['end_us']) - start_us
        for word in line['words']:
            word['start_us'] -= start_us
            word['end_us'] -= start_us
    return check(result)


def karaoke_available(document):
    evidence=document.get('alignment_evidence',{})
    if evidence.get('method') not in ('human-verified','forced-alignment-human-verified') or not evidence.get('verified_by','').strip():return False
    for segment in check(document)['segments']:
        if not segment['words'] or segment['timing_source']!='manual':return False
        if tokens(' '.join(w['text'] for w in segment['words']))!=tokens(segment['text']):return False
    return bool(document['segments'])


def apply_manual_alignment(document, word_map, *, verified_by, audio_path=None, project_root=None):
    """Attach word boundaries only from a named human verification, never from ASR confidence."""
    result=copy.deepcopy(check(document))
    if not isinstance(verified_by,str) or not verified_by.strip():raise ValueError('Named human verification is required')
    if set(word_map)!={s['id'] for s in result['segments']}:raise ValueError('Word map must cover every lyric line exactly')
    for segment in result['segments']:
        words=word_map[segment['id']]
        if not isinstance(words,list) or not words:raise ValueError('Each lyric line needs word boundaries')
        if tokens(' '.join(w.get('text','') for w in words))!=tokens(segment['text']):
            raise ValueError('Timed words must match the corrected lyric text exactly')
        segment['words']=words;segment['timing_source']='manual'
    evidence={'method':'human-verified','verified_by':verified_by.strip()}
    if audio_path is not None:
        if project_root is None:raise ValueError('Project root required to bind alignment to audio')
        evidence['audio_sha256']=digest(relative(project_root,audio_path))
    result['alignment_evidence']=evidence
    return check(result)


def import_transcript(project, source, *, format, language, permission, destinations,
                      typography='T01', source_start_us=None, translation=False):
    """Import corrected user-owned SRT/LRC/ASS, revise approvals, and sync lyric track."""
    from tools.common import atomic_json,digest,read_json,relative
    from tools.validators.timeline import timeline
    from tools.workflows.music.core import sync_manifest
    if project.data().get('workflow')!='music':raise ValueError('Music project required')
    if format not in ('srt','vtt','lrc','ass'):raise ValueError('Supported transcript formats: srt, vtt, lrc, ass')
    if not isinstance(permission,str) or not permission.strip() or not destinations or any(not isinstance(x,str) or not x.strip() for x in destinations):
        raise ValueError('Lyrics permission and destination scopes are required')
    validate_selection(typography=typography)
    source_path=relative(project.root,source);raw=source_path.read_text(encoding='utf-8-sig')
    next_revision=project.data()['current_revision']+1
    old_timeline=read_json(project.root/'production/timeline.json')
    duration_us=old_timeline['duration_us']
    if format=='srt':document=from_srt(raw,project.data()['id'],next_revision,language)
    elif format=='vtt':document=from_vtt(raw,project.data()['id'],next_revision,language)
    elif format=='ass':document=from_ass(raw,project.data()['id'],next_revision,language)
    else:
        document=from_lrc(raw,project.data()['id'],duration_us+(source_start_us or 0),next_revision,language,
                          clip_at_end=source_start_us is not None)
    if source_start_us is not None:
        document=excerpt(document,source_start_us,duration_us)
    if not document['segments'] or document['segments'][-1]['end_us']>duration_us:
        raise ValueError('Transcript does not fit the selected excerpt')
    document['source']=source_path.relative_to(project.root).as_posix()
    document['source_sha256']=digest(source_path)
    document['rights']={'permission':permission.strip(),'destinations':sorted(set(destinations))}
    # Current renderer consumes one primary lyric text track and an optional translation track.
    text_id='translation' if translation else 'lyrics'
    unsupported=[t['id'] for t in old_timeline['tracks'] if t['kind']=='text' and t['id'] not in ('lyrics','translation')]
    if unsupported and not translation:
        raise ValueError('Preserve separate text tracks before importing lyrics: '+', '.join(unsupported))
    value=copy.deepcopy(old_timeline)
    value['revision']=next_revision
    value['tracks']=[t for t in value['tracks'] if not (t['kind']=='text' and t['id']==text_id)]
    if document['segments']:
        value['tracks'].append({'id':text_id,'kind':'text','elements':[{
            'id':f"translation-{line['id']}" if translation else line['id'],
            'start_us':line['start_us'],'end_us':line['end_us'],'source_start_us':0,
            'speed_num':1,'speed_den':1,'dependencies':[],
            'params':{'text':line['text'],'typography':typography,'timing_source':line['timing_source']}}
            for line in document['segments']]})
    validate('lyrics',document);timeline(value,project.root)
    project.revise(impact='content',reason='import corrected '+format+' transcript')
    name='music/translation.json' if translation else 'music/lyrics.json'
    atomic_json(project.root/name,document);atomic_json(project.root/'production/timeline.json',value)
    if any(t['kind']=='video' and t['elements'] for t in value['tracks']):sync_manifest(project)
    project.checkpoint('lyrics-import-'+format)
    return {'revision':next_revision,'source_sha256':document['source_sha256'],'segments':len(document['segments']),
            'karaoke_available':karaoke_available(document),'path':name}


def require_rights(document,destination):
    if not document['segments']:return
    rights=document.get('rights',{})
    if not rights.get('permission','').strip() or destination not in rights.get('destinations',[]):
        raise ValueError('Lyrics display rights not verified for destination')


def from_lrc(text,project_id,duration_us,revision=1,language='vi',*,clip_at_end=False):
    rows=[]
    for line in text.splitlines():
        match=re.match(r'^\[(\d+):(\d{2})(?:\.(\d{1,3}))?\](.*)$',line.strip())
        if not match:continue
        minute,second,fraction,content=match.groups();second=int(second)
        if second>=60:raise ValueError('Invalid LRC timestamp')
        start=(int(minute)*60+second)*1_000_000+int((fraction or '').ljust(3,'0'))*1000
        rows.append((start,content.strip()))
    if clip_at_end:
        rows=[row for row in rows if row[0]<duration_us]
    if not rows or rows!=sorted(rows) or len({a for a,_ in rows})!=len(rows) or rows[-1][0]>=duration_us:
        raise ValueError('LRC needs ordered unique timestamps before known duration')
    segments=[{'id':f'line-{i+1}','start_us':start,'end_us':rows[i+1][0] if i+1<len(rows) else duration_us,
               'text':text,'timing_source':'imported','words':[]} for i,(start,text) in enumerate(rows)]
    return check({'schema_version':'1.0','project_id':project_id,'revision':revision,'language':language,'source':'input/user-lyrics.lrc','segments':segments})


def to_lrc(document):
    check(document);result=[]
    for segment in document['segments']:
        centiseconds=(segment['start_us']+5000)//10000;minutes,centiseconds=divmod(centiseconds,6000);seconds,centiseconds=divmod(centiseconds,100)
        result.append(f"[{minutes:02d}:{seconds:02d}.{centiseconds:02d}]{segment['text']}")
    return '\n'.join(result)+'\n'


def untimed_text(text):
    """Keep user text as lines without manufacturing temporal positions."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def from_ass(text,project_id,revision=1,language='vi'):
    """Read basic ASS dialogue timings; animation and word timing are not imported."""
    def parse(value):
        match=re.fullmatch(r'(\d+):(\d\d):(\d\d)\.(\d\d)',value.strip())
        if not match:raise ValueError('Invalid ASS time')
        h,m,s,cs=map(int,match.groups())
        if m>=60 or s>=60:raise ValueError('Invalid ASS time')
        return ((h*60+m)*60+s)*1_000_000+cs*10_000
    segments=[]
    for line in text.splitlines():
        if not line.startswith('Dialogue:'):continue
        fields=line[len('Dialogue:'):].split(',',9)
        if len(fields)!=10:raise ValueError('Unsupported ASS dialogue layout')
        clean=re.sub(r'\{[^}]*\}','',fields[9]).replace(r'\N','\n').replace(r'\n','\n')
        segments.append({'id':f'line-{len(segments)+1}','start_us':parse(fields[1]),'end_us':parse(fields[2]),
                         'text':clean,'timing_source':'imported','words':[]})
    if not segments:raise ValueError('No ASS dialogues')
    return check({'schema_version':'1.0','project_id':project_id,'revision':revision,'language':language,'source':'input/user-lyrics.ass','segments':segments})


def offset(document,delta_us,duration_us):
    result=copy.deepcopy(check(document))
    for s in result['segments']:
        s['start_us']+=delta_us;s['end_us']+=delta_us
        for w in s['words']:w['start_us']+=delta_us;w['end_us']+=delta_us
        if s['start_us']<0 or s['end_us']>duration_us:raise ValueError('Shifted lyrics exceed timeline')
    return check(result)


def split(document,line_id,time_us,left_text,right_text):
    result=copy.deepcopy(check(document))
    if not left_text.strip() or not right_text.strip():raise ValueError('Split requires two explicit texts')
    index=next((i for i,s in enumerate(result['segments']) if s['id']==line_id),None)
    if index is None:raise ValueError('Unknown lyric line')
    line=result['segments'][index]
    if not line['start_us']<time_us<line['end_us']:raise ValueError('Split time outside line')
    if any(w['start_us']<time_us<w['end_us'] for w in line['words']):raise ValueError('Split crosses a timed word')
    left={**line,'id':line_id+'-a','end_us':time_us,'text':left_text,'words':[w for w in line['words'] if w['end_us']<=time_us]}
    right={**line,'id':line_id+'-b','start_us':time_us,'text':right_text,'words':[w for w in line['words'] if w['start_us']>=time_us]}
    result['segments'][index:index+1]=[left,right];return check(result)


def merge(document,first_id,second_id):
    result=copy.deepcopy(check(document));index=next((i for i,s in enumerate(result['segments']) if s['id']==first_id),None)
    if index is None or index+1>=len(result['segments']) or result['segments'][index+1]['id']!=second_id:
        raise ValueError('Only adjacent lyric lines can be merged')
    a,b=result['segments'][index:index+2];kind=a['timing_source'] if a['timing_source']==b['timing_source'] else 'asr-unverified'
    joined={**a,'end_us':b['end_us'],'text':a['text']+' '+b['text'],'timing_source':kind,'words':a['words']+b['words']}
    result['segments'][index:index+2]=[joined];return check(result)
