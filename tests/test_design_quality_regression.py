"""Regression-classification integration for new CSS design rules."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/kattour-guardian/scripts'))
import design_audit

class QualityRegressionTests(unittest.TestCase):
    @staticmethod
    def report(count):
        return {'findings':[{'viewport':'mobile','rule':'contrast_low_text',
                             'count':count,'severity':'medium'}],
                'viewports':{'mobile':{'http_status':200},
                             'desktop':{'http_status':200}}}

    def test_contrast_regression_and_improvement(self):
        result = design_audit.finding_delta(self.report(1), self.report(4))
        self.assertEqual(result['new_or_worse'][0]['rule'], 'contrast_low_text')
        self.assertEqual(result['new_or_worse'][0]['candidate'], 4)
        after = design_audit.finding_delta(self.report(4), self.report(1))
        self.assertEqual(after['improved'][0]['rule'], 'contrast_low_text')

    def test_untrusted_detail_does_not_escape(self):
        before = self.report(0)
        after = self.report(2)
        after['findings'][0]['detail'] = 'PRIVATE_VALUE'
        result = design_audit.finding_delta(before, after)
        self.assertNotIn('PRIVATE_VALUE', str(result))

if __name__ == '__main__':
    unittest.main()
