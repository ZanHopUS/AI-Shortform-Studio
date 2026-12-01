import unittest
from tools.workflows.music.quality import mqs, MQS_CATEGORIES, WEIGHTS, narration_timeline_coverage


class MusicQualityTests(unittest.TestCase):
    def test_mqs_requires_explicit_scores(self):
        self.assertIsNone(mqs('M01',{})['score'])
        self.assertEqual(mqs('M01',{x:80 for x in MQS_CATEGORIES})['score'],80)
        self.assertEqual(sum(WEIGHTS['M02']),100)
        self.assertEqual(mqs('M02',{x:80 for x in MQS_CATEGORIES})['score'],80)
        self.assertTrue(all(sum(w)==100 for w in WEIGHTS.values()))
        with self.assertRaises(ValueError):mqs('M01',{x:101 for x in MQS_CATEGORIES})

    def test_narration_coverage_is_structural_and_detects_gaps(self):
        lyrics={'segments':[{'id':'l1','start_us':0,'end_us':1_000_000},
                            {'id':'l2','start_us':1_000_000,'end_us':2_000_000}]}
        timeline={'tracks':[{'kind':'audio','elements':[
            {'start_us':0,'end_us':900_000,'params':{'role':'voice'}},
            {'start_us':1_200_000,'end_us':2_000_000,'params':{'role':'voice'}}]}]}
        result=narration_timeline_coverage(timeline,lyrics)
        self.assertEqual(result['status'],'fail')
        self.assertEqual(result['covered_lines'],1)
        self.assertIn('no acoustic/ASR verification',result['method'])
        self.assertEqual(narration_timeline_coverage({'tracks':[]},lyrics)['status'],'not_applicable')
