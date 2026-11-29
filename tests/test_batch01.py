"""Focused P2/P3 regression. No installs, network or real API quota consumed."""
import copy
from pathlib import Path
import shutil
import tempfile
import unittest
import contextlib
import io
import json
import runpy
import urllib.error
from unittest.mock import patch
from tools.common import ROOT, atomic_json, read_json, relative
from tools.scripts.workspace import Project
from tools.validators.contracts import frame_to_sample,validate
from tools.adapters.analysis import analyze
from tools.adapters.gemini import QuotaGuard,analyze_video

class ProjectFixture(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir=ROOT/'artifacts/batch01')
        self.base=Path(self.tmp.name)
        self.p=Project.create('alpha',self.base)
        self.q=Project.create('beta',self.base)
    def tearDown(self):
        assert self.base.resolve().is_relative_to((ROOT/'artifacts/batch01').resolve())
        self.tmp.cleanup()

class ContractsTests(ProjectFixture):

    def test_isolation_and_invalid_input(self):
        self.p.transition('ANALYZING')
        self.assertEqual(self.q.data()['state'],'DRAFT')
        for name in ('../escape','C:/absolute','../beta','ALPHA'):
            with self.assertRaises(ValueError): Project(name,self.base)
        for path in ('../outside','C:/outside','/outside','input/../../outside',r'input\..\..\outside'):
            with self.assertRaises(ValueError): relative(self.p.root,path)
        bad=self.p.data();bad['profile']['fps']['den']=0
        with self.assertRaises(Exception): validate('project',bad)
        bad=self.p.data();bad['timeline_authority']['composition']='../beta/project.json'
        with self.assertRaises(Exception): validate('project',bad)
        with self.assertRaises(FileExistsError): Project.create('alpha',self.base)

    def test_approval_gates_and_invalidation(self):
        with self.assertRaises(ValueError): self.p.transition('APPROVED')
        for state in ('ANALYZING','CREATIVE_REVIEW'): self.p.transition(state)
        with self.assertRaises(ValueError): self.p.transition('STORYBOARD_REVIEW')
        self.p.approve('A','test-human-fixture')
        self.p.transition('STORYBOARD_REVIEW')
        self.p.approve('B','test-human-fixture')
        self.p.transition('PRODUCING');self.p.transition('REVIEWING')
        with self.assertRaises(ValueError): self.p.transition('APPROVED')
        self.p.approve('C','test-human-fixture');self.p.transition('APPROVED')
        self.p.transition('EXPORTED')
        with self.assertRaises(ValueError): self.p.transition('PUBLISHED')
        self.p.revise('scene-1')
        self.assertEqual(self.p.data()['approvals'],[])
        self.assertEqual(self.p.data()['state'],'CREATIVE_REVIEW')

    def test_checkpoint_resume_rollback_versions(self):
        original=self.p.checkpoint('original')
        self.p.revise('scene-1')
        export=self.p.reserve_export()
        relative(self.p.root,'input/original.txt').write_text('preserve')
        latest=self.p.checkpoint('latest')
        (self.p.root/'project.json').write_text('{interrupted')
        self.p.resume()
        self.assertEqual(self.p.data()['current_revision'],2)
        self.p.rollback(original)
        self.assertEqual(self.p.data()['current_revision'],3)
        self.assertEqual(relative(self.p.root,'input/original.txt').read_text(),'preserve')
        self.assertNotEqual(self.p.reserve_export(),export)
        self.p.revise('scene-1')
        self.assertEqual(self.p.data()['scene_versions']['scene-1'],2)
        self.assertEqual(self.q.data()['current_revision'],1)
        snap=read_json(self.p.root/'revisions'/f'{latest}.json')
        snap['documents']['project.json']['state']='ARCHIVED'
        atomic_json(self.p.root/'revisions'/f'{latest}.json',snap)
        with self.assertRaises(ValueError): self.p.restore(latest)

    def test_manifest_semantics_and_rounding(self):
        manifest=read_json(self.p.root/'production/manifest.json')
        scene={'id':'scene-1','version':1,'start_frame':0,'duration_frames':60,
            'source':'production/scenes/scene-1/v0001.html','engine':'hyperframes','dependencies':[],'asset_ids':[]}
        manifest.update(duration_frames=60,scenes=[scene])
        validate('manifest',manifest)
        bad=copy.deepcopy(manifest);bad['duration_frames']=59
        with self.assertRaises(ValueError):validate('manifest',bad)
        bad=copy.deepcopy(manifest);bad['scenes'].append(scene)
        with self.assertRaises(ValueError):validate('manifest',bad)
        self.assertEqual(frame_to_sample(30,{'num':30,'den':1}),48000)
        self.assertEqual(frame_to_sample(30000,{'num':30000,'den':1001}),48048000)

    def test_scene_versions_are_immutable_and_portable(self):
        old=self.p.save_scene('scene-1','<h1>Xin chào</h1>',0,180)
        cp=self.p.checkpoint('scene-one')
        new=self.p.save_scene('scene-1','<h1>Chào bạn</h1>',0,180)
        self.assertNotEqual(old,new)
        self.assertIn('Xin chào',relative(self.p.root,old).read_text(encoding='utf-8'))
        self.p.rollback(cp)
        self.assertEqual(read_json(self.p.root/'production/manifest.json')['scenes'][0]['source'],old)
        moved=self.base/'relocated'
        shutil.copytree(self.p.root,moved)
        self.assertEqual(read_json(moved/'project.json')['id'],'alpha')
        self.assertTrue(relative(moved,old).is_file())
        # Simulate a source written before a process died ahead of checkpoint.
        orphan=relative(self.p.root,'production/scenes/scene-1/v0003.html')
        orphan.write_text('preserved orphan',encoding='utf-8')
        recovered=self.p.save_scene('scene-1','<h1>Recovered</h1>',0,180)
        self.assertTrue(recovered.endswith('v0004.html'))
        self.assertEqual(orphan.read_text(encoding='utf-8'),'preserved orphan')

