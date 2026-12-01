"""Compatibility regression suite; unit/integration modules can run separately."""
import unittest
from tests.unit import test_foundation
from tests.integration import test_media

def load_tests(loader, standard_tests, pattern):
    return unittest.TestSuite([loader.loadTestsFromModule(test_foundation), loader.loadTestsFromModule(test_media)])
