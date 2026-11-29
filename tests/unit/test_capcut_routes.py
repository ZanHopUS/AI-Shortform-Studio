import unittest

from tools.adapters.capcut import asset_allowed, plan


class CapCutRoutesTests(unittest.TestCase):
    def test_unverified_cloud_routes_are_blocked(self):
        self.assertEqual(plan('hyperframes-first')['capcut_handoff'], 'manual')
        self.assertEqual(plan('capcut-first')['status'], 'blocked-unverified')
        self.assertEqual(plan('hybrid', capcut_timeline_verified=True)['status'], 'blocked-unverified')
        self.assertEqual(plan('hybrid', capcut_timeline_verified=True, capcut_upload_verified=True)['status'], 'available')
        with self.assertRaises(ValueError):
            plan('unknown')

    def test_asset_needs_free_and_all_destination_rights(self):
        self.assertFalse(asset_allowed(free_verified=False, licensed_platforms={'tiktok'}, platforms={'tiktok'}))
        self.assertFalse(asset_allowed(free_verified=True, licensed_platforms={'tiktok'}, platforms={'tiktok', 'youtube'}))
        self.assertTrue(asset_allowed(free_verified=True, licensed_platforms={'tiktok', 'youtube'}, platforms={'tiktok', 'youtube'}))
