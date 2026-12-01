import tempfile
import unittest
from pathlib import Path
from tools.common import ROOT,read_json,atomic_json
from tools.adapters import media
from tools.workflows.music.core import initialize
from tools.workflows.music.analysis import analyze,require_rights


@unittest.skipUnless((ROOT/'.tools/music-deps/librosa').exists(),'Optional pinned Music dependencies not installed')
class MusicAnalysisIntegration(unittest.TestCase):
    def test_cache_hit_tamper_and_rights(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'artifacts') as folder:
            p=initialize('analysis-fixture',base=Path(folder));track=p.root/'input/tone.wav'
            media.command('ffmpeg',['-nostdin','-n','-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=2',track])
            first,hit=analyze(p,'input/tone.wav');self.assertFalse(hit)
            again,hit=analyze(p,'input/tone.wav');self.assertTrue(hit);self.assertEqual(first,again)
            cache=next((p.root/'cache/music-analysis').glob('*.json'));sealed=read_json(cache);sealed['payload']['duration_seconds']=999;atomic_json(cache,sealed)
            fixed,hit=analyze(p,'input/tone.wav');self.assertFalse(hit);self.assertNotEqual(fixed['duration_seconds'],999)
            cache.write_text('{damaged',encoding='utf8')
            repaired,hit=analyze(p,'input/tone.wav');self.assertFalse(hit);self.assertEqual(repaired['duration_seconds'],fixed['duration_seconds'])
            self.assertTrue(analyze(p,'input/tone.wav')[1])
            with self.assertRaises(ValueError):require_rights(p,'track','youtube')
            config=read_json(p.root/'music/music.json');config['rights']=[{'asset_id':'track','permission':'fixture','destinations':['tiktok']}];atomic_json(p.root/'music/music.json',config)
            require_rights(p,'track','tiktok')
            with self.assertRaises(ValueError):require_rights(p,'track','youtube')
