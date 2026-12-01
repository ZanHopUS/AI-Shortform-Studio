import unittest
from tools.workflows.music.render import STYLE_FILTERS,beat_accent
from tools.workflows.music.mix import music_filter
from tools.workflows.music.effects import catalog,validate_selection,TRANSITIONS
from tools.workflows.music.workflow import workflow_plan
from tools.workflows.music.lyrics import from_srt
from tools.workflows.music.render import ass_caption


class MusicEffectsTests(unittest.TestCase):
    def test_styles_are_explicit_and_beat_accent_is_bounded(self):
        self.assertEqual(len(STYLE_FILTERS),10)
        self.assertIn('between(t,',beat_accent([{'start_us':0,'params':{'event':'beat'}}]))
        with self.assertRaises(ValueError):beat_accent([])
        with self.assertRaises(ValueError):beat_accent([{'start_us':0,'params':{'event':'beat'}},{'start_us':100000,'params':{'event':'beat'}}])

    def test_fades_cannot_overlap_or_exceed_duration(self):
        self.assertIn('afade=t=out',music_filter({'fade_in_us':100000,'fade_out_us':200000},1))
        with self.assertRaises(ValueError):music_filter({'fade_in_us':700000,'fade_out_us':400000},1)

    def test_catalog_reports_partial_capabilities_and_checks_choices(self):
        self.assertEqual(len(catalog()['styles']),10);self.assertIn('partial',TRANSITIONS['TR01']['status'])
        selected=validate_selection(style='S05',typography='T05',transition='TR01')
        self.assertEqual(selected['style_status'],'implemented')
        with self.assertRaises(ValueError):validate_selection(typography='T99')

    def test_caption_lines_can_have_distinct_designs_without_fake_word_timing(self):
        doc=from_srt('1\n00:00:00,000 --> 00:00:01,000\nChậm lại\n\n2\n00:00:01,000 --> 00:00:02,000\nBình yên\n','fixture')
        options={'line-1':{'typography':'T05','color':'#FFD58A'},'line-2':{'typography':'T01','color':'#EAF4FF'}}
        ass=ass_caption(doc,1080,1920,segment_options=options)
        self.assertIn(r'\fnGeorgia',ass);self.assertIn('&H8AD5FF',ass);self.assertIn(r'\fnArial',ass)
        with self.assertRaises(ValueError):ass_caption(doc,1080,1920,segment_options={'line-1':{'color':'not-a-color'}})

    def test_t05_highlights_first_lyric_word_after_music_marker(self):
        doc=from_srt('1\n00:00:00,000 --> 00:00:01,000\n♪ Hello world ♪\n','fixture')
        ass=ass_caption(doc,1080,1920,segment_options={'line-1':{'typography':'T05','color':'#F7F3FF'}})
        self.assertIn(r'♪ {\1c&H7DBEE8&}Hello{\1c&HFFF3F7} world ♪',ass)

    def test_t05_uniform_highlight_colors_the_entire_caption_line(self):
        doc=from_srt('1\n00:00:00,000 --> 00:00:01,000\n♪ Hello world ♪\n','fixture')
        ass=ass_caption(doc,1080,1920,segment_options={'line-1':{'typography':'T05','color':'#E8BE7D','highlight_mode':'uniform'}})
        self.assertIn("{\\fnGeorgia\\i1\\1c&H7DBEE8\\",ass)
        self.assertIn('♪ Hello world ♪',ass)
        self.assertNotIn(r'{\1c&H7DBEE8&}Hello',ass)

    def test_t05_supports_a_bounded_beat_pulse_inside_the_caption(self):
        doc=from_srt('1\n00:00:00,000 --> 00:00:01,000\n♪ Hello world ♪\n','fixture')
        options={'line-1':{'typography':'T05','color':'#F7F3FF','highlight_mode':'uniform','pulse_at_ms':183}}
        ass=ass_caption(doc,1080,1920,segment_options=options)
        self.assertIn(r'\t(183,283,\blur4)',ass)
        self.assertIn(r'\t(283,583,\blur0.6)',ass)
        with self.assertRaises(ValueError):
            ass_caption(doc,1080,1920,segment_options={'line-1':{**options['line-1'],'pulse_at_ms':800}})

    def test_workflow_modes_never_bypass_gates_or_reduce_quality(self):
        for mode in ('Quick','Balanced','Creative Pro'):
            plan=workflow_plan(mode);self.assertEqual(plan['gate_policy'],'A/B/C required');self.assertFalse(plan['quality_reduction'])
        with self.assertRaises(ValueError):workflow_plan('silent-final')
