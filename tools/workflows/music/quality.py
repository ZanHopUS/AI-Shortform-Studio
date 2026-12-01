"""Technical Music QA and exact-artifact handoff; manual review remains explicit."""
import json
import re
import shutil
import subprocess
import zipfile
from fractions import Fraction
from tools.common import atomic_json, digest, executable, read_json, relative, utc
from tools.adapters import media
from tools.workflows.music.analysis import require_rights
from tools.validators.timeline import round_half_up

WEIGHTS={'M01':(30,20,10,20,5,10,5),'M02':(15,30,15,20,10,5,5),
         'M03':(20,20,30,5,10,10,5),'M04':(35,10,10,5,25,10,5),
         'M05':(20,15,10,30,10,10,5)}
MQS_CATEGORIES=('music_sync','emotion','image','typography','motion','creativity','technical')


def mqs(mode, ratings):
    """Compute only from explicit per-category human/evidence ratings; never infer missing scores."""
    if mode not in WEIGHTS:raise ValueError('Unknown MQS mode')
    if sum(WEIGHTS[mode])!=100:return {'score':None,'status':'blocked','reason':'Approved source weights do not sum to 100; user decision required'}
    if set(ratings)!=set(MQS_CATEGORIES):return {'score':None,'status':'partial','reason':'Missing category ratings'}
    if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not 0<=x<=100 for x in ratings.values()):
        raise ValueError('Ratings must be between 0 and 100')
    weights=dict(zip(MQS_CATEGORIES,WEIGHTS[mode]))
    return {'score':round(sum(ratings[k]*weights[k] for k in MQS_CATEGORIES)/100,2),
            'status':'rated','weights':weights,'ratings':ratings}


def narration_timeline_coverage(timeline, lyrics, *, tolerance_us=150_000):
    """Check caption intervals are covered by a voice-role timeline clip.

    This is structural timeline coverage only; it does not claim ASR or prove
    every spoken word is audible.
    """
    voices=[(e['start_us'],e['end_us']) for track in timeline['tracks']
        if track['kind']=='audio' for e in track['elements']
        if e.get('params',{}).get('role')=='voice']
    if not voices:return {'status':'not_applicable','covered_lines':0,'line_count':len(lyrics.get('segments',[]))}
    lines=lyrics.get('segments',[])
    results=[]
    for line in lines:
        intervals=sorted((max(line['start_us'],start),min(line['end_us'],end)) for start,end in voices
                         if start<line['end_us'] and end>line['start_us'])
        covered=0;left=right=None
        for start,end in intervals:
            if right is None:left,right=start,end
            elif start<=right:right=max(right,end)
            else:covered+=right-left;left,right=start,end
        if right is not None:covered+=right-left
        duration=line['end_us']-line['start_us']
        results.append({'line_id':line['id'],'covered_us':covered,'duration_us':duration,
                        'covered':covered+tolerance_us>=duration})
    count=sum(item['covered'] for item in results)
    return {'status':'pass' if lines and count==len(lines) else 'fail',
            'covered_lines':count,'line_count':len(lines),'lines':results,
            'method':'voice-track interval union vs caption intervals; no acoustic/ASR verification'}