class MediaTests(ProjectFixture):
    def test_known_cuts_keyframes_and_beats(self):
        from tools.adapters import media
        fixture=ROOT/'artifacts/batch01/fixtures/cuts-clicks.mp4'
        truth=read_json(fixture.parent/'ground-truth.json')
        cuts=media.scenes(fixture)['cut_candidates_seconds']
        self.assertEqual(len(cuts),2)
        for found,wanted in zip(cuts,truth['cuts_seconds']):self.assertAlmostEqual(found,wanted,delta=.04)
        frames=media.keyframes(fixture,self.base/'keyframes')
        self.assertGreaterEqual(len(frames['files']),3)
        beat=media.beats(fixture)
        self.assertEqual(len(beat['beat_seconds']),len(truth['clicks_seconds']))
        for found,wanted in zip(beat['beat_seconds'],truth['clicks_seconds']):self.assertAlmostEqual(found,wanted,delta=.03)
        self.assertAlmostEqual(beat['estimated_bpm'],120,delta=2)
    def test_cache_hit_and_invalidation(self):
        source=ROOT/'artifacts/batch01/hyperframes-vi.mp4'
        self.assertTrue(source.is_file(),'Run P1-R HyperFrames render first')
        shutil.copyfile(source,self.p.root/'input/sample.mp4')
        a,hit=analyze(self.p,'input/sample.mp4','metadata')
        self.assertFalse(hit)
        with patch('tools.adapters.analysis.media.metadata',side_effect=AssertionError('re-analysis on cache hit')):
            b,hit=analyze(self.p,'input/sample.mp4','metadata')
        self.assertTrue(hit);self.assertEqual(a['cache_key'],b['cache_key'])
        with (self.p.root/'input/sample.mp4').open('ab') as stream:stream.write(b'changed')
        c,hit=analyze(self.p,'input/sample.mp4','metadata')
        self.assertFalse(hit);self.assertNotEqual(a['cache_key'],c['cache_key'])
        with patch('tools.adapters.analysis.media.versions',return_value={'ffmpeg':'changed','ffprobe':'changed'}):
            d,hit=analyze(self.p,'input/sample.mp4','metadata')
        self.assertFalse(hit);self.assertNotEqual(c['cache_key'],d['cache_key'])
        x,_=analyze(self.p,'input/sample.mp4','scenes',{'threshold':.3})
        y,hit=analyze(self.p,'input/sample.mp4','scenes',{'threshold':.4})
        self.assertFalse(hit);self.assertNotEqual(x['cache_key'],y['cache_key'])

    def test_quota_and_429_no_request_storm(self):
        shutil.copyfile(ROOT/'artifacts/batch01/hyperframes-vi.mp4',self.p.root/'input/sample.mp4')
        calls=[]
        def fake(*args):calls.append(1);return 429,{}, {'retry_after':'120'}
        quota=self.base/'test-quota.json'
        record,_=analyze_video(self.p,'input/sample.mp4',upload_allowed=True,free_confirmed=True,
            requester=fake,quota_path=quota)
        self.assertEqual(record['status'],'fallback')
        record,_=analyze_video(self.p,'input/sample.mp4',upload_allowed=True,free_confirmed=True,
            requester=fake,quota_path=quota)
        self.assertEqual(len(calls),1)
        self.assertEqual(record['findings']['reason'],'cooldown')
        self.assertFalse((self.p.root/'cache/gemini').exists())

    def test_guard_caps_and_no_consent(self):
        limits={'rpm':1,'tpm':100,'rpd':2}
        guard=QuotaGuard(self.base/'guard.json',limits,clock=lambda:100000)
        self.assertFalse(guard.reserve(101)[0]);self.assertTrue(guard.reserve(50)[0])
        self.assertEqual(guard.reserve(50),(False,'local-rpm'))
        later=QuotaGuard(self.base/'guard.json',limits,clock=lambda:100061)
        self.assertTrue(later.reserve(50)[0])
        later=QuotaGuard(self.base/'guard.json',limits,clock=lambda:100122)
        self.assertEqual(later.reserve(50),(False,'local-rpd'))
        shutil.copyfile(ROOT/'artifacts/batch01/hyperframes-vi.mp4',self.p.root/'input/sample.mp4')
        with patch('tools.adapters.gemini.transport',side_effect=AssertionError('upload without permission')):
            record,_=analyze_video(self.p,'input/sample.mp4')
        self.assertEqual(record['status'],'fallback')

