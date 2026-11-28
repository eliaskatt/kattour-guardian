"""Regression tests for the design-first screenshot/DOM comparison workflow."""
from __future__ import annotations
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'skills/kattour-guardian/scripts'))
import design_audit as da


def report(*,mobile=None,desktop=None,broken=0,partial=False,status=200):
    findings=[]
    if mobile is not None:
        findings.append({'viewport':'mobile','rule':'horizontal_overflow','severity':'medium','count':1,'pixels':mobile})
    if desktop is not None:
        findings.append({'viewport':'desktop','rule':'horizontal_overflow','severity':'medium','count':1,'pixels':desktop})
    if broken:
        findings.append({'viewport':'mobile','rule':'broken_image','severity':'review','count':broken})
    return {'findings':findings,'findings_truncated':partial,
            'viewports':{'mobile':{'http_status':status},'desktop':{'http_status':200}}}


@unittest.skipIf(Image is None, "Optional Pillow not installed")
class DesignAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.baseline=self.root/'before'
        self.candidate=self.root/'after'
        self.baseline.mkdir();self.candidate.mkdir()
        for name in da.VIEWPORTS:
            Image.new('RGB',(16,16),'white').save(self.baseline/f'guardian-{name}.png')
            Image.new('RGB',(16,16),'white').save(self.candidate/f'guardian-{name}.png')

    def change(self,viewport='mobile'):
        path=self.candidate/f'guardian-{viewport}.png'
        pic=Image.open(path).convert('RGB')
        for x in range(5):
            for y in range(5):
                pic.putpixel((x,y),(10,20,30))
        pic.save(path)

    def test_identical_and_observed_regression(self):
        before=report(mobile=2,broken=3)
        after=report(mobile=51,broken=1)
        result=da.assemble(self.baseline,self.candidate,before,after)
        self.assertEqual(result['status'],'regressions_found')
        self.assertEqual(result['ux']['new_or_worse'][0]['rule'],'horizontal_overflow')
        self.assertEqual(result['ux']['improved'][0]['rule'],'broken_image')
        self.assertFalse(result['visual_change_needs_human_review'])
        self.assertIn('overflow', da.fix_prompt(result))

    def test_intentional_visual_change_not_classified_as_defect(self):
        self.change()
        result=da.assemble(self.baseline,self.candidate,report(),report())
        self.assertEqual(result['status'],'visual_review_required')
        self.assertFalse(result['has_new_ux_regressions'])
        self.assertAlmostEqual(result['visual_comparison']['viewports']['mobile']['changed_percent'],9.7656)
        self.assertNotIn('Source content:', str(result))

    def test_prior_issue_still_present_without_false_regression(self):
        result=da.assemble(self.baseline,self.candidate,report(mobile=20),report(mobile=20))
        self.assertFalse(result['has_new_ux_regressions'])
        self.assertEqual(result['ux']['still_present'][0]['rule'],'horizontal_overflow')

    def test_status_404_to_200_counts_as_improvement(self):
        result=da.assemble(self.baseline,self.candidate,report(status=404),report(status=200))
        self.assertFalse(result['has_new_ux_regressions'])
        self.assertEqual(result['ux']['improved'][0]['rule'],'http_error')

    def test_broken_image_new_is_review_finding(self):
        result=da.assemble(self.baseline,self.candidate,report(),report(broken=2))
        self.assertTrue(result['has_new_ux_regressions'])
        self.assertEqual(result['ux']['new_or_worse'][0]['severity'],'review')

    def test_without_dom_reports_is_explicitly_unverified(self):
        self.change('desktop')
        result=da.assemble(self.baseline,self.candidate)
        self.assertFalse(result['ux']['available'])
        self.assertTrue(result['ux']['partial_coverage'])
        self.assertIn('No browser DOM reports provided',da.fix_prompt(result))

    def test_report_truncation_flags_coverage_gap(self):
        result=da.assemble(self.baseline,self.candidate,report(partial=True),report())
        self.assertTrue(result['ux']['partial_coverage'])

    def test_invalid_signal_count_rejected(self):
        data=report()
        data['findings']=[{'viewport':'mobile','rule':'broken_image','count':-1}]
        with self.assertRaises(ValueError):
            da.observed_signals(data)
        data['findings'][0]['count']=True
        with self.assertRaises(ValueError):
            da.observed_signals(data)

    def test_never_echo_untrusted_page_text_in_report_or_fix_prompt(self):
        danger=report()
        danger['findings']=[{'viewport':'mobile','rule':'image_alt_missing',
                            'count':1,'detail':'password=PRIVATEVALUE'}]
        result=da.assemble(self.baseline,self.candidate,report(),danger)
        self.assertNotIn('PRIVATEVALUE',json.dumps(result))
        self.assertNotIn('PRIVATEVALUE',da.fix_prompt(result))
        self.assertNotIn('PRIVATEVALUE',da.markdown(result))

    def test_optional_private_diff_overlay(self):
        self.change()
        folder=self.root/'highlights'
        result=da.assemble(self.baseline,self.candidate,report(),report(),evidence_dir=folder)
        self.assertTrue((folder/'guardian-mobile-highlight.png').is_file())
        self.assertNotIn(str(folder),json.dumps(result))
        self.assertFalse((folder/'guardian-desktop.png').exists())

    def test_refuse_symlink_report(self):
        real=self.root/'real.json'
        real.write_text(json.dumps(report()))
        link=self.root/'link.json'
        link.symlink_to(real)
        with self.assertRaises(ValueError):
            da.load_report(link)

    def test_live_url_scope_blocks_remote_and_invalid(self):
        with self.assertRaises(ValueError):
            da.audit_urls('https://example.com/','http://127.0.0.1:8080/')
        with self.assertRaises(ValueError):
            da.audit_urls('http://127.0.0.1:8080/','http://169.254.169.254/')

    def test_live_capture_flow_with_mocked_browser(self):
        def capture(url,max_findings,screenshot_dir,chromium_executable):
            screenshot_dir.mkdir(parents=True,exist_ok=True)
            for view in da.VIEWPORTS:
                Image.new('RGB',(20,20),'white' if 'baseline' in url else 'black').save(screenshot_dir/f'guardian-{view}.png')
            return report(mobile=0 if 'baseline' in url else 60)
        with patch.object(da.browser_audit,'run_audit',side_effect=capture) as mocked:
            result=da.audit_urls('http://127.0.0.1:3000/baseline','http://127.0.0.1:3000/after')
        self.assertEqual(mocked.call_count,2)
        self.assertEqual(result['status'],'regressions_found')
        self.assertTrue(result['visual_change_needs_human_review'])

    def test_cli_exit_policy_does_not_block_intentional_redesign(self):
        self.change()
        base=[sys.executable,str(ROOT/'scripts/design_audit.py'),
              '--baseline-dir',str(self.baseline),'--candidate-dir',str(self.candidate)]
        result=subprocess.run(base+['--format','json','--fail-on-regression'],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'],'visual_review_required')
        strict=subprocess.run(base+['--fail-on-visual-change'],capture_output=True,text=True)
        self.assertEqual(strict.returncode,1)

    def test_cli_regression_gate_and_prompt(self):
        a=self.root/'a.json';b=self.root/'b.json'
        a.write_text(json.dumps(report(mobile=0)),encoding='utf-8')
        b.write_text(json.dumps(report(mobile=70)),encoding='utf-8')
        base=[sys.executable,str(ROOT/'scripts/design_audit.py'),
              '--baseline-dir',str(self.baseline),'--candidate-dir',str(self.candidate),
              '--baseline-report',str(a),'--candidate-report',str(b)]
        result=subprocess.run(base+['--fail-on-regression','--format','prompt'],capture_output=True,text=True)
        self.assertEqual(result.returncode,1)
        self.assertIn('horizontal_overflow',result.stdout)

    def test_real_browser_pair_when_playwright_and_chromium_available(self):
        import importlib.util
        import http.server
        import socketserver
        import threading
        import shutil
        if importlib.util.find_spec('playwright') is None or not hasattr(da.browser_audit, 'DOM_PROBE'):
            self.skipTest('Optional full Playwright browser auditor unavailable')
        server_root = self.root / 'site'
        server_root.mkdir()
        (server_root / 'before.html').write_text(
            '<!doctype html><html lang="en"><head><title>Before</title>'
            '<meta name="viewport" content="width=device-width,initial-scale=1"></head>'
            '<body><main><h1>Before</h1><button aria-label="Continue">Next</button>'
            '</main></body></html>', encoding='utf-8')
        (server_root / 'after.html').write_text(
            '<!doctype html><html lang="en"><head><title>After</title>'
            '<meta name="viewport" content="width=device-width,initial-scale=1"></head>'
            '<body><main><h1>After</h1><button aria-label="Continue">Next</button>'
            '<div style="width:1800px;height:20px">Wide element</div>'
            '</main></body></html>', encoding='utf-8')
        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self,*args,**kwargs):
                super().__init__(*args,directory=str(server_root),**kwargs)
            def log_message(self,*args):
                pass
        class Server(socketserver.ThreadingMixIn,http.server.HTTPServer):
            daemon_threads = True
        webserver = Server(('127.0.0.1',0),Handler)
        worker = threading.Thread(target=webserver.serve_forever,daemon=True)
        worker.start()
        self.addCleanup(webserver.server_close)
        self.addCleanup(webserver.shutdown)
        origin=f'http://127.0.0.1:{webserver.server_port}'
        try:
            result=da.audit_urls(origin+'/before.html',origin+'/after.html',
                                 chromium_executable=shutil.which('chromium') or shutil.which('google-chrome'))
        except Exception as exc:
            cause = str(getattr(exc,'__cause__',''))
            if "Executable doesn't exist" in str(exc) or 'ERR_BLOCKED_BY_ADMINISTRATOR' in cause:
                self.skipTest('Browser runtime or network sandbox is unavailable')
            raise
        self.assertTrue(result['has_new_ux_regressions'])
        self.assertIn('horizontal_overflow', [item['rule'] for item in result['ux']['new_or_worse']])

    def test_dimension_mismatch_report_requires_manual_review(self):
        Image.new('RGB',(14,16),'white').save(self.candidate/'guardian-mobile.png')
        result=da.assemble(self.baseline,self.candidate,report(),report())
        self.assertTrue(result['visual_change_needs_human_review'])
        self.assertEqual(result['visual_comparison']['viewports']['mobile']['status'],'dimension_mismatch')


if __name__=='__main__':
    unittest.main()
