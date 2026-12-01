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

class ProjectFixture(unittest.TestCase):
    def setUp(self):
        (ROOT/'artifacts/batch01').mkdir(parents=True,exist_ok=True)
        self.tmp=tempfile.TemporaryDirectory(dir=ROOT/'artifacts/batch01')
        self.base=Path(self.tmp.name)
        self.p=Project.create('alpha',self.base)
        self.q=Project.create('beta',self.base)
    def tearDown(self):
        assert self.base.resolve().is_relative_to((ROOT/'artifacts/batch01').resolve())
        self.tmp.cleanup()
