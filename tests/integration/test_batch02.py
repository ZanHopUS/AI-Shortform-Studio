"""Local FFmpeg/proxy and approved production evidence; never live API/render."""
import shutil
from tests.support import ProjectFixture
from tools.common import ROOT,read_json
from tools.adapters.proxy import prepare,analyze_large
from tools.validators.media import validate_media

class Batch02Integration(ProjectFixture):
    def test_failed_unstyled_export_rejected_by_pixel_gate(self):
        path=ROOT/'projects/rest-api-vi/preview/final.mp4'
        result=validate_media(path,seconds=24,min_foreground_fraction=.02)
        self.assertFalse(result['passed'])
        self.assertFalse(result['checks']['visual_content_coverage'])

    def test_large_reference_proxy_window_and_cache(self):
        fixture=ROOT/'artifacts/batch01/fixtures/cuts-clicks.mp4'
        source=self.p.root/'input/large.mp4';shutil.copyfile(fixture,source)
        with source.open('ab') as stream:stream.write(b'\0'*(6*1024*1024))
        mapping,hit=prepare(self.p,'input/large.mp4',2,3)
        self.assertFalse(hit);self.assertEqual(mapping['original_start_seconds'],2)
        self.assertEqual(mapping['original_end_seconds'],5);self.assertEqual(mapping['coverage'],'partial-window')
        self.assertLess((self.p.root/mapping['proxy']).stat().st_size,5*1024*1024)
        _,hit=prepare(self.p,'input/large.mp4',2,3);self.assertTrue(hit)
        result=analyze_large(self.p,'input/large.mp4',windows=[(2,3)])
        self.assertEqual(result['windows'][0]['analysis']['status'],'fallback')

    def test_approved_production_exports_and_receipts(self):
        from tools.scripts.workspace import Project
        p=Project('rest-api-vi');p.require_approval('B')
        for profile,(w,h) in {'draft':(360,640),'preview':(540,960),'final':(1080,1920)}.items():
            output=p.root/'preview'/f'{profile}-recovered.mp4'
            self.assertTrue(output.exists(),f'Complete {profile} before running production integration suite')
            record=validate_media(output,width=w,height=h,seconds=24,min_foreground_fraction=.02)
            self.assertTrue(record['passed'],record['checks'])
        self.assertFalse(any(a['gate']=='C' for a in p.data()['approvals']))
