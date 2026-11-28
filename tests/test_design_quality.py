"""Privacy and real Chromium tests for CSS design-quality signals."""
from __future__ import annotations
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/kattour-guardian/scripts'))
import design_quality as dq

class DesignQualityTests(unittest.TestCase):
    def test_only_known_rules_appear(self):
        data = {'counts': {'contrast_low_text': 3, 'tiny_visible_text': 1,
                'malicious_rule': 10, 'main_landmark_missing': 1},
                'untrusted': 'PRIVATE_VALUE'}
        findings = dq.quality_findings(data, 'mobile')
        self.assertEqual(len(findings), 3)
        self.assertNotIn('PRIVATE_VALUE', str(findings))
        self.assertNotIn('malicious_rule', str(findings))

    def test_invalid_counts_rejected(self):
        for invalid in (-1, True, 301, 1.5, '2'):
            with self.subTest(value=invalid), self.assertRaises(ValueError):
                dq.quality_findings({'counts': {'contrast_low_text': invalid}}, 'mobile')

    def test_summary_is_numeric_and_private(self):
        signal = {'text_nodes_sampled': 20, 'contrast_compared': 6,
                  'contrast_not_assessable': 14, 'page_text': 'PRIVATE_VALUE'}
        summary = dq.safe_quality_summary(signal)
        self.assertEqual(summary['contrast_compared'], 6)
        self.assertNotIn('PRIVATE_VALUE', str(summary))
        with self.assertRaises(ValueError):
            dq.safe_quality_summary({'contrast_compared': 301})

    def test_js_has_sample_limit(self):
        self.assertIn('MAX_SAMPLES = 300', dq.DOM_QUALITY_PROBE)
        self.assertNotIn('outerHTML', dq.DOM_QUALITY_PROBE)

    @unittest.skipIf(importlib.util.find_spec('playwright') is None, 'Optional Playwright unavailable')
    def test_real_rendered_css_contrast(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True, executable_path=shutil.which('chromium'))
            except Exception as exc:
                if "Executable doesn't exist" in str(exc):
                    self.skipTest('Chromium unavailable')
                raise
            try:
                page = browser.new_page(viewport={'width': 390, 'height': 844})
                page.set_content("""<!doctype html><html lang="en"><style>
                    body{background:#fff;font-family:Arial}.low{color:#ddd}
                    .ok{color:#111}.tiny{font-size:10px}
                    </style><main><h1>Title</h1>
                    <p class="low">Low contrast</p><p class="ok">Good contrast</p>
                    <p class="tiny">Small text</p>
                    <div style="background:linear-gradient(white,black)"><p>Skipped gradient</p></div>
                    </main></html>""")
                signal = page.evaluate(dq.DOM_QUALITY_PROBE)
                self.assertGreaterEqual(signal['counts']['contrast_low_text'], 1)
                self.assertGreaterEqual(signal['counts']['tiny_visible_text'], 1)
                self.assertGreaterEqual(signal['contrast_not_assessable'], 1)
                self.assertGreaterEqual(signal['contrast_compared'], 2)
                self.assertEqual(signal['counts']['main_landmark_missing'], 0)
                self.assertNotIn('Low contrast', str(signal))
            finally:
                browser.close()

    @unittest.skipIf(importlib.util.find_spec('playwright') is None, 'Optional Playwright unavailable')
    def test_heading_hierarchy_hints(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True, executable_path=shutil.which('chromium'))
            except Exception as exc:
                if "Executable doesn't exist" in str(exc):
                    self.skipTest('Chromium unavailable')
                raise
            try:
                page = browser.new_page()
                page.set_content('<html><body style="background:white"><h1>A</h1><h1>B</h1></body></html>')
                signal = page.evaluate(dq.DOM_QUALITY_PROBE)
                self.assertEqual(signal['counts']['main_landmark_missing'], 1)
                self.assertEqual(signal['counts']['multiple_primary_headings'], 1)
            finally:
                browser.close()

if __name__ == '__main__':
    unittest.main()