class ProbeExitTests(unittest.TestCase):
    def execute_probe(self,body=None,error=None):
        from unittest.mock import MagicMock
        response=MagicMock()
        response.__enter__.return_value=response
        response.status=200
        response.read.return_value=json.dumps(body or {}).encode()
        opener=MagicMock(return_value=response,side_effect=error)
        script=ROOT/'scripts/p1/probe_gemini.py'
        with patch('sys.argv',[str(script),'--model','test-model']), \
             patch.dict('os.environ',{'GEMINI_API_KEY':'synthetic-unit-test-no-secret'}), \
             patch('urllib.request.urlopen',opener),patch('pathlib.Path.write_text'), \
             contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as exc:runpy.run_path(str(script),run_name='__main__')
        self.assertEqual(opener.call_count,1)
        return exc.exception.code

    def test_probe_nonzero_for_errors_and_malformed_output(self):
        for code in (404,429):
            error=urllib.error.HTTPError('https://example.invalid',code,'test',{},io.BytesIO(b'{}'))
            self.assertEqual(self.execute_probe(error=error),1)
        self.assertEqual(self.execute_probe(error=urllib.error.URLError('simulated')),1)
        self.assertEqual(self.execute_probe({'candidates':[]}),1)
        self.assertEqual(self.execute_probe({'candidates':[{'content':{'parts':[{'text':'invalid-json'}]}}]}),1)

    def test_probe_success_exit_zero(self):
        output={'duration_seconds':6,'aspect_ratio':'9:16','text':'Tiếng Việt rõ dấu','media_observed':False}
        self.assertEqual(self.execute_probe({'candidates':[{'content':{'parts':[{'text':json.dumps(output)}]}}]}),0)

class AsrAndLazyTests(unittest.TestCase):
    def test_vietnamese_asr_word_timestamps_and_cache(self):
        from tools.adapters.analysis import analyze
        p=Project('batch01-a')
        options={'model_path':'.tools/models/whisper-base'}
        record,_=analyze(p,'input/nasa-vietnamese.ogg','asr',options)
        findings=record['findings']
        self.assertEqual(findings['language'],'vi')
        words=[w for segment in findings['segments'] for w in segment['words']]
        self.assertGreaterEqual(len(words),8)
        previous=0
        for word in words:
            self.assertGreaterEqual(word['start_seconds'],previous)
            self.assertGreater(word['end_seconds'],word['start_seconds'])
            self.assertLessEqual(word['end_seconds'],3.03)
            previous=word['end_seconds']
        expected='Chân thành gửi tới các bạn lời chào thân hữu'.lower().split()
        actual=findings['text'].lower().strip('.!? ').split()
        # Word-level Levenshtein error rate against published NASA transcript.
        row=list(range(len(actual)+1))
        for i,a in enumerate(expected,1):
            new=[i]
            for j,b in enumerate(actual,1):new.append(min(new[-1]+1,row[j]+1,row[j-1]+(a!=b)))
            row=new
        self.assertLessEqual(row[-1]/len(expected),.2)
        with patch('tools.adapters.analysis.media.asr',side_effect=AssertionError('ASR repeated on cache hit')):
            _,hit=analyze(p,'input/nasa-vietnamese.ogg','asr',options)
        self.assertTrue(hit)

    def test_heavy_dependencies_not_imported_by_cli(self):
        import subprocess,sys
        script="import sys; import tools.scripts.media_analysis; assert not any(m in sys.modules for m in ('numpy','scipy','faster_whisper','ctranslate2'))"
        subprocess.run([sys.executable,'-c',script],cwd=ROOT,check=True,timeout=20)

if __name__=='__main__':unittest.main()
