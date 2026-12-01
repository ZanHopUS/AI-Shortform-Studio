"""Deterministic creative proposals; selection does not approve Gate A or B."""
from tools.common import atomic_json,read_json
from tools.workflows.music.effects import catalog

CONCEPTS=(
    {'id':'cinematic','style':'S03','typography':'T05','animation':'TA05','transition':'TR01',
     'title':'Cinematic lyric arc','layout':'Subject-first framing, one lyric phrase at a time, restrained serif emphasis.',
     'motion':'Slow reveal and gentle dissolve between approved scenes.',
     'inference':'Assumes the source has negative space and supports a reflective mood.'},
    {'id':'kinetic','style':'S08','typography':'T04','animation':'TA02','transition':'TR04',
     'title':'Beat-led kinetic type','layout':'Large short phrases with alternating placement and a clear contrast anchor.',
     'motion':'Bounded movement on user-verified beat events; no automatic flash density.',
     'inference':'Assumes the selected excerpt has stable, manually verified accents.'},
    {'id':'minimal','style':'S07','typography':'T01','animation':'TA01','transition':'TR01',
     'title':'Minimal emotional caption','layout':'Compact centered line, ample negative space and soft tonal hierarchy.',
     'motion':'Short fade/blur reveal with no decorative overlay.',
     'inference':'Assumes lyrics and image should remain the dominant content.'},
)

TREATMENT_FIELDS=('id','title','story','palette','typography_direction','pacing','layout',
                  'camera','effects_direction','lyrics_presentation')


def contextual_treatments(value):
    if not isinstance(value,dict) or not value.get('brief','').strip() or not value.get('evidence'):
        raise ValueError('Contextual proposals require a brief and observed evidence')
    concepts=value.get('concepts',[])
    if len(concepts)!=3 or any(not all(isinstance(c.get(k),str) and c[k].strip() for k in TREATMENT_FIELDS) for c in concepts):
        raise ValueError('Provide three complete, project-specific treatments')
    for field in ('id','story','pacing','layout'):
        if len({concept[field].strip().casefold() for concept in concepts})!=3:
            raise ValueError('Treatments must offer distinct story, pacing and layout')
    return concepts


def propose(project, context=None):
    state=project.data()
    if state.get('workflow')!='music':raise ValueError('Music project required')
    music=read_json(project.root/'music/music.json');known=catalog();cards=[]
    for item in CONCEPTS:
        cards.append({**item,'capabilities':{
            'style':known['styles'][item['style']]['status'],
            'typography':known['typography'][item['typography']]['status'],
            'animation':known['animation'][item['animation']]['status'],
            'transition':known['transitions'][item['transition']]['status']},
            'approval_required':'Gate A; storyboard and exact element timings require Gate B'})
    document={'schema_version':'1.0','project_id':state['id'],'revision':state['current_revision'],
        'creative_mode':music['mode'],'workflow_mode':music.get('workflow_mode','Balanced'),
        'evidence':['Local effect catalog and current capability registry'],
        'candidates':cards,'selected_id':None,'gate_a_approval':None,'gate_b_approval':None}
    if context is not None:
        document.update(brief=context['brief'],evidence=context['evidence'],
                        candidates=contextual_treatments(context),status='contextual creative proposals')
    else:
        document['status']='starter directions pending project-specific creative treatment'
    target=project.root/'creative'/f"style-proposals-r{state['current_revision']}.json"
    if target.exists():raise FileExistsError('Proposal file exists; preserve prior review')
    atomic_json(target,document);project.checkpoint('music-style-proposals')
    return target
