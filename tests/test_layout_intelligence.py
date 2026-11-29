"""Privacy and real Chromium regressions for design layout signals."""
from __future__ import annotations
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/kattour-guardian/scripts'))
import layout_intelligence as li

class LayoutIntelligenceTests(unittest.TestCase):
    def test_only_known_rules_not_page_data(self):
        findings=li.layout_findings({'counts':{
            'overlapping_action_targets':3,'potentially_clipped_text':2,
            'malicious_rule':20},'secret':'PRIVATE_VALUE'},'mobile')
        self.assertEqual(len(findings),2)
        self.assertEqual(findings[0]['count'],3)
        self.assertNotIn('PRIVATE_VALUE',str(findings))
        self.assertNotIn('malicious_rule',str(findings))

    def test_bounded_counts(self):
        for value in (True,-1,41,2.4,'1'):
            with self.subTest(value=value),self.assertRaises(ValueError):
                li.layout_findings({'counts':{'overlapping_action_targets':value}},'mobile')
        for value in (-1,181,True):
            with self.subTest(value=value),self.assertRaises(ValueError):
                li.layout_findings({'counts':{'potentially_clipped_text':value}},'desktop')

    def test_safe_numeric_summary_only(self):
        summary=li.safe_layout_summary({'controls_sampled':9,'text_elements_sampled':7,
            'distinct_primary_font_families':2,'title':'SENSITIVE TEXT'})
        self.assertEqual(summary['controls_sampled'],9)
        self.assertNotIn('SENSITIVE TEXT',str(summary))
        with self.assertRaises(ValueError):
            li.safe_layout_summary({'controls_sampled':121})

    def test_bounded_probe_code(self):
        self.assertIn('MAX_CONTROLS = 120',li.DOM_LAYOUT_PROBE)
        self.assertIn('MAX_TEXT = 180',li.DOM_LAYOUT_PROBE)
        self.assertNotIn('outerHTML',li.DOM_LAYOUT_PROBE)
        self.assertNotIn('innerHTML',li.DOM_LAYOUT_PROBE)

    @unittest.skipIf(importlib.util.find_spec('playwright') is None, 'Optional Playwright unavailable')
    def test_real_rendered_overlap_and_clipping(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser=p.chromium.launch(headless=True,executable_path=shutil.which('chromium'))
            except Exception as exc:
                if "Executable doesn't exist" in str(exc):
                    self.skipTest('Chromium unavailable')
                raise
            try:
                page=browser.new_page(viewport={'width':390,'height':844})
                page.set_content("""<!doctype html><html lang="en"><head><style>
                    body{font-family:Arial}.box{position:absolute;top:60px;width:110px;height:40px}
                    .a{left:10px}.b{left:35px}
                    .clip{width:55px;white-space:nowrap;overflow:hidden}
                    .ellipsis{width:50px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
                    </style></head><body><main><h1>Title</h1>
                    <button class="box a">One</button><button class="box b">Two</button>
                    <p class="clip">A deliberately long and clipped label</p>
                    <p class="ellipsis">Intentionally ellipsized label</p>
                    </main></body></html>""")
                signal=page.evaluate(li.DOM_LAYOUT_PROBE)
                self.assertGreaterEqual(signal['counts']['overlapping_action_targets'],1)
                self.assertGreaterEqual(signal['counts']['potentially_clipped_text'],1)
                self.assertGreaterEqual(signal['text_elements_sampled'],2)
                self.assertNotIn('deliberately long',str(signal))
            finally:
                browser.close()

    @unittest.skipIf(importlib.util.find_spec('playwright') is None, 'Optional Playwright unavailable')
    def test_no_false_overlap_on_normal_controls(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser=p.chromium.launch(headless=True,executable_path=shutil.which('chromium'))
            except Exception as exc:
                if "Executable doesn't exist" in str(exc):
                    self.skipTest('Chromium unavailable')
                raise
            try:
                page=browser.new_page()
                page.set_content('<html><body><main><button style="width:100px;height:40px">One</button>'
                                 '<button style="width:100px;height:40px;margin-left:20px">Two</button>'
                                 '</main></body></html>')
                self.assertEqual(page.evaluate(li.DOM_LAYOUT_PROBE)['counts']['overlapping_action_targets'],0)
            finally:
                browser.close()

if __name__ == '__main__':
    unittest.main()
