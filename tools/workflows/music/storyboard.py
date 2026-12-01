"""Local human-review page derived from approved-scope project data."""
from html import escape
from tools.common import read_json,relative
from tools.validators.timeline import timeline
from tools.workflows.music.lyrics import check


def generate(project):
    project.require_approval('A')
    state=project.data();value=timeline(read_json(project.root/'production/timeline.json'),project.root)
    lyrics=check(read_json(project.root/'music/lyrics.json'));music=read_json(project.root/'music/music.json')
    video=next((e for t in value['tracks'] if t['kind']=='video' for e in t['elements']),None)
    if not video:raise ValueError('Storyboard requires visual source')
    relative(project.root,video['source'])
    label=escape(video['source'],quote=True);is_video=label.lower().endswith(('.mp4','.mov','.webm','.mkv'))
    visual=f'<video controls muted src="../{label}"></video>' if is_video else f'<img src="../{label}">'
    items=''.join(f"<li>{s['start_us']/1e6:.2f}–{s['end_us']/1e6:.2f}s · {escape(s['text']).replace(chr(10),'<br>')} <small>({escape(s['timing_source'])})</small></li>" for s in lyrics['segments'])
    track=music.get('track');excerpt=f"{track['start_us']/1e6:.2f}–{track['end_us']/1e6:.2f}s" if track else 'chưa chọn'
    page=f'''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Storyboard {escape(state['id'])}</title><style>body{{font:17px Arial;background:#101d36;color:#f4e4cf;max-width:900px;margin:auto;padding:24px;line-height:1.5}}img,video{{max-width:100%;max-height:500px}}li{{padding:6px}}small{{color:#c7b7a4}}</style><h1>Storyboard · {escape(state['id'])} · r{state['current_revision']}</h1><p>{music['mode']} · {state['profile']['width']}×{state['profile']['height']} · đoạn nhạc {excerpt}</p>{visual}<h2>Lời và timeline</h2><ol>{items}</ol><p>Đây là bản xem xét, không phải phê duyệt. Word timing chưa được xác minh không được dùng karaoke.</p></html>'''
    dest=project.root/'creative'/f"storyboard-r{state['current_revision']}.html"
    if dest.exists():raise FileExistsError('Storyboard exists; preserve prior review artifact')
    dest.write_text(page,encoding='utf8');return dest
