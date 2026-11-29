import unittest
from tools.validators.narration import compare
from tools.adapters.audio import speech_boundaries


class NarrationTests(unittest.TestCase):
    def test_flags_missing_word_without_claiming_truth(self):
        result=compare('Mỗi yêu cầu đủ thông tin', 'Mỗi yêu cầu thông tin')
        self.assertEqual(result['status'],'requires-human-listening')
        self.assertEqual(result['estimated_coverage'],5/6)
        self.assertTrue(any(d['script']=='đủ' for d in result['differences']))

    def test_empty_script_has_unknown_coverage(self):
        self.assertIsNone(compare('', 'voice')['estimated_coverage'])

    def test_refuses_overlapping_segments_and_cut_through_word(self):
        with self.assertRaises(ValueError):
            speech_boundaries([{'start_seconds':0,'end_seconds':2},{'start_seconds':1,'end_seconds':3}],4)
        with self.assertRaises(ValueError):
            speech_boundaries([{'start_seconds':0,'end_seconds':1,'words':[{'start_seconds':.8,'end_seconds':1.8}]},
                               {'start_seconds':2,'end_seconds':3}],4)