def technical_qa(project, output):
    project.require_approval('B');path=relative(project.root,output);receipt=read_json(path.with_suffix('.render.json'))
    state=project.data();timeline=read_json(project.root/'production/timeline.json');info=media.metadata(path)
    video=next(s for s in info['streams'] if s['codec_type']=='video');audio=next((s for s in info['streams'] if s['codec_type']=='audio'),None)
    expected=round_half_up(Fraction(timeline['duration_us']*timeline['fps']['num'],1_000_000*timeline['fps']['den']))
    media.command('ffmpeg',['-nostdin','-v','error','-xerror','-i',path,'-map','0:v','-map','0:a','-f','null','-'])
    import numpy as np
    pcm,_=media.pcm(path);peak=float(np.max(np.abs(pcm))) if len(pcm) else 0
    measure=subprocess.run([executable('ffmpeg'),'-hide_banner','-nostdin','-i',str(path),'-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,encoding='utf8',errors='replace',timeout=180)
    match=re.search(r'\{\s*"input_i".*?\}',measure.stderr,re.S);loud=json.loads(match.group()) if match else None
    checks={'resolution':(video['width'],video['height'])==(state['profile']['width'],state['profile']['height']),
            'fps':Fraction(video['avg_frame_rate'])==Fraction(timeline['fps']['num'],timeline['fps']['den']),
            'frames':int(video['nb_read_frames'])==expected,'duration':abs(float(info['format']['duration'])-timeline['duration_us']/1e6)<.06,
            'video_h264':video['codec_name']=='h264','pixel_format':video['pix_fmt']=='yuv420p',
            'audio_aac_48k':bool(audio and audio['codec_name']=='aac' and int(audio['sample_rate'])==48000),
            'full_decode':True,'audio_present':peak>.001,'sample_peak_not_clipped':peak<1,
            'revision':receipt['revision']==state['current_revision'],'output_checksum':digest(path)==receipt['sha256'],
            'timeline_checksum':digest(project.root/'production/timeline.json')==receipt['timeline_sha256'],
            'caption_checksum':digest(project.root/'production/captions/music.ass')==receipt['caption_sha256'],
            'audio_mix_checksum':digest(relative(project.root,receipt['mix_path']))==receipt['mix_sha256'],
            'asset_checksums':all(digest(relative(project.root,a['path']))==a['sha256'] for a in read_json(project.root/'assets.json')['assets']),
            'gate_scope':receipt['gate_a_hash']==project.gate_hash('A') and receipt['gate_b_hash']==project.gate_hash('B')}
    track=read_json(project.root/'music/music.json')['track'];require_rights(project,track['asset_id'],receipt['destination'])
    from tools.workflows.music.lyrics import require_rights as require_lyric_rights
    require_lyric_rights(read_json(project.root/'music/lyrics.json'),receipt['destination'])
    translation=project.root/'music/translation.json'
    if translation.exists():require_lyric_rights(read_json(translation),receipt['destination'])
    narration=narration_timeline_coverage(timeline,read_json(project.root/'music/lyrics.json'))
    narration_ok=narration['status'] in ('pass','not_applicable')
    checks['narration_timeline_coverage']=narration_ok
    result={'passed':all(checks.values()),'checks':checks,'peak_sample':peak,'loudness':loud,'created_at':utc(),
            'narration_coverage':narration,
            'qa01_qa10':{'technical':'PASS' if all(checks.values()) else 'FAIL','audio':'PARTIAL: listening required',
                         'lyrics':'PARTIAL: human timing review required','typography':'NOT_REVIEWED','visual':'NOT_REVIEWED',
                         'motion':'NOT_REVIEWED','emotion':'NOT_REVIEWED','creative':'NOT_REVIEWED',
                         'platform':'NOT_REVIEWED','rights':'USER_DECLARED_FOR_DESTINATION'},
            'mqs':None,'limitations':['No fabricated MQS; human review and Gate C remain required.',
                                       'Actual platform safe zone and word timing are not verified.']}
    atomic_json(project.root/'reviews'/f"music-technical-qa-r{state['current_revision']}.json",result);return result


def package(project, output):
    qa=technical_qa(project,output)
    if not qa['passed']:raise ValueError('Technical QA failed')
    src=relative(project.root,output);receipt=read_json(src.with_suffix('.render.json'))
    folder=project.root/'output'/('mvp-music-'+receipt['sha256'][:12])
    if folder.exists():
        old=read_json(folder/'handoff.json')
        if old.get('source_sha256')==receipt['sha256'] and verify_handoff(project,folder,old):return folder
        raise FileExistsError('Unverified package exists; preserve it')
    folder.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(src,folder/'video.mp4')
    mixed=relative(project.root,receipt['mix_path'])
    if digest(mixed)!=receipt['mix_sha256']:raise ValueError('Mixed audio checksum mismatch')
    shutil.copyfile(mixed,folder/'mix.wav')
    shutil.copyfile(project.root/'production/captions/music.srt',folder/'captions.srt')
    shutil.copyfile(project.root/'production/captions/music.ass',folder/'captions.ass')
    assets=read_json(project.root/'assets.json')['assets']
    credits=['Source credits and use scope',f"Destination: {receipt['destination']}",
             'Edits may include excerpting, color treatment, motion and audio mixing.']
    for asset in assets:
        credits.extend((f"{asset['provenance']} | {asset['license']}",
                        *asset['restrictions']))
    (folder/'credits.txt').write_text('\n'.join(credits)+'\n',encoding='utf-8')
    if (project.root/'music/translation.json').exists():
        shutil.copyfile(project.root/'production/captions/translation.srt',folder/'translation.srt')
    storyboard=project.root/'creative'/f"storyboard-r{receipt['revision']}.html"
    if not storyboard.exists():storyboard=project.root/'creative/storyboard.html'
    with zipfile.ZipFile(folder/'editable-source.zip','x',zipfile.ZIP_DEFLATED) as z:
        for name in ('production/timeline.json','production/manifest.json','music/music.json','music/lyrics.json','assets.json','production/captions/music.ass'):
            z.write(project.root/name,name)
        z.write(storyboard,'creative/storyboard.html')
        if (project.root/'music/translation.json').exists():
            z.write(project.root/'music/translation.json','music/translation.json')
            z.write(project.root/'production/captions/translation.srt','production/captions/translation.srt')
        sample=project.root/'preview'/f"style-sample-r{receipt['revision']}.png"
        if sample.exists():z.write(sample,'preview/'+sample.name)
        z.write(folder/'credits.txt','credits.txt')
        for asset in assets:
            origin=relative(project.root,asset['path'])
            if digest(origin)!=asset['sha256']:raise ValueError('Source asset checksum mismatch')
            z.write(origin,asset['path'])
        lyrics=read_json(project.root/'music/lyrics.json')
        if lyrics.get('source_sha256'):
            lyric_source=relative(project.root,lyrics['source'])
            if digest(lyric_source)!=lyrics['source_sha256']:raise ValueError('Lyrics source checksum mismatch')
            z.write(lyric_source,lyrics['source'])
        if (project.root/'music/translation.json').exists():
            translated=read_json(project.root/'music/translation.json')
            if translated.get('source_sha256') and translated['source'] not in z.namelist():
                source=relative(project.root,translated['source'])
                if digest(source)!=translated['source_sha256']:raise ValueError('Translation source checksum mismatch')
                z.write(source,translated['source'])
        z.writestr('README.txt','Private local source bundle contains user media. Do not redistribute assets without applicable rights.\n')
    record={'revision':receipt['revision'],'source_sha256':receipt['sha256'],'technical_qa':qa,
            'gate_a_hash':project.gate_hash('A'),'gate_b_hash':project.gate_hash('B'),
            'timeline_sha256':receipt['timeline_sha256'],'destination':receipt['destination'],
            'output_resolution':[receipt['width'],receipt['height']],
            'standard_profile_dimensions':receipt.get('standard_profile_dimensions'),
            'user_approved_output_override':receipt.get('user_approved_output_override'),
            'source_dimensions':receipt.get('source_dimensions'),'source_scaled':receipt.get('source_scaled'),
            'files':{p.name:digest(p) for p in folder.iterdir() if p.is_file()},'status':'human-final-approval-pending'}
    atomic_json(folder/'handoff.json',record);return folder


def verify_handoff(project,folder,record):
    if record.get('gate_a_hash')!=project.gate_hash('A') or record.get('gate_b_hash')!=project.gate_hash('B'):
        return False
    if record.get('timeline_sha256')!=digest(project.root/'production/timeline.json'):return False
    for name,checksum in record.get('files',{}).items():
        if digest(relative(folder,name))!=checksum:return False
    for asset in read_json(project.root/'assets.json')['assets']:
        if digest(relative(project.root,asset['path']))!=asset['sha256']:return False
    return True


def record_review(project, output, review):
    """Record human findings on an exact video and compute MQS only when rated."""
    project.require_approval('B')
    path=relative(project.root,output)
    artifact=digest(path)
    if review.get('output_sha256')!=artifact or not str(review.get('reviewer','')).strip():
        raise ValueError('Use the exact reviewed video SHA-256 and reviewer')
    stages=review.get('checks',{})
    expected={'QA01','QA02','QA03','QA04','QA05','QA06','QA07','QA08','QA09','QA10'}
    if set(stages)!=expected:
        raise ValueError('Review must account for QA01 through QA10')
    for result in stages.values():
        if result.get('status') not in ('VERIFIED','PARTIAL','BLOCKED','NOT_TESTED','NOT_APPLICABLE'):
            raise ValueError('Invalid QA review status')
        if not isinstance(result.get('evidence'),str) or not result['evidence'].strip():
            raise ValueError('Every QA item needs an observation or reason')
    issue_fields={'severity','start_us','end_us','element','evidence','suggestion','status'}
    for issue in review.get('issues',[]):
        if (not issue_fields<=set(issue) or not 0<=issue['start_us']<=issue['end_us']
                or issue['severity'] not in ('critical','major','minor','suggestion')
                or issue['status'] not in ('open','resolved','accepted')):
            raise ValueError('Issues require timing, element, severity, evidence, suggestion and status')
    mode=read_json(project.root/'music/music.json')['mode']
    score=mqs(mode,review.get('ratings',{}))
    if score['score'] is not None and any(result['status'] in ('BLOCKED','NOT_TESTED','PARTIAL') for result in stages.values()):
        raise ValueError('Complete review evidence before assigning a full MQS')
    published={**review,'mqs':score,'revision':project.data()['current_revision'],'created_at':utc()}
    target=project.root/'reviews'/f'music-human-{artifact[:16]}.json'
    if target.exists():
        raise FileExistsError('Exact-artifact review already exists')
    atomic_json(target,published)
    return target


def require_no_critical_review_issue(project, output_sha256):
    path=project.root/'reviews'/f'music-human-{output_sha256[:16]}.json'
    if path.exists():
        record=read_json(path)
        if record['output_sha256']!=output_sha256:
            raise ValueError('Music review checksum differs from the deliverable')
        if any(item['severity']=='critical' and item['status']!='resolved' for item in record.get('issues',[])):
            raise ValueError('Gate C blocked by unresolved Music review findings')
