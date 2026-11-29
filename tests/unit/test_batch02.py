"""Environment-independent hardening/creative/production contracts; no requests."""
import copy
import json
from pathlib import Path
from unittest.mock import patch
from tests.support import ProjectFixture
from tools.common import atomic_json,digest,read_json
from tools.validators.contracts import validate
from tools.adapters.gemini import analyze_video
from tools.scripts.production import caption_groups,srt,scene_html

class HardeningTests(ProjectFixture):
    def approved(self):
        p=self.p
        p.transition('ANALYZING');p.transition('CREATIVE_REVIEW')
        p.approve('A','unit-fixture-human');p.transition('STORYBOARD_REVIEW')
        p.approve('B','unit-fixture-human');p.transition('PRODUCING')
        return p

    def test_initial_middle_and_trailing_gaps_rejected(self):
        manifest=read_json(self.p.root/'production/manifest.json')
        a={'id':'a','version':1,'start_frame':0,'duration_frames':30,'source':'production/scenes/a.html','engine':'hyperframes','dependencies':[],'asset_ids':[]}
        b={**a,'id':'b','start_frame':30}
        manifest.update(duration_frames=60,scenes=[a,b]);validate('manifest',manifest)
        for index,start in [(0,1),(1,31)]:
            bad=copy.deepcopy(manifest);bad['scenes'][index]['start_frame']=start
            with self.assertRaises(ValueError):validate('manifest',bad)
        bad=copy.deepcopy(manifest);bad['duration_frames']=61
        with self.assertRaises(ValueError):validate('manifest',bad)

    def test_selective_revisions_preserve_mandatory_gates(self):
        p=self.approved();p.revise('a',impact='production',reason='approved palette accent')
        self.assertEqual({a['gate'] for a in p.data()['approvals']},{'A','B'})
        p.require_approval('B')
        self.assertTrue(all(a['carried_from_revision']==1 for a in p.data()['approvals']))
        p.revise(impact='storyboard');self.assertEqual({a['gate'] for a in p.data()['approvals']},{'A'})
        self.assertEqual(p.data()['state'],'STORYBOARD_REVIEW')
        with self.assertRaises(ValueError):p.transition('PRODUCING')
        p.revise(impact='content');self.assertEqual(p.data()['approvals'],[])
        with self.assertRaises(ValueError):p.require_approval('A')

    def test_scope_hash_prevents_silent_brief_change(self):
        p=self.approved()
        # Direct edit without a declared revision must never bypass Gate A.
        atomic_json(p.root/'creative/brief.json',{'changed':'unapproved content'})
        with self.assertRaises(ValueError):p.require_approval('B')

    def test_gemini_cache_seal_raw_and_identity(self):
        p=self.p;source=p.root/'input/test.mp4';source.write_bytes(b'synthetic-mp4-unit-data')
        calls=[]
        def fake(*args):
            calls.append(1)
            text={'visible_text':['test'],'motion':'moving','audio':'not verified','uncertainties':[]}
            return 200,{'candidates':[{'content':{'parts':[{'text':json.dumps(text)}]}}]},{}
        r,hit=analyze_video(p,'input/test.mp4',upload_allowed=True,free_confirmed=True,requester=fake,quota_path=self.base/'quota.json')
        self.assertFalse(hit)
        r2,hit=analyze_video(p,'input/test.mp4');self.assertTrue(hit);self.assertEqual(len(calls),1)
        atomic_json(p.root/r['raw_result'],{'tampered':True})
        r3,hit=analyze_video(p,'input/test.mp4');self.assertFalse(hit);self.assertEqual(r3['status'],'fallback')
        cache=p.root/'cache/gemini'/(r['cache_key']+'.json')
        altered=read_json(cache);altered['model']='wrong-model';atomic_json(cache,altered)
        _,hit=analyze_video(p,'input/test.mp4');self.assertFalse(hit)
        # Even a recomputed seal cannot make an input/model mismatch valid.
        cache.with_suffix('.sha256').write_text(digest(cache))
        _,hit=analyze_video(p,'input/test.mp4');self.assertFalse(hit);self.assertEqual(len(calls),1)
        cache.write_text('{}')
        _,hit=analyze_video(p,'input/test.mp4');self.assertFalse(hit);self.assertEqual(len(calls),1)

    def test_gate_b_required_before_render_and_speech(self):
        from tools.scripts.production import build
        from tools.adapters.speech import synthesize
        with self.assertRaises(ValueError):build(self.p,'draft')
        with self.assertRaises(ValueError):synthesize(self.p,authorized=True)

    def test_handoff_cannot_bypass_failed_media_qa(self):
        from tools.scripts.production import handoff
        p=self.approved()
        with patch('tools.validators.media.validate_media',return_value={'passed':False}):
            with self.assertRaises(ValueError):handoff(p,'-not-valid')
        self.assertFalse(any((p.root/'output').glob('handoff-*')))

    def test_caption_correction_and_srt(self):
        transcript={'corrected':False,'segments':[]}
        with self.assertRaises(ValueError):caption_groups(transcript,30)
        transcript={'corrected':True,'segments':[{'start_frame':0,'end_frame':120,'text':'Đây là phụ đề tiếng Việt đã sửa.'}]}
        groups=caption_groups(transcript,30)
        self.assertEqual(' '.join(g['text'] for g in groups),transcript['segments'][0]['text'])
        self.assertTrue(all(0<=g['start']<g['end']<=4 for g in groups))
        self.assertIn('00:00:00,100 -->',srt(groups))

    def test_scene_compiler_is_deterministic_and_scales(self):
        scene={'id':'intro','title':'REST API','body':'POST /orders','duration_frames':120,'component':'request','accent':'#67e8c8'}
        small=scene_html(scene,360,640,30)
        self.assertEqual(small,scene_html(scene,360,640,30))
        self.assertIn('data-width="360"',small);self.assertIn('font-size:26px',small)
        self.assertNotIn('Date.now',small);self.assertNotIn('Math.random',small)
        footage=scene_html(scene,360,640,30,'assets/test.mp4')
        self.assertIn('muted playsinline',footage)
        self.assertNotIn('id="intro-panel" class="clip"',footage)
        response=scene_html({**scene,'component':'response'},360,640,30)
        self.assertIn('class="node">SERVER</div>',response)
        self.assertIn('class="node right">APP</div>',response)

    def test_supplied_audio_permission_and_active_mix_staleness(self):
        from tools.adapters.speech import supplied
        from tools.adapters.audio import active_mix
        p=self.approved();original=p.root/'input/voice.wav';original.write_bytes(b'licensed-test-fixture')
        with self.assertRaises(ValueError):supplied(p,'input/voice.wav','')
        path=supplied(p,'input/voice.wav','Explicit unit fixture permission')
        self.assertEqual(path.read_bytes(),original.read_bytes())
        mix=p.root/'production/audio/test-mix.wav';mix.write_bytes(b'old-mix')
        atomic_json(p.root/'production/audio/current-mix.json',{'path':mix.relative_to(p.root).as_posix(),'sha256':digest(mix),'voice_sha256':'0'*64})
        with self.assertRaises(ValueError):active_mix(p)
