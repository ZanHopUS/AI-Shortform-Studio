import unittest
from unittest.mock import patch
from tests.support import ProjectFixture
from tools.common import atomic_json, digest
from tools.scripts.mvp_records import record
from tools.scripts.production import scene_html


class MvpTests(ProjectFixture):
    def test_generic_scene_does_not_inject_rest_example(self):
        scene={'id':'intro','title':'Cây xanh','body':'Chăm cây','accent':'#67e8c8',
               'duration_frames':120,'component':'kinetic'}
        html=scene_html(scene,540,960,30,topic='Chăm cây')
        self.assertIn('Chăm cây / INTRO',html)
        self.assertNotIn('REST API',html)
        self.assertNotIn('ĐẶT MÓN',html)

    def test_manual_usage_needs_fields_and_disallows_secrets(self):
        value={'schema_version':'1.0','task':'review','model':None,
               'started_at':'2026-12-01T00:00:00Z','ended_at':'2026-12-01T00:00:01Z',
               'observed_usage':None,'before_percent':None,'after_percent':None,'caveats':['not measured']}
        path=record(self.p,'usage',value)
        self.assertTrue(path.exists())
        with self.assertRaises(ValueError):record(self.p,'usage',{**value,'caveats':['api_key']})

    def test_c_approval_blocks_missing_and_modified_video(self):
        for state in ['ANALYZING','CREATIVE_REVIEW']:self.p.transition(state)
        self.p.approve('A','fixture-human');self.p.transition('STORYBOARD_REVIEW')
        self.p.approve('B','fixture-human');self.p.transition('PRODUCING');self.p.transition('REVIEWING')
        with self.assertRaises(ValueError):self.p.approve('C','fixture-human','output/mvp-fixture')
        folder=self.p.root/'output/mvp-fixture';folder.mkdir();video=folder/'video.mp4';video.write_bytes(b'first')
        atomic_json(folder/'handoff.json',{'revision':1,'technical_qa':{'passed':True},'files':{'video.mp4':digest(video)}})
        video.write_bytes(b'changed')
        with self.assertRaises(ValueError):self.p.approve('C','fixture-human','output/mvp-fixture')
