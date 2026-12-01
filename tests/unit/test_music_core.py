import tempfile
import unittest
from pathlib import Path
from tools.common import ROOT, atomic_json, read_json
from tools.scripts.workspace import Project
from tools.validators.timeline import frame_us, sample_at, source_time, output_time, timeline
from tools.workflows.music.core import initialize,sync_manifest


class MusicCoreTests(unittest.TestCase):
    def setUp(self):
        (ROOT/'artifacts').mkdir(exist_ok=True)
        self.tmp=tempfile.TemporaryDirectory(dir=ROOT/'artifacts')
        self.base=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()

    def test_isolation_checkpoint_and_rollback(self):
        a=initialize('music-a',base=self.base);b=initialize('music-b',profile='16:9',base=self.base)
        self.assertEqual(a.data()['profile']['width'],1080);self.assertEqual(b.data()['profile']['width'],1920)
        cp=a.checkpoint('initial');a.revise(impact='content',reason='fixture');self.assertEqual(b.data()['current_revision'],1)
        a.rollback(cp);self.assertEqual(a.data()['current_revision'],3)
        self.assertEqual(read_json(a.root/'production/timeline.json')['revision'],3)
        a.resume();self.assertEqual(a.data()['workflow'],'music')
        old=Project.create('legacy',self.base);self.assertNotIn('workflow',old.data());old.checkpoint('compatible')
        old_extra=old.root/'production/timeline.json';old_extra.write_text('not studio music data',encoding='utf8')
        legacy_cp=old.checkpoint('legacy-extra-data');old.restore(legacy_cp)
        self.assertEqual(old_extra.read_text(encoding='utf8'),'not studio music data')

    def test_timeline_contract_and_mapping(self):
        p=initialize('music',base=self.base);value=read_json(p.root/'production/timeline.json')
        item={'id':'clip','start_us':1_000_000,'end_us':3_000_000,'source_start_us':5_000_000,'source_end_us':9_000_000,'speed_num':2,'speed_den':1,'source':'input/a.mp4','dependencies':[],'params':{}}
        value['tracks']=[{'id':'video','kind':'video','elements':[item]}]
        timeline(value,p.root);self.assertEqual(source_time(item,2_000_000),7_000_000);self.assertEqual(output_time(item,7_000_000),2_000_000)
        self.assertEqual(frame_us(1,{'num':30,'den':1}),33333);self.assertEqual(sample_at(500000,48000),24000)
        item['source']='../outside';
        with self.assertRaises(ValueError):timeline(value,p.root)
        item['source']='input/a.mp4';item['source_end_us']=8_000_000
        with self.assertRaises(ValueError):timeline(value,p.root)
        item['source_end_us']=9_000_000;item['dependencies']=['clip']
        with self.assertRaises(ValueError):timeline(value,p.root)

    def test_approved_scope_changes_when_music_timeline_changes(self):
        p=initialize('music',base=self.base);before=p.gate_hash('B')
        value=read_json(p.root/'production/timeline.json');value['duration_us']+=1000
        atomic_json(p.root/'production/timeline.json',value)
        self.assertNotEqual(before,p.gate_hash('B'))
