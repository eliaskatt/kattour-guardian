#!/usr/bin/env python3
"""Compare authorized UI before/after screenshots and rendered UX findings.

Produces bounded, evidence-led remediation guidance. Local only; never calls an
AI model or uploads screenshots. Visual change is not automatically a defect.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import browser_audit
import visual_compare

VERSION = '1.4.0'
VIEWPORTS = ('mobile', 'desktop')
SEVERITY_ORDER = {'high': 0, 'medium': 1, 'review': 2}
# Only predetermined rule IDs and recommendations can appear in the report;
# source page contents, labels, secrets, and arbitrary JSON strings are not returned.
RULES = {
    'missing_document_title': ('medium', 'Set a descriptive document title appropriate to this screen.'),
    'missing_document_language': ('medium', 'Set the correct lang on the root HTML element.'),
    'missing_viewport_meta': ('medium', 'Provide a mobile viewport meta tag and verify responsive scaling.'),
    'missing_primary_heading': ('review', 'Check the screen hierarchy; provide an appropriate main heading.'),
    'horizontal_overflow': ('medium', 'Locate the element wider than the viewport and repair its responsive constraints. Avoid hiding the bug with global overflow-x:hidden.'),
    'image_alt_missing': ('medium', 'Give informative images meaningful alt text and decorative images alt="".'),
    'input_name_missing': ('medium', 'Associate each visible form control with an accessible label.'),
    'button_name_missing': ('medium', 'Provide each actionable button with an accessible name.'),
    'link_name_missing': ('medium', 'Give navigation links meaningful accessible names.'),
    'broken_image': ('review', 'Check image paths, loading failures and responsive source sets.'),
    'small_pointer_target': ('review', 'Review small tap targets and the applicable WCAG 2.2 exceptions.'),
    'contrast_low_text': ('medium', 'Confirm contrast with the actual visual layers, then improve semantic color tokens; CSS-only checks can miss compositing.'),
    'tiny_visible_text': ('review', 'Check text below 12 CSS pixels for legibility and responsive type scale.'),
    'main_landmark_missing': ('review', 'Review page landmarks; add a main element when appropriate for a full application page.'),
    'multiple_primary_headings': ('review', 'Review the screen heading hierarchy and clarify its primary heading if needed.'),
    'overlapping_action_targets': ('medium', 'Inspect substantial overlap between visible actionable controls; check stacking, responsiveness and keyboard/mouse operability.'),
    'potentially_clipped_text': ('review', 'Check overflow-clipped labels against intentional truncation and responsive design rules; preserve full accessible meaning.'),
    'http_error': ('high', 'Verify the page route, server response and runtime error handling.'),
}
MAX_REPORT_BYTES = 1_000_000


def load_report(path: Path) -> dict:
    """Load a bounded optional DOM-audit report without accepting symlink files."""
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_REPORT_BYTES:
        raise ValueError('Audit report must be a regular JSON file up to 1 MB, without symlinks')
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or not isinstance(data.get('findings'), list):
        raise ValueError('Expected JSON report with a findings array')
    if len(data['findings']) > 500:
        raise ValueError('Too many findings in audit report')
    return data


def observed_signals(report: dict | None) -> tuple[dict[tuple[str, str], int], bool]:
    """Return recognized per-viewport issue counts; never echo uncontrolled text."""
    if report is None:
        return {}, False
    if not isinstance(report, dict) or not isinstance(report.get('findings'), list):
        raise ValueError('Invalid browser audit report')
    counts = {}
    for item in report['findings']:
        if not isinstance(item, dict):
            raise ValueError('Invalid finding object')
        viewport, rule = item.get('viewport'), item.get('rule')
        if viewport not in VIEWPORTS or rule not in RULES or rule == 'http_error':
            continue
        amount = item.get('pixels', 0) if rule == 'horizontal_overflow' else item.get('count', 0)
        if type(amount) is not int or not 0 <= amount <= 1_000_000:
            raise ValueError('Invalid issue count or pixel measurement')
        key = (viewport, rule)
        counts[key] = max(counts.get(key, 0), amount)
    viewports = report.get('viewports', {})
    if not isinstance(viewports, dict):
        raise ValueError('Invalid viewport metadata')
    for viewport in VIEWPORTS:
        entry = viewports.get(viewport, {})
        if not isinstance(entry, dict):
            raise ValueError('Invalid viewport record')
        status = entry.get('http_status')
        if status is not None:
            if type(status) is not int or not 100 <= status <= 599:
                raise ValueError('Invalid HTTP status')
            if status >= 400:
                counts[(viewport, 'http_error')] = 1
    incomplete = bool(report.get('findings_truncated', False))
    # Missing an expected viewport or explicit partial-result indication is a
    # coverage gap, not evidence that the page has no issues.
    if not all(name in viewports for name in VIEWPORTS):
        incomplete = True
    return counts, incomplete


def finding_delta(before: dict | None, after: dict | None, limit: int = 60) -> dict:
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError('limit must be 1..100')
    if before is None and after is None:
        return {'available': False, 'new_or_worse': [], 'still_present': [], 'improved': [],
                'partial_coverage': True}
    if before is None or after is None:
        raise ValueError('Both before and after reports are required to compare UX signals')
    a, incomplete_a = observed_signals(before)
    b, incomplete_b = observed_signals(after)
    new, remaining, fixed = [], [], []
    for viewport, rule in sorted(set(a) | set(b)):
        prev, current = a.get((viewport, rule), 0), b.get((viewport, rule), 0)
        severity, remedy = RULES[rule]
        record = {
            'viewport': viewport, 'rule': rule, 'severity': severity,
            'baseline': prev, 'candidate': current, 'recommendation': remedy,
        }
        if current > prev:
            new.append(record)
        elif current and current == prev:
            remaining.append(record)
        elif current < prev:
            fixed.append(record)
    sorting = lambda issue: (SEVERITY_ORDER[issue['severity']], issue['viewport'], issue['rule'])
    return {'available': True, 'new_or_worse': sorted(new, key=sorting)[:limit],
            'still_present': sorted(remaining, key=sorting)[:limit],
            'improved': sorted(fixed, key=sorting)[:limit],
            'counts': {'new_or_worse': len(new), 'still_present': len(remaining), 'improved': len(fixed)},
            'partial_coverage': incomplete_a or incomplete_b,
            'truncated': max(len(new), len(remaining), len(fixed)) > limit}


def highlight_diffs(before_dir: Path, after_dir: Path, output_dir: Path, threshold: int = 15) -> None:
    """Save optional human-only difference overlays. Never include pixels in reports."""
    from PIL import Image, ImageChops
    output_dir = Path(output_dir)
    if output_dir.exists() and output_dir.is_symlink():
        raise ValueError('Cannot write difference overlays to symlink directory')
    output_dir.mkdir(parents=True, exist_ok=True)
    for viewport in VIEWPORTS:
        a = visual_compare.open_image(Path(before_dir) / f'guardian-{viewport}.png')
        b = visual_compare.open_image(Path(after_dir) / f'guardian-{viewport}.png')
        if a.size != b.size:
            continue
        delta = ImageChops.difference(a, b)
        channels = delta.split()
        maximum = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
        mask = maximum.point(lambda value: 185 if value >= threshold else 0)
        marked = Image.composite(Image.new('RGB', b.size, (235, 70, 90)), b, mask)
        marked.save(output_dir / f'guardian-{viewport}-highlight.png', 'PNG')


def assemble(before_dir: Path, after_dir: Path, before_report: dict | None = None,
             after_report: dict | None = None, pixel_threshold: int = 15,
             max_change_percent: float = 1.0, max_issues: int = 60,
             evidence_dir: Path | None = None) -> dict:
    visuals = visual_compare.compare_directories(
        Path(before_dir), Path(after_dir), pixel_threshold, max_change_percent)
    delta = finding_delta(before_report, after_report, max_issues)
    regressions = delta['new_or_worse']
    has_regressions = bool(regressions)
    visual_review = visuals['status'] == 'review_required'
    result_status = ('regressions_found' if has_regressions else
                     'visual_review_required' if visual_review else 'within_visual_tolerance')
    if evidence_dir is not None:
        highlight_diffs(before_dir, after_dir, evidence_dir, pixel_threshold)
    return {
        'tool': 'kattour-guardian-design-audit', 'version': VERSION,
        'status': result_status,
        'has_new_ux_regressions': has_regressions,
        'visual_change_needs_human_review': visual_review,
        'visual_comparison': visuals,
        'ux': delta,
        'next_action': ('Fix observed regressions first; repeat both checks and review screenshots.'
                        if has_regressions else
                        'Review visual differences with the design brief before approving the redesign.'
                        if visual_review else
                        'Verify core interactions, keyboard behavior and real-device experience manually.'),
        'limitations': [
            'Changed pixels do not imply poor design; intended visual changes require human approval.',
            'Automated findings are heuristic and may include false positives.',
            'No font quality, branding, usability sessions, screen-reader testing or WCAG certification.',
            'No code is edited, AI API contacted, or screenshots uploaded by this tool.',
            'Reports show rule IDs and counts only; screenshots may contain private content and stay local.',
        ],
    }


def audit_urls(baseline_url: str, candidate_url: str, pixel_threshold: int = 15,
               max_change_percent: float = 1.0, max_issues: int = 60,
               evidence_dir: Path | None = None, chromium_executable: str | None = None) -> dict:
    """Capture two explicitly authorized local HTTP pages and compare both."""
    browser_audit.validate_target(baseline_url)
    browser_audit.validate_target(candidate_url)
    if evidence_dir is not None:
        evidence_dir = Path(evidence_dir)
        if evidence_dir.exists() and evidence_dir.is_symlink():
            raise ValueError('Evidence destination must not be a symlink')
        evidence_dir.mkdir(parents=True, exist_ok=True)

    def compare_in(folder: Path) -> dict:
        before_dir, after_dir = folder / 'before', folder / 'after'
        before = browser_audit.run_audit(baseline_url, max_findings=100,
                                         screenshot_dir=before_dir,
                                         chromium_executable=chromium_executable)
        after = browser_audit.run_audit(candidate_url, max_findings=100,
                                        screenshot_dir=after_dir,
                                        chromium_executable=chromium_executable)
        return assemble(before_dir, after_dir, before, after, pixel_threshold,
                        max_change_percent, max_issues,
                        (folder / 'diff') if evidence_dir is not None else None)

    if evidence_dir is not None:
        return compare_in(evidence_dir)
    with tempfile.TemporaryDirectory(prefix='guardian-design-audit-') as temp:
        return compare_in(Path(temp))


def fix_prompt(report: dict, max_chars: int = 6000) -> str:
    """Minimal handoff prompt; no page content, screenshot bytes or arbitrary code."""
    if type(max_chars) is not int or not 600 <= max_chars <= 20000:
        raise ValueError('max_chars must be 600..20000')
    lines = [
        'Use Kattour Guardian to improve the existing website/app design.',
        'Preserve approved branding, business logic and working interactions.',
        'Use the actual project files; do not guess UI implementation details.',
        'The following local before/after browser findings need review:',
    ]
    ux = report['ux']
    if not ux['available']:
        lines.append('- No browser DOM reports provided. Run a localhost browser audit on both versions first.')
    else:
        issues = ux['new_or_worse'] + ux['still_present']
        for item in issues[:25]:
            lines.append(f"- {item['severity'].upper()} {item['viewport']} / {item['rule']}: "
                         f"{item['baseline']} -> {item['candidate']}. {item['recommendation']}")
        if not issues:
            lines.append('- No recognized DOM rule regressions; manually review visual and behavior changes.')
    for name in VIEWPORTS:
        row = report['visual_comparison']['viewports'][name]
        pct = row.get('changed_percent')
        lines.append(f'- {name} screenshot: {pct}% changed pixels.' if pct is not None
                     else f'- {name} screenshot dimensions differ; recapture with identical viewports.')
    lines.extend([
        'Treat screenshot changes as differences, not automatic defects. Ask for visual approval.',
        'Make the smallest corrective edits; rerun the same browser and screenshot tests.',
        'Verify keyboard navigation, responsive reflow and mobile touch states manually.',
        'Report changed files, measured improvements, remaining findings and untested behavior.',
    ])
    output = '\n'.join(lines)
    return output[:max_chars - 40].rsplit('\n', 1)[0] + '\n[Report truncated]' if len(output) > max_chars else output


def markdown(report: dict) -> str:
    lines = ['# Kattour Guardian Design Audit', '',
             f"Status: **{report['status']}**", '',
             '| Viewport | Changed pixels | Bounding box |',
             '| --- | ---: | --- |']
    for viewport in VIEWPORTS:
        row = report['visual_comparison']['viewports'][viewport]
        value = row.get('changed_percent')
        lines.append(f"| {viewport} | {str(value)+'%' if value is not None else 'size mismatch'} | {row.get('bounding_box')} |")
    lines += ['', '## New or worsened UX findings']
    ux = report['ux']
    if not ux['available']:
        lines.append('No structured browser reports supplied; pixel review only.')
    else:
        if not ux['new_or_worse']:
            lines.append('No recognized new DOM regressions in the supplied reports.')
        for item in ux['new_or_worse']:
            lines.append(f"- **{item['severity']}** {item['viewport']}/{item['rule']}: "
                         f"{item['baseline']} -> {item['candidate']}. {item['recommendation']}")
        if ux['still_present']:
            lines += ['', '## Still present']
            for item in ux['still_present']:
                lines.append(f"- {item['viewport']}/{item['rule']} ({item['candidate']}): {item['recommendation']}")
        if ux['improved']:
            lines += ['', '## Improved']
            for item in ux['improved']:
                lines.append(f"- {item['viewport']}/{item['rule']}: {item['baseline']} -> {item['candidate']}")
        if ux['partial_coverage']:
            lines += ['', '**Coverage gap:** At least one browser report was truncated or lacked viewport data.']
    lines += ['', '## Next action', report['next_action'], '',
              '**Limitation:** Pixel differences alone cannot assess visual quality. Approve intended changes manually.']
    return '\n'.join(lines) + '\n'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline-url', help='Authorized loopback URL of original UI')
    parser.add_argument('--candidate-url', help='Authorized loopback URL of changed UI')
    parser.add_argument('--baseline-dir', type=Path, help='Existing baseline screenshots')
    parser.add_argument('--candidate-dir', type=Path, help='Existing candidate screenshots')
    parser.add_argument('--baseline-report', type=Path, help='Optional prior browser audit JSON')
    parser.add_argument('--candidate-report', type=Path, help='Optional candidate browser audit JSON')
    parser.add_argument('--pixel-threshold', type=int, default=15)
    parser.add_argument('--max-change-percent', type=float, default=1.0)
    parser.add_argument('--max-issues', type=int, default=60)
    parser.add_argument('--evidence-dir', type=Path,
                        help='Opt in to retain screenshots and difference highlights locally')
    parser.add_argument('--chromium-executable')
    parser.add_argument('--format', choices=('json', 'markdown', 'prompt'), default='markdown')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--fail-on-regression', action='store_true')
    parser.add_argument('--fail-on-visual-change', action='store_true',
                        help='Strict mode: fail on pixel differences above threshold; use only with approved fixed baselines')
    args = parser.parse_args(argv)
    url_mode = args.baseline_url is not None or args.candidate_url is not None
    dir_mode = args.baseline_dir is not None or args.candidate_dir is not None
    if url_mode == dir_mode:
        parser.error('Supply exactly one complete pair: --baseline-url/--candidate-url or --baseline-dir/--candidate-dir')
    if url_mode and (not args.baseline_url or not args.candidate_url):
        parser.error('Both local URLs are required')
    if dir_mode and (args.baseline_dir is None or args.candidate_dir is None):
        parser.error('Both screenshot folders are required')
    if bool(args.baseline_report) != bool(args.candidate_report):
        parser.error('Both baseline and candidate browser JSON reports are required')
    if url_mode and args.baseline_report:
        parser.error('Do not supply saved JSON reports when capturing live pages')
    if dir_mode and args.evidence_dir:
        parser.error('Evidence directory is only supported when capturing live URLs')
    try:
        if url_mode:
            result = audit_urls(args.baseline_url, args.candidate_url,
                                args.pixel_threshold, args.max_change_percent,
                                args.max_issues, args.evidence_dir, args.chromium_executable)
        else:
            before = load_report(args.baseline_report) if args.baseline_report else None
            after = load_report(args.candidate_report) if args.candidate_report else None
            result = assemble(args.baseline_dir, args.candidate_dir, before, after,
                              args.pixel_threshold, args.max_change_percent, args.max_issues)
        output = (json.dumps(result, indent=2) if args.format == 'json' else
                  fix_prompt(result) if args.format == 'prompt' else markdown(result)) + '\n'
        if args.output:
            if args.output.is_symlink():
                raise ValueError('Refusing to overwrite symlink output')
            args.output.write_text(output, encoding='utf-8')
        else:
            print(output, end='')
        if args.fail_on_regression and result['has_new_ux_regressions']:
            return 1
        if args.fail_on_visual_change and result['visual_change_needs_human_review']:
            return 1
        return 0
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print('Design audit could not complete: ' + type(exc).__name__ + ': ' + str(exc)[:240], file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
