import tempfile
import unittest
from pathlib import Path
from tools.common import ROOT,read_json
from tools.workflows.music.core import initialize
from tools.workflows.music.creative import propose
from tools.workflows.music.workflow import workflow_plan
from tools.workflows.music.lyrics import import_transcript

class MusicWorkflowTests(unittest.TestCase):
    def test_quick_balanced_pro_and_human_approval_separation(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as folder:
            project=initialize('workflow-proposals',workflow_mode='Creative Pro',base=Path(folder))
            before=list(project.data()['approvals']);path=propose(project);proposal=read_json(path)
            self.assertEqual(len(proposal['candidates']),3)
            self.assertIsNone(proposal['selected_id']);self.assertIsNone(proposal['gate_a_approval'])
            self.assertEqual(before,project.data()['approvals'])
            self.assertEqual(proposal['workflow_mode'],'Creative Pro')
            with self.assertRaises(FileExistsError):propose(project)
        self.assertEqual(workflow_plan('Quick')['concepts'],3)
        self.assertEqual(workflow_plan('Balanced')['quality_reduction'],False)

    def test_transcript_import_is_rights_scoped_and_invalidates_approval_scope(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as folder:
            project=initialize('lyrics-import',duration_us=3_000_000,base=Path(folder))
            source=project.root/'input/lyrics.srt'
            source.write_text('1\n00:00:00,200 --> 00:00:01,500\nXin chào\n',encoding='utf8')
            before=source.read_bytes()
            receipt=import_transcript(project,'input/lyrics.srt',format='srt',language='vi',
                permission='user supplied transcript for TikTok',destinations=['tiktok'])
            self.assertEqual(receipt['revision'],2);self.assertEqual(receipt['segments'],1)
            self.assertEqual(source.read_bytes(),before)
            lyric=read_json(project.root/'music/lyrics.json');timeline=read_json(project.root/'production/timeline.json')
            self.assertEqual(lyric['rights']['destinations'],['tiktok'])
            self.assertEqual(next(t for t in timeline['tracks'] if t['id']=='lyrics')['elements'][0]['params']['text'],'Xin chào')
            self.assertEqual(project.data()['current_revision'],2)
