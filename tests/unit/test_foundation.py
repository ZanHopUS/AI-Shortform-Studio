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

from tests.support import ProjectFixture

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
        with self.assertRaises(ValueError): self.p.approve('C','test-human-fixture')
        from tools.common import digest
        handoff=self.p.root/'output/mvp-test';handoff.mkdir()
        (handoff/'video.mp4').write_bytes(b'fixture, not a real video')
        atomic_json(handoff/'handoff.json',{'revision':1,'source_sha256':'fixture','technical_qa':{'passed':True},'files':{'video.mp4':digest(handoff/'video.mp4')}})
        atomic_json(self.p.root/'preview/preview.render.json',{'sha256':'fixture'})
        with patch('tools.scripts.mvp_export.checked_preview'):
            self.p.approve('C','test-human-fixture','output/mvp-test')
        (handoff/'video.mp4').write_bytes(b'modified after approval')
        with self.assertRaises(ValueError):self.p.require_approval('C')
        (handoff/'video.mp4').write_bytes(b'fixture, not a real video')
        self.p.transition('APPROVED')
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
