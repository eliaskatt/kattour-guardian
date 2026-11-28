#!/usr/bin/env python3
"""Privacy-conscious, bounded rendered CSS design-quality signals.

This module is a helper for browser_audit.py. It does not collect page text,
URLs, screenshots or computed color values in its JSON output. These are
heuristics, not an automated WCAG conformance or visual-design evaluation.
"""
from __future__ import annotations

DOM_QUALITY_PROBE = r"""() => {
  const MAX_SAMPLES = 300;
  const counts = {contrast_low_text: 0, tiny_visible_text: 0,
    main_landmark_missing: 0, multiple_primary_headings: 0};
  const visible = el => {
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && s.display !== 'none' &&
      s.visibility !== 'hidden' && Number(s.opacity) > 0;
  };
  const main = [...document.querySelectorAll('main,[role="main"]')].filter(visible);
  counts.main_landmark_missing = main.length ? 0 : 1;
  const headings = [...document.querySelectorAll('h1')].filter(visible);
  counts.multiple_primary_headings = Math.max(0, headings.length - 1);
  // Computed values are normally rgb/rgba numbers. Reject unsupported formats.
  const color = value => {
    const m = /^(rgba?)\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s/]+([\d.]+))?\s*\)$/.exec(value);
    if (!m) return null;
    const rgba = [Number(m[2]), Number(m[3]), Number(m[4]), m[5] === undefined ? 1 : Number(m[5])];
    if (rgba.some(n => !Number.isFinite(n)) || rgba.slice(0,3).some(n => n < 0 || n > 255) || rgba[3] < 0 || rgba[3] > 1) return null;
    return rgba;
  };
  const luminance = rgba => {
    const linear = rgba.slice(0, 3).map(n => {
      const x = n / 255;
      return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
    });
    return linear[0] * 0.2126 + linear[1] * 0.7152 + linear[2] * 0.0722;
  };
  // A trustworthy CSS-only comparison needs a fully opaque color and a solid
  // ancestor background; translucent/gradient/image/opacity layers are skipped.
  const solidBackground = el => {
    for (let node = el; node && node.nodeType === 1; node = node.parentElement) {
      const s = getComputedStyle(node);
      if (Number(s.opacity) !== 1 || s.backgroundImage !== 'none' ||
          s.filter !== 'none' || s.mixBlendMode !== 'normal') return null;
      const rgba = color(s.backgroundColor);
      if (!rgba) return null;
      if (rgba[3] > 0 && rgba[3] < 1) return null;
      if (rgba[3] === 1) return rgba;
    }
    // Do not assume the canvas is white when no opaque background is declared.
    return null;
  };
  const candidates = document.querySelectorAll('p,li,a,button,label,span,small,td,th,h1,h2,h3,h4,h5,h6');
  let sampled = 0, notAssessable = 0, eligible = 0, tinySampled = 0;
  for (const el of candidates) {
    if (sampled >= MAX_SAMPLES) break;
    // Inspect direct text only so nested text is not counted twice.
    const direct = [...el.childNodes].some(n => n.nodeType === 3 && (n.textContent || '').trim());
    if (!direct || !visible(el)) continue;
    sampled++;
    const s = getComputedStyle(el);
    const px = Number.parseFloat(s.fontSize);
    if (Number.isFinite(px) && px < 12) { counts.tiny_visible_text++; tinySampled++; }
    const fg = color(s.color);
    const bg = solidBackground(el);
    if (!fg || fg[3] !== 1 || !bg) { notAssessable++; continue; }
    const large = px >= 24 || (px >= 18.66 && (Number.parseInt(s.fontWeight, 10) || (s.fontWeight === 'bold' ? 700 : 400)) >= 700);
    const a = luminance(fg), b = luminance(bg);
    const ratio = (Math.max(a,b) + 0.05) / (Math.min(a,b) + 0.05);
    eligible++;
    if (ratio + 1e-6 < (large ? 3 : 4.5)) counts.contrast_low_text++;
  }
  return {counts, text_nodes_sampled: sampled,
    contrast_compared: eligible, contrast_not_assessable: notAssessable,
    sample_cap_reached: sampled >= MAX_SAMPLES,
    disclaimer: 'CSS-only approximate contrast. Not a WCAG or visual-design score.'};
}"""

QUALITY_RULES = {
    'contrast_low_text': (
        'medium', 'Visible text may have insufficient CSS color contrast; check the rendered result and WCAG thresholds.'),
    'tiny_visible_text': (
        'review', 'Visible text below 12 CSS pixels needs legibility review; avoid miniature body copy.'),
    'main_landmark_missing': (
        'review', 'Provide a semantic main landmark on full application pages where appropriate.'),
    'multiple_primary_headings': (
        'review', 'Review the primary heading hierarchy and use a coherent screen structure.'),
}


def quality_findings(signals: dict, viewport: str) -> list[dict]:
    """Convert known numeric counters into bounded findings, ignoring page content."""
    if viewport not in ('mobile', 'desktop') or not isinstance(signals, dict):
        raise ValueError('Invalid design-quality viewport or signals')
    values = signals.get('counts', {})
    if not isinstance(values, dict):
        raise ValueError('Invalid design-quality counts')
    findings = []
    for rule, (severity, message) in QUALITY_RULES.items():
        count = values.get(rule, 0)
        if type(count) is not int or count < 0 or count > 300:
            raise ValueError('Invalid design-quality count')
        if count:
            findings.append({'viewport': viewport, 'rule': rule, 'severity': severity,
                             'count': count, 'detail': message})
    return findings


def safe_quality_summary(signals: dict) -> dict:
    """Expose only bounded measurements, never text or CSS values."""
    if not isinstance(signals, dict):
        raise ValueError('Invalid design-quality signals')
    keys = ('text_nodes_sampled', 'contrast_compared', 'contrast_not_assessable')
    result = {}
    for field in keys:
        value = signals.get(field, 0)
        if type(value) is not int or not 0 <= value <= 300:
            raise ValueError('Invalid design-quality sample count')
        result[field] = value
    result['sample_cap_reached'] = signals.get('sample_cap_reached') is True
    result['notice'] = 'CSS-only sampled signals, not WCAG conformance or an aesthetic quality score.'
    return result
