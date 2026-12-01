"""Parse user-authorized captions; absent timings never become invented karaoke."""
import re
import copy
from tools.validators.contracts import validate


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


def karaoke_available(document):
    return bool(document['segments']) and all(s['words'] and s['timing_source']=='manual' for s in check(document)['segments'])


def require_rights(document,destination):
    if not document['segments']:return
    rights=document.get('rights',{})
    if not rights.get('permission','').strip() or destination not in rights.get('destinations',[]):
        raise ValueError('Lyrics display rights not verified for destination')


def from_lrc(text,project_id,duration_us,revision=1,language='vi'):
    rows=[]
    for line in text.splitlines():
        match=re.match(r'^\[(\d+):(\d{2})(?:\.(\d{1,3}))?\](.*)$',line.strip())
        if not match:continue
        minute,second,fraction,content=match.groups();second=int(second)
        if second>=60:raise ValueError('Invalid LRC timestamp')
        start=(int(minute)*60+second)*1_000_000+int((fraction or '').ljust(3,'0'))*1000
        rows.append((start,content.strip()))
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
