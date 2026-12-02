"""Local human-review page derived from approved-scope project data."""
from html import escape
from tools.common import read_json,relative
from tools.validators.timeline import timeline
from tools.workflows.music.lyrics import check


def generate(project, *, proposal=False):
    if not proposal:
        project.require_approval('A')
    elif project.data()['state'] != 'CREATIVE_REVIEW':
        raise ValueError('Proposal storyboard requires a prepared draft')
    state=project.data();value=timeline(read_json(project.root/'production/timeline.json'),project.root)
    lyrics=check(read_json(project.root/'music/lyrics.json'));music=read_json(project.root/'music/music.json')
    video=next((e for t in value['tracks'] if t['kind']=='video' for e in t['elements']),None)
    if not video:raise ValueError('Storyboard requires visual source')
    relative(project.root,video['source'])
    label=escape(video['source'],quote=True);is_video=label.lower().endswith(('.mp4','.mov','.webm','.mkv'))
    visual=f'<video controls muted src="../{label}"></video>' if is_video else f'<img src="../{label}">'
    items=''.join(f"<li>{s['start_us']/1e6:.2f}–{s['end_us']/1e6:.2f}s · {escape(s['text']).replace(chr(10),'<br>')} <small>({escape(s['timing_source'])})</small></li>" for s in lyrics['segments'])
    track=music.get('track');excerpt=f"{track['start_us']/1e6:.2f}–{track['end_us']/1e6:.2f}s" if track else 'chưa chọn'
    # Native recipe projects express their treatment on the timeline and may
    # never create the optional legacy style document. Do not invent a style.
    style_path=project.root/'creative/style.json'
    style=read_json(style_path) if style_path.exists() else {'motion':[
        'Treatment is defined by scene parameters on the Unified Timeline.']}
    style_html='<section class="timeline"><h2>Typography & music accents</h2><p>'+escape(' · '.join(style.get('motion',[])))+'</p></section>'
    duration=value['duration_us'];rows=[]
    colors={'video':'#42d6bd','audio':'#a78bfa','text':'#f6ca72','event':'#f28aa5','effect':'#68a5ff','camera':'#f28aa5','color':'#a9c46a'}
    for track in value['tracks']:
        blocks=[]
        for element in track['elements']:
            start=100*element['start_us']/duration;width=100*(element['end_us']-element['start_us'])/duration
            label=element['params'].get('text') or element['params'].get('event') or element.get('source','')
            if track['kind']=='audio':label=element['params'].get('role','audio')+' · '+label
            title=f"{element['id']} · {element['start_us']/1e6:.2f}–{element['end_us']/1e6:.2f}s · {label}"
            block_color=element['params'].get('color',colors.get(track['kind'],'#8793a2'))
            blocks.append(f'<div class="block" title="{escape(title,quote=True)}" style="left:{start:.4f}%;width:{width:.4f}%;background:{escape(block_color,quote=True)}">{escape(str(label)[:34])}</div>')
        rows.append(f'<div class="track"><b>{escape(track["kind"])} · {escape(track["id"])}</b><div class="lane">'+''.join(blocks)+'</div></div>')
    total_seconds=duration/1_000_000;timeline_html=f'<section class="timeline"><h2>Unified timeline · {total_seconds:.2f}s</h2><div class="ruler">0s <span>{total_seconds/2:.2f}s</span> {total_seconds:.2f}s</div>'+''.join(rows)+'</section>'
    scenes=[]
    for index,element in enumerate((e for t in value['tracks'] if t['kind']=='video' for e in t['elements']),1):
        end=element['end_us']/1e6;start=element['start_us']/1e6;motion=element['params'].get('motion','source-motion')
        captions=[s['text'] for s in lyrics['segments'] if s['start_us']<element['end_us'] and s['end_us']>element['start_us']]
        scenes.append(f'<article><h3>Scene {index} · {start:.2f}–{end:.2f}s</h3><p>Visual: {escape(element["source"])} · motion: {escape(motion)} · grade: {escape(element["params"].get("visual_style","S07"))}</p><p>Lyrics/captions: {escape(" / ".join(captions) or "none")}</p></article>')
    audio=''.join(f'<li>{escape(t["id"])}: '+', '.join(f'{escape(e["params"].get("role","music"))} {e["start_us"]/1e6:.2f}–{e["end_us"]/1e6:.2f}s · {escape(e.get("source",""))}' for e in t['elements'])+'</li>' for t in value['tracks'] if t['kind']=='audio') or '<li>Chưa có stem audio trên timeline</li>'
    page=f'''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Storyboard {escape(state['id'])}</title><style>body{{font:17px Arial;background:#101d36;color:#f4e4cf;max-width:1000px;margin:auto;padding:24px;line-height:1.5}}img,video{{max-width:100%;max-height:500px}}li{{padding:6px}}small{{color:#c7b7a4}}article,.timeline{{padding:16px;margin:12px 0;background:#172945;border:1px solid #3b5069;border-radius:12px}}.ruler{{display:flex;justify-content:space-between;color:#b9c4d4}}.track{{display:grid;grid-template-columns:160px 1fr;gap:10px;align-items:center;margin:10px 0}}.lane{{position:relative;height:34px;background:#0b1422;border-radius:6px}}.block{{position:absolute;top:3px;bottom:3px;overflow:hidden;white-space:nowrap;font-size:12px;padding:3px;color:#071322;border-radius:4px}}</style><h1>Storyboard · {escape(state['id'])} · r{state['current_revision']}</h1><p>{music['mode']} · {state['profile']['width']}×{state['profile']['height']} · đoạn nhạc {excerpt}</p>{style_html}{visual}{timeline_html}<h2>Scenes</h2>{''.join(scenes)}<h2>Lời và timing</h2><ol>{items}</ol><h2>Audio stems / SFX</h2><ul>{audio}</ul><p>Đây là bản xem xét, không phải phê duyệt. Word timing chưa được xác minh không được dùng karaoke.</p></html>'''
    prefix='storyboard-proposed' if proposal else 'storyboard'
    dest=project.root/'creative'/f"{prefix}-r{state['current_revision']}.html"
    if dest.exists():raise FileExistsError('Storyboard exists; preserve prior review artifact')
    dest.write_text(page,encoding='utf8');return dest
