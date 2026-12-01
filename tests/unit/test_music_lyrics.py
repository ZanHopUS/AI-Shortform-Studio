import unittest
from tools.workflows.music.lyrics import excerpt, from_vtt


class WebVttTests(unittest.TestCase):
    def test_rolling_captions_and_excerpt(self):
        vtt=(
            'WEBVTT\n\n00:00:02.000 --> 00:00:04.000\n<i>Xin chào</i>\n\n'
            '00:00:03.000 --> 00:00:05.000 align:start\nXin chào\nViệt Nam\n'
        )
        value=from_vtt(vtt,'fixture')
        clip=excerpt(value,2_500_000,2_000_000)
        self.assertEqual([(x['start_us'],x['end_us'],x['text'],x['words']) for x in clip['segments']],
                         [(0,500_000,'Xin chào',[]),(500_000,2_000_000,'Việt Nam',[])])

    def test_invalid_timestamp_fails_loudly(self):
        value='WEBVTT\n\n00:99.000 --> 00:59.000\nInvalid\n'
        with self.assertRaises(ValueError):
            from_vtt(value,'fixture')
from tools.workflows.music.lyrics import check,from_srt,from_lrc,from_ass,to_lrc,untimed_text,karaoke_available,to_srt,offset,split,merge,require_rights,apply_manual_alignment
from tools.workflows.music.render import ass_caption


class MusicLyricsTests(unittest.TestCase):
    def test_srt_roundtrip_without_inventing_word_times(self):
        text='1\n00:00:01,200 --> 00:00:03,400\nXin chào\n\n2\n00:00:04,000 --> 00:00:05,100\nViệt Nam\n'
        doc=from_srt(text,'fixture');self.assertEqual(to_srt(doc),text)
        self.assertFalse(karaoke_available(doc))
        self.assertEqual(doc['segments'][0]['words'],[])

    def test_invalid_word_range_or_overlap_rejected(self):
        doc=from_srt('1\n00:00:01,000 --> 00:00:02,000\nTừ\n','fixture')
        doc['segments'][0]['words']=[{'text':'Từ','start_us':1_900_000,'end_us':2_100_000}]
        with self.assertRaises(ValueError):check(doc)

    def test_lrc_and_untimed_text(self):
        text='[00:01.20]Xin chào\n[00:03.40]Việt Nam\n'
        doc=from_lrc(text,'fixture',5_000_000);self.assertEqual(to_lrc(doc),text)
        self.assertFalse(karaoke_available(doc));self.assertEqual(untimed_text('một\n\nhai'),['một','hai'])
        with self.assertRaises(ValueError):from_lrc('[00:04.00]x\n[00:03.00]y','fixture',5_000_000)

    def test_ass_import_drops_effects_and_keeps_line_timing(self):
        doc=from_ass(r'Dialogue: 0,0:00:01.20,0:00:03.40,Default,,0,0,0,,{\fad(100,100)}Xin chào','fixture')
        self.assertEqual(doc['segments'][0]['start_us'],1_200_000)
        self.assertEqual(doc['segments'][0]['text'],'Xin chào');self.assertFalse(karaoke_available(doc))

    def test_karaoke_requires_user_verified_word_timing(self):
        doc=from_srt('1\n00:00:01,000 --> 00:00:03,000\nXin chào\n','fixture')
        with self.assertRaises(ValueError):ass_caption(doc,1080,1920,'T03')
        line=doc['segments'][0];line['timing_source']='manual';line['words']=[{'text':'Xin','start_us':1_000_000,'end_us':1_500_000},{'text':'chào','start_us':1_500_000,'end_us':2_000_000}]
        self.assertFalse(karaoke_available(doc))
        doc=apply_manual_alignment(doc,{'line-1':line['words']},verified_by='human reviewer')
        self.assertTrue(karaoke_available(doc))
        self.assertIn(r'\kf50',ass_caption(doc,1080,1920,'T03'))
        doc['segments'][0]['words'][1]['text']='khác'
        with self.assertRaises(ValueError):ass_caption(doc,1080,1920,'T03')

    def test_alignment_requires_exact_words_and_named_human_verification(self):
        doc=from_srt('1\n00:00:01,000 --> 00:00:03,000\nXin chào\n','fixture')
        with self.assertRaises(ValueError):apply_manual_alignment(doc,{'line-1':[{'text':'Xin','start_us':1_000_000,'end_us':1_200_000}]},verified_by='')
        with self.assertRaises(ValueError):apply_manual_alignment(doc,{'line-1':[{'text':'Xin','start_us':1_000_000,'end_us':1_200_000}]},verified_by='reviewer')

    def test_edit_without_inventing_timestamps(self):
        doc=from_srt('1\n00:00:01,000 --> 00:00:03,000\nXin chào\n','fixture')
        pieces=split(doc,'line-1',2_000_000,'Xin','chào');self.assertEqual(len(pieces['segments']),2)
        joined=merge(pieces,'line-1-a','line-1-b');self.assertEqual(joined['segments'][0]['text'],'Xin chào')
        self.assertEqual(offset(joined,500_000,4_000_000)['segments'][0]['start_us'],1_500_000)
        with self.assertRaises(ValueError):offset(joined,-2_000_000,4_000_000)

    def test_lyric_rights_are_checked_per_destination(self):
        doc=from_srt('1\n00:00:01,000 --> 00:00:03,000\nXin chào\n','fixture')
        with self.assertRaises(ValueError):require_rights(doc,'tiktok')
        doc['rights']={'permission':'fixture','destinations':['tiktok']};require_rights(doc,'tiktok')
        with self.assertRaises(ValueError):require_rights(doc,'youtube')

    def test_bilingual_stays_separate_and_needs_verified_timing(self):
        primary=from_srt('1\n00:00:01,000 --> 00:00:03,000\nXin chào\n','fixture')
        translated=from_srt('1\n00:00:01,000 --> 00:00:03,000\nHello\n','fixture',language='en')
        caption=ass_caption(primary,1080,1920,translation=translated)
        self.assertIn('Xin chào',caption);self.assertIn('Hello',caption)
        translated['segments'][0]['timing_source']='asr-unverified'
        with self.assertRaises(ValueError):ass_caption(primary,1080,1920,translation=translated)
