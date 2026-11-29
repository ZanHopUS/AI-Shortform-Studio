"""P4 filesystem creative workflow and a self-contained local HTML storyboard."""
from html import escape
from tools.common import ROOT, atomic_json, read_json, relative
from tools.scripts.workspace import Project
from tools.validators.contracts import validate

def initialize_rest():
    p=Project('rest-api-vi')
    if not p.root.exists():p=Project.create('rest-api-vi')
    revision=p.data()['current_revision']
    brief={'schema_version':'1.0','revision':revision,'topic':'REST API',
        'audience':'Người mới học lập trình','goal':'Theo được một request/response và hiểu resource/stateless',
        'direction':'Faceless đặt món, nền xanh đậm/cyan, UI nguyên bản, 9:16, khoảng 24 giây',
        'duration_seconds':24,'sources':[
            {'id':'rest','url':'https://developer.mozilla.org/en-US/docs/Glossary/REST',
             'claim':'REST là phong cách kiến trúc, có ràng buộc stateless; HTTP API không tự động là REST.',
             'rights':'Facts paraphrased; no copied screenshots/text.'},
            {'id':'http','url':'https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods',
             'claim':'GET lấy representation; POST gửi dữ liệu, thường tạo resource. JSON là lựa chọn phổ biến, không bắt buộc.',
             'rights':'Facts paraphrased; example /orders and JSON are original.'}]}
    hooks={'schema_version':'1.0','revision':revision,'candidates':[
        {'id':'hook-1','text':'Bấm Đặt món, ứng dụng nói gì với máy chủ?','rationale':'Tò mò từ thao tác quen thuộc.'},
        {'id':'hook-2','text':'Một nút bấm, hai máy nói chuyện: REST API chạy thế nào?','rationale':'Nêu rõ request/response.'},
        {'id':'hook-3','text':'REST API không phải phép màu: hãy theo dấu một đơn hàng.','rationale':'Dẫn người xem theo một ví dụ cụ thể.'}],
        'selected_id':'hook-3','approval':None}
    specs=[
      ('hook','Theo dấu một đơn hàng','REST API không phải phép màu', 'kinetic',
       'REST API không phải phép màu: hãy theo dấu một đơn hàng.', 'Kinetic title; nút ĐẶT MÓN xuất hiện','click'),
      ('request','Ứng dụng → máy chủ','POST /orders', 'request',
       'Ứng dụng gửi POST tới orders để tạo đơn.', 'UI đặt món; packet chạy theo mũi tên','whoosh'),
      ('resource','Tài nguyên có địa chỉ','GET: lấy • POST: gửi / tạo', 'resource',
       'Tài nguyên có địa chỉ. GET là lấy; POST thường là tạo.', 'Hai card method lần lượt sáng','tap'),
      ('response','Máy chủ → ứng dụng','201 Created · {"id": 42}', 'response',
       'Máy chủ trả mã trạng thái và dữ liệu, thường là JSON.', 'Response card và JSON reveal từng dòng','success'),
      ('stateless','Mỗi request đủ thông tin','Stateless ≠ máy chủ không có dữ liệu', 'stateless',
       'Mỗi yêu cầu phải đủ thông tin: đó là stateless.', 'Ba request độc lập; nhấn dòng đủ thông tin','pulse'),
      ('recap','Resource → Request → Response','Không phải mọi HTTP API đều là REST', 'summary',
       'REST thiết kế API quanh tài nguyên; không phải mọi HTTP API đều là REST.', 'Infographic nối ba bước; kết thúc giữ 0.7 giây','soft-end')]
    scenes=[]
    for i,(sid,title,body,component,voice,motion,sfx) in enumerate(specs):
        scenes.append({'id':sid,'start_frame':i*120,'duration_frames':120,'title':title,'body':body,
            'component':component,'narration':voice,'captions':voice,'motion':motion,'sfx':sfx,
            'visual':'UI/infographic nguyên bản, không dùng footage bên thứ ba','accent':'#67e8c8'})
    story={'schema_version':'1.0','revision':revision,'fps':30,'scenes':scenes,
           'references':['batch01-a/input/sample.mp4','batch01-a/input/cuts-clicks.mp4']}
    style={'schema_version':'1.0','revision':revision,'source':'creative/brief.json',
        'colors':['#102238','#67e8c8','#f6fafc'],'fonts':['Arial (installed local only)'],
        'motion':['0.35s ease-out title entrances','deterministic GSAP timelines','0.2s card reveal/cuts'],
        'audio':['Vietnamese synthetic voice if authorized','original quiet pulse bed','original synthetic SFX; duck under voice'],
        'evidence':['Batch 1 local motion sample uses readable high contrast Vietnamese'],
        'inference':['Restaurant/order metaphor chosen for beginner explanation'],
        'rights':'Original diagrams and copy; local Arial not redistributed; synthetic audio provenance recorded.'}
    transcript={'schema_version':'1.0','revision':revision,'corrected':True,
        'origin':'Authored Vietnamese script, corrected before subtitle generation; not raw ASR',
        'segments':[{'id':s['id'],'start_frame':s['start_frame'],'end_frame':s['start_frame']+s['duration_frames'],'text':s['captions']} for s in scenes]}
    for name,kind,data in [('brief','brief',brief),('hooks','hooks',hooks),('style','style',style),('storyboard','storyboard',story),('transcript','transcript',transcript)]:
        path=p.root/'creative'/f'{name}.json'
        if not path.exists():atomic_json(path,validate(kind,data))
    if p.data()['state']=='DRAFT':p.transition('ANALYZING')
    if p.data()['state']=='ANALYZING':p.transition('CREATIVE_REVIEW')
    render_storyboard(p)
    p.checkpoint('creative-proposal')
    return p

