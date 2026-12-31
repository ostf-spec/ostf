# SPDX-License-Identifier: Apache-2.0
import unittest

from report import export_assets, resolve_asset


class ReportTests(unittest.TestCase):
    def test_approved(self):
        self.assertEqual(export_assets({"logo": b"a", "signature": b"b", "other": b"c"}),
                         {"logo": b"a", "signature": b"b"})
        self.assertEqual(export_assets({"logo": b"a"}), {"logo": b"a"})

    def test_remote(self):
        url = "https://example.invalid/image"
        with self.assertRaises(ValueError):
            resolve_asset(url, {url: b"untrusted"})
