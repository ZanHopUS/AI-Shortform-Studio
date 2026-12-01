import unittest
from tools.workflows.music.render import STYLE_FILTERS,beat_accent
from tools.workflows.music.mix import music_filter


class MusicEffectsTests(unittest.TestCase):
    def test_styles_are_explicit_and_beat_accent_is_bounded(self):
        self.assertEqual(len(STYLE_FILTERS),10)
        self.assertIn('between(t,',beat_accent([{'start_us':0,'params':{'event':'beat'}}]))
        with self.assertRaises(ValueError):beat_accent([])
        with self.assertRaises(ValueError):beat_accent([{'start_us':0,'params':{'event':'beat'}},{'start_us':100000,'params':{'event':'beat'}}])

    def test_fades_cannot_overlap_or_exceed_duration(self):
        self.assertIn('afade=t=out',music_filter({'fade_in_us':100000,'fade_out_us':200000},1))
        with self.assertRaises(ValueError):music_filter({'fade_in_us':700000,'fade_out_us':400000},1)
