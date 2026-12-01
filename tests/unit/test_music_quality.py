import unittest
from tools.workflows.music.quality import mqs, MQS_CATEGORIES, WEIGHTS


class MusicQualityTests(unittest.TestCase):
    def test_mqs_requires_explicit_scores(self):
        self.assertIsNone(mqs('M01',{})['score'])
        self.assertEqual(mqs('M01',{x:80 for x in MQS_CATEGORIES})['score'],80)
        self.assertEqual(sum(WEIGHTS['M02']),100)
        self.assertEqual(mqs('M02',{x:80 for x in MQS_CATEGORIES})['score'],80)
        self.assertTrue(all(sum(w)==100 for w in WEIGHTS.values()))
        with self.assertRaises(ValueError):mqs('M01',{x:101 for x in MQS_CATEGORIES})
