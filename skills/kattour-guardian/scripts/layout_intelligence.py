#!/usr/bin/env python3
"""Bounded, privacy-preserving rendered-layout signals for design reviews.

This is NOT a visual AI model or an accessibility conformance audit. The JS
probe never returns DOM strings, selectors, URLs, CSS values or coordinates.
"""
from __future__ import annotations

DOM_LAYOUT_PROBE = r"""() => {
  const MAX_CONTROLS = 120, MAX_TEXT = 180, MAX_PAIRS = 40;
  const visible = el => {
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && s.visibility === 'visible' &&
      s.display !== 'none' && Number(s.opacity) > 0 &&
      r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
  };
  const controls = [];
  let controlCap = false;
  for (const el of document.querySelectorAll('button,a[href],input:not([type="hidden"]),select,textarea,[role="button"]')) {
    if (!visible(el) || el.disabled || el.closest('[inert]') || getComputedStyle(el).pointerEvents === 'none') continue;
    if (controls.length >= MAX_CONTROLS) { controlCap = true; break; }
    controls.push({el, rect: el.getBoundingClientRect()});
  }
  let overlapping = 0;
  // Deliberately only report substantial overlaps, not mere touching edges.
  for (let i = 0; i < controls.length && overlapping < MAX_PAIRS; i++) {
    for (let j = i + 1; j < controls.length && overlapping < MAX_PAIRS; j++) {
      const a = controls[i], b = controls[j];
      if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      const ix = Math.max(0, Math.min(a.rect.right,b.rect.right)-Math.max(a.rect.left,b.rect.left));
      const iy = Math.max(0, Math.min(a.rect.bottom,b.rect.bottom)-Math.max(a.rect.top,b.rect.top));
      const area = ix * iy;
      const small = Math.min(a.rect.width*a.rect.height,b.rect.width*b.rect.height);
      if (small > 0 && area >= 100 && area / small > 0.3) overlapping++;
    }
  }
  const textNodes = [];
  let textCap = false;
  for (const el of document.querySelectorAll('p,span,li,label,button,a[href],td,th,h1,h2,h3,h4,h5,h6,small')) {
    if (!visible(el)) continue;
    // Avoid duplicate nested content and do not return any page text.
    if (![...el.childNodes].some(n => n.nodeType === 3 && (n.textContent || '').trim())) continue;
    if (textNodes.length >= MAX_TEXT) { textCap = true; break; }
    textNodes.push(el);
  }
  let clipped = 0;
  const families = new Set();
  for (const el of textNodes) {
    const s = getComputedStyle(el);
    // Intentionally ellipsized labels are not flagged as regressions.
    if (s.textOverflow !== 'ellipsis' && ['hidden','clip'].includes(s.overflowX) &&
        el.scrollWidth > el.clientWidth + 3 && el.clientWidth > 0) clipped++;
    const first = s.fontFamily.split(',')[0].replace(/["']/g,'').trim().toLowerCase();
    if (first) families.add(first);
  }
  return {
    counts: {overlapping_action_targets: overlapping, potentially_clipped_text: clipped},
    controls_sampled: controls.length, text_elements_sampled: textNodes.length,
    distinct_primary_font_families: Math.min(families.size, 180),
    controls_cap_reached: controlCap || overlapping >= MAX_PAIRS,
    text_cap_reached: textCap,
    warning: 'Geometry and overflow heuristics; intentional layering and cropping require human review.'
  };
}"""

LAYOUT_RULES = {
    'overlapping_action_targets': (
        'medium', 'Visible controls substantially overlap; inspect stacking, responsive geometry and operability.'),
    'potentially_clipped_text': (
        'review', 'Visible text may be clipped by an overflow container; verify the intended layout and content at this viewport.'),
}


def _bounded(value: object, max_value: int) -> int:
    if type(value) is not int or not 0 <= value <= max_value:
        raise ValueError('Invalid bounded layout count')
    return value


def layout_findings(signals: dict, viewport: str) -> list[dict]:
    """Convert only recognized numeric counters; drop arbitrary page data."""
    if viewport not in ('mobile', 'desktop') or not isinstance(signals, dict):
        raise ValueError('Invalid layout signals or viewport')
    counts = signals.get('counts', {})
    if not isinstance(counts, dict):
        raise ValueError('Invalid layout counts')
    findings = []
    for rule, (severity, message) in LAYOUT_RULES.items():
        count = _bounded(counts.get(rule, 0), 180 if rule == 'potentially_clipped_text' else 40)
        if count:
            findings.append({'viewport': viewport, 'rule': rule, 'severity': severity,
                             'count': count, 'detail': message})
    return findings


def safe_layout_summary(signals: dict) -> dict:
    """Expose bounded sample counts, not CSS measurements or element identity."""
    if not isinstance(signals, dict):
        raise ValueError('Invalid layout summary')
    caps = {'controls_sampled': 120, 'text_elements_sampled': 180,
            'distinct_primary_font_families': 180}
    result = {key: _bounded(signals.get(key, 0), maximum)
              for key, maximum in caps.items()}
    result['controls_cap_reached'] = signals.get('controls_cap_reached') is True
    result['text_cap_reached'] = signals.get('text_cap_reached') is True
    result['notice'] = ('Sampling only: overlap may be intentional; clipped text and font '
                        'diversity need human review. No visual style score.')
    return result
