"""Operation presets that reduce effort without reducing gates or output quality."""

WORKFLOWS={
    'Quick':{'analysis':'cached/local essentials','concepts':3,'creative_review':'one pass',
        'captions':'line timing unless word timing verified','render_profiles':['requested final'],
        'gate_policy':'A/B/C required','quality_reduction':False},
    'Balanced':{'analysis':'cached local analysis + targeted review','concepts':3,'creative_review':'one pass',
        'captions':'line timing unless word timing verified','render_profiles':['requested preview','one final'],
        'gate_policy':'A/B/C required','quality_reduction':False},
    'Creative Pro':{'analysis':'references + local analysis + reviewed style evidence','concepts':3,
        'creative_review':'one pass; one bounded revision if requested',
        'captions':'line timing unless word timing verified','render_profiles':['requested preview','one final'],
        'gate_policy':'A/B/C required','quality_reduction':False},
}

def workflow_plan(mode='Balanced'):
    if mode not in WORKFLOWS:raise ValueError('Unknown workflow mode')
    return {'mode':mode,**WORKFLOWS[mode]}