def render_storyboard(project):
    story=validate('storyboard',read_json(project.root/'creative/storyboard.json'))
    brief=read_json(project.root/'creative/brief.json')
    cards=[]
    for scene in story['scenes']:
        start=scene['start_frame']/story['fps'];end=start+scene['duration_frames']/story['fps']
        cards.append(f'''<article id="{escape(scene['id'])}"><div class="phone"><small>{start:g}–{end:g}s / {escape(scene['component'])}</small>
          <h2>{escape(scene['title'])}</h2><div class="diagram">{escape(scene['visual'])}</div><pre>{escape(scene['body'])}</pre>
          <div class="caption">{escape(scene['captions'])}</div></div><section><h3>{escape(scene['id'])} · {end-start:g} giây</h3>
          <p><b>Nội dung:</b> {escape(scene['body'])}</p><p><b>Visual:</b> {escape(scene['visual'])}</p>
          <p><b>Motion:</b> {escape(scene['motion'])}</p><p><b>Voiceover:</b> {escape(scene['narration'])}</p>
          <p><b>Captions:</b> {escape(scene['captions'])}</p><p><b>SFX:</b> {escape(scene['sfx'])} · nhạc nền nhẹ, duck dưới giọng</p></section></article>''')
    links=''.join(f'<a href="#{escape(s["id"])}">{i+1}. {escape(s["id"])}</a>' for i,s in enumerate(story['scenes']))
    sources=''.join(f'<li><a href="{escape(s["url"],quote=True)}">{escape(s["id"])}</a>: {escape(s["claim"])}</li>' for s in brief['sources'])
    html='''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
    <title>Storyboard</title><style>*{box-sizing:border-box}body{margin:0;background:#0a1424;color:#edf5fc;font:16px Arial;line-height:1.55}
    header,main,footer{max-width:1250px;margin:auto;padding:28px}h1{font-size:36px;margin:0}small,b{color:#67e8c8}nav{display:flex;gap:8px;flex-wrap:wrap;margin:24px 0}a{color:#67e8c8}
    nav a{padding:8px 14px;border:1px solid #365269;border-radius:12px;text-decoration:none}article{display:grid;grid-template-columns:270px 1fr;gap:36px;margin:24px 0;padding:24px;border:1px solid #365269;border-radius:22px;background:#102238}
    .phone{aspect-ratio:9/16;padding:22px 18px;background:#142c44;border-radius:18px;display:flex;flex-direction:column;justify-content:space-between}h2{font-size:24px;line-height:1.3}.diagram{font-size:19px;display:flex;justify-content:space-between}.diagram span{color:#67e8c8}pre{white-space:pre-wrap;color:#67e8c8;font-size:17px}.caption{font-size:15px;border-top:2px solid #67e8c8;padding-top:14px}section{align-self:center}footer{color:#b5ccdf}@media(max-width:650px){article{grid-template-columns:1fr}.phone{max-width:270px;margin:auto}}</style>
    <header><small>GATE B · KHÔNG PHẢI PHÊ DUYỆT TỰ ĐỘNG</small><h1>'''+escape(brief['topic'])+'''</h1>
    <p>'''+str(len(story['scenes']))+' cảnh · '+str(story['fps'])+''' fps</p>
    <p>Gate B duyệt script, timing, visual, motion, voice/captions và audio plan.</p><nav>'''+links+'</nav></header><main>'+''.join(cards)+'</main><footer><h3>Nguồn và quyền</h3><ul>'+sources+'''</ul><p>Kiểm tra quyền assets và audio riêng trước sản xuất.</p></footer></html>'''
    dest=project.root/'creative/storyboard.html'
    dest.write_text(html,encoding='utf-8',newline='\n')
    return dest

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--project',help='Render storyboard from existing validated project JSON')
    args=parser.parse_args()
    print(render_storyboard(Project(args.project)) if args.project else initialize_rest().root/'creative/storyboard.html')
