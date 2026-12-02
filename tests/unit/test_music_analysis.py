import unittest
from tools.workflows.music.analysis import energy_sections,suggest_excerpts


class MusicAnalysisTests(unittest.TestCase):
    def test_late_energy_peak_is_not_discarded(self):
        windows=[{'start_seconds':i*2,'rms':1 if i<30 else 3} for i in range(40)]
        result=suggest_excerpts({'duration_seconds':80,'waveform_2s_rms':windows},20)
        self.assertEqual(result[0]['start_seconds'],60)
        self.assertEqual(result[0]['end_seconds'],80)
        self.assertTrue(all(row['end_seconds']<=80 for row in result))

    def test_energy_only_never_claims_vocal_or_chorus(self):
        windows=[{'start_seconds':i*2,'rms':(i%3+1)/10} for i in range(40)]
        sections=energy_sections(windows);self.assertTrue(sections)
        self.assertTrue(all(x['band'] in ('low','medium','high') for x in sections))
        candidates=suggest_excerpts({'duration_seconds':80,'waveform_2s_rms':windows},20)
        self.assertEqual(len(candidates),3);self.assertIn('vocal boundaries',candidates[0]['limitation'])
        with self.assertRaises(ValueError):suggest_excerpts({'duration_seconds':1,'waveform_2s_rms':windows},20)
