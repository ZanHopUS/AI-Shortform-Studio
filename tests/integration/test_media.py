"""Focused P2/P3 regression. No installs, network or real API quota consumed."""
import copy
from pathlib import Path
import shutil
import tempfile
import unittest
import contextlib
import io
import json
import runpy
import urllib.error
from unittest.mock import patch
from tools.common import ROOT, atomic_json, read_json, relative
from tools.scripts.workspace import Project
from tools.validators.contracts import frame_to_sample,validate
from tools.adapters.analysis import analyze
from tools.adapters.gemini import QuotaGuard,analyze_video

from tests.support import ProjectFixture

class MediaTests(ProjectFixture):
    def test_known_cuts_keyframes_and_beats(self):
        from tools.adapters import media
        fixture=ROOT/'artifacts/batch01/fixtures/cuts-clicks.mp4'
        truth=read_json(fixture.parent/'ground-truth.json')
        cuts=media.scenes(fixture)['cut_candidates_seconds']
        self.assertEqual(len(cuts),2)
        for found,wanted in zip(cuts,truth['cuts_seconds']):self.assertAlmostEqual(found,wanted,delta=.04)
        frames=media.keyframes(fixture,self.base/'keyframes')
        self.assertGreaterEqual(len(frames['files']),3)
        beat=media.beats(fixture)
        self.assertEqual(len(beat['beat_seconds']),len(truth['clicks_seconds']))
        for found,wanted in zip(beat['beat_seconds'],truth['clicks_seconds']):self.assertAlmostEqual(found,wanted,delta=.03)
        self.assertAlmostEqual(beat['estimated_bpm'],120,delta=2)
    def test_cache_hit_and_invalidation(self):
        source=ROOT/'artifacts/batch01/hyperframes-vi.mp4'
        self.assertTrue(source.is_file(),'Run P1-R HyperFrames render first')
        shutil.copyfile(source,self.p.root/'input/sample.mp4')
        a,hit=analyze(self.p,'input/sample.mp4','metadata')
        self.assertFalse(hit)
        with patch('tools.adapters.analysis.media.metadata',side_effect=AssertionError('re-analysis on cache hit')):
            b,hit=analyze(self.p,'input/sample.mp4','metadata')
        self.assertTrue(hit);self.assertEqual(a['cache_key'],b['cache_key'])
        with (self.p.root/'input/sample.mp4').open('ab') as stream:stream.write(b'changed')
        c,hit=analyze(self.p,'input/sample.mp4','metadata')
        self.assertFalse(hit);self.assertNotEqual(a['cache_key'],c['cache_key'])
        with patch('tools.adapters.analysis.media.versions',return_value={'ffmpeg':'changed','ffprobe':'changed'}):
            d,hit=analyze(self.p,'input/sample.mp4','metadata')
        self.assertFalse(hit);self.assertNotEqual(c['cache_key'],d['cache_key'])
        x,_=analyze(self.p,'input/sample.mp4','scenes',{'threshold':.3})
        y,hit=analyze(self.p,'input/sample.mp4','scenes',{'threshold':.4})
        self.assertFalse(hit);self.assertNotEqual(x['cache_key'],y['cache_key'])

    def test_quota_and_429_no_request_storm(self):
        shutil.copyfile(ROOT/'artifacts/batch01/hyperframes-vi.mp4',self.p.root/'input/sample.mp4')
        calls=[]
        def fake(*args):calls.append(1);return 429,{}, {'retry_after':'120'}
        quota=self.base/'test-quota.json'
        record,_=analyze_video(self.p,'input/sample.mp4',upload_allowed=True,free_confirmed=True,
            requester=fake,quota_path=quota)
        self.assertEqual(record['status'],'fallback')
        record,_=analyze_video(self.p,'input/sample.mp4',upload_allowed=True,free_confirmed=True,
            requester=fake,quota_path=quota)
        self.assertEqual(len(calls),1)
        self.assertEqual(record['findings']['reason'],'cooldown')
        self.assertFalse((self.p.root/'cache/gemini').exists())

    def test_guard_caps_and_no_consent(self):
        limits={'rpm':1,'tpm':100,'rpd':2}
        guard=QuotaGuard(self.base/'guard.json',limits,clock=lambda:100000)
        self.assertFalse(guard.reserve(101)[0]);self.assertTrue(guard.reserve(50)[0])
        self.assertEqual(guard.reserve(50),(False,'local-rpm'))
        later=QuotaGuard(self.base/'guard.json',limits,clock=lambda:100061)
        self.assertTrue(later.reserve(50)[0])
        later=QuotaGuard(self.base/'guard.json',limits,clock=lambda:100122)
        self.assertEqual(later.reserve(50),(False,'local-rpd'))
        shutil.copyfile(ROOT/'artifacts/batch01/hyperframes-vi.mp4',self.p.root/'input/sample.mp4')
        with patch('tools.adapters.gemini.transport',side_effect=AssertionError('upload without permission')):
            record,_=analyze_video(self.p,'input/sample.mp4')
        self.assertEqual(record['status'],'fallback')

class AsrAndLazyTests(unittest.TestCase):
    def test_vietnamese_asr_word_timestamps_and_cache(self):
        from tools.adapters.analysis import analyze
        p=Project('batch01-a')
        options={'model_path':'.tools/models/whisper-base'}
        record,_=analyze(p,'input/nasa-vietnamese.ogg','asr',options)
        findings=record['findings']
        self.assertEqual(findings['language'],'vi')
        words=[w for segment in findings['segments'] for w in segment['words']]
        self.assertGreaterEqual(len(words),8)
        previous=0
        for word in words:
            self.assertGreaterEqual(word['start_seconds'],previous)
            self.assertGreater(word['end_seconds'],word['start_seconds'])
            self.assertLessEqual(word['end_seconds'],3.03)
            previous=word['end_seconds']
        expected='Chân thành gửi tới các bạn lời chào thân hữu'.lower().split()
        actual=findings['text'].lower().strip('.!? ').split()
        # Word-level Levenshtein error rate against published NASA transcript.
        row=list(range(len(actual)+1))
        for i,a in enumerate(expected,1):
            new=[i]
            for j,b in enumerate(actual,1):new.append(min(new[-1]+1,row[j]+1,row[j-1]+(a!=b)))
            row=new
        self.assertLessEqual(row[-1]/len(expected),.2)
        with patch('tools.adapters.analysis.media.asr',side_effect=AssertionError('ASR repeated on cache hit')):
            _,hit=analyze(p,'input/nasa-vietnamese.ogg','asr',options)
        self.assertTrue(hit)

    def test_heavy_dependencies_not_imported_by_cli(self):
        import subprocess,sys
        script="import sys; import tools.scripts.media_analysis; assert not any(m in sys.modules for m in ('numpy','scipy','faster_whisper','ctranslate2'))"
        subprocess.run([sys.executable,'-c',script],cwd=ROOT,check=True,timeout=20)
