"""Small explicit Music effect catalog; support states describe this renderer only."""
from copy import deepcopy

STYLES={
    'S01':{'name':'Monochrome','backend':'ffmpeg:hue=s=0','status':'implemented'},
    'S02':{'name':'Vintage Film','backend':'ffmpeg:colorbalance','status':'implemented'},
    'S03':{'name':'Cinematic','backend':'ffmpeg:eq','status':'implemented'},
    'S04':{'name':'Dreamy','backend':'ffmpeg:eq','status':'implemented'},
    'S05':{'name':'Dark Mood','backend':'ffmpeg:eq+colorbalance','status':'implemented'},
    'S06':{'name':'Romantic','backend':'ffmpeg:colorbalance','status':'implemented'},
    'S07':{'name':'Minimal','backend':'none','status':'implemented'},
    'S08':{'name':'Energetic','backend':'ffmpeg:eq','status':'implemented'},
    'S09':{'name':'Anime Aesthetic','backend':'ffmpeg:eq','status':'partial:basic grade only'},
    'S10':{'name':'Experimental','backend':'ffmpeg:hue','status':'partial:basic grade only'},
}
TYPOGRAPHY={
    'T01':{'family':'sans-serif','font':'Arial','status':'implemented:line captions'},
    'T02':{'family':'sans-serif','font':'Arial','status':'implemented:requires verified word timing'},
    'T03':{'family':'sans-serif','font':'Arial','status':'implemented:requires verified word timing'},
    'T04':{'family':'display','font':'Arial','status':'implemented:static position move'},
    'T05':{'family':'serif','font':'Georgia','status':'implemented:highlighted phrase'},
    'T06':{'family':'serif','font':'Georgia','status':'implemented:italic quote'},
}
ANIMATION={
    'TA01':{'name':'Reveal','status':'partial:ASS fade/blur'},
    'TA02':{'name':'Kinetic','status':'partial:ASS move; no per-glyph stagger'},
    'TA03':{'name':'Audio reactive','status':'partial:manual beat accent; no live amplitude mapping'},
    'TA04':{'name':'Advanced','status':'not_supported_by_current_ffmpeg_music_renderer'},
    'TA05':{'name':'Cinematic','status':'partial:ASS fade/blur/quote'},
}
TRANSITIONS={
    'TR01':{'name':'Basic cut/fade/dissolve','status':'partial:single-shot fades only'},
    'TR02':{'name':'Cinematic blur/film burn/light','status':'not_tested'},
    'TR03':{'name':'Dynamic zoom/spin/whip','status':'not_tested'},
    'TR04':{'name':'Beat sync','status':'partial:bounded manual beat accent'},
    'TR05':{'name':'Mask/match cut/object reveal','status':'not_supported_by_current_music_renderer'},
    'TR06':{'name':'Morph/3D/loop','status':'not_supported_by_current_music_renderer'},
}
VFX={
    'grain':{'status':'not_tested'},'light-leak':{'status':'not_tested'},'glow':{'status':'partial:ASS blur only'},
    'rain':{'status':'not_tested'},'particles':{'status':'not_tested'},'motion-blur':{'status':'not_tested'},
    'glitch-rgb':{'status':'not_tested'},'lens-flare':{'status':'not_tested'},
    'vignette':{'status':'implemented:bounded scene angle','backend':'ffmpeg:vignette'},
    'double-exposure':{'status':'not_tested'},'audio-spectrum':{'status':'not_tested'},
}

STYLE_FILTERS={'S01':'hue=s=0','S02':'colorbalance=rs=.04:bs=-.02',
    'S03':'eq=contrast=1.06:saturation=.95','S04':'eq=contrast=.92:saturation=.90',
    'S05':'eq=brightness=-.015:contrast=1.04:saturation=.75,colorbalance=rs=-.03:bs=.05',
    'S06':'colorbalance=rs=.04:bs=.02','S07':None,
    'S08':'eq=contrast=1.10:saturation=1.12','S09':'eq=contrast=1.08:saturation=1.08','S10':'hue=h=8'}

def catalog():
    """Return a defensive copy for UI/report generation."""
    return {'styles':deepcopy(STYLES),'typography':deepcopy(TYPOGRAPHY),
            'animation':deepcopy(ANIMATION),'transitions':deepcopy(TRANSITIONS),'vfx':deepcopy(VFX)}

def validate_selection(*, style='S07', typography='T01', animation=None, transition=None):
    if style not in STYLES:raise ValueError('Unknown Music style ID')
    if typography not in TYPOGRAPHY:raise ValueError('Unknown Music typography ID')
    if animation is not None and animation not in ANIMATION:raise ValueError('Unknown animation ID')
    if transition is not None and transition not in TRANSITIONS:raise ValueError('Unknown transition ID')
    return {'style':style,'typography':typography,'animation':animation,'transition':transition,
            'style_status':STYLES[style]['status'],
            'animation_status':ANIMATION[animation]['status'] if animation else None,
            'transition_status':TRANSITIONS[transition]['status'] if transition else None}
