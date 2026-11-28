# Evidence-led visual UI verification

Use this reference after creating or redesigning a website, web-app screen or mobile-web interface. The aim is **verified iteration**, not a fake design score.

## A compact before/after workflow

1. **Preserve the intended experience:** record the brand/design constraints, primary flow, test account/fixture, key routes and expected states. Do not silently change existing product semantics.
2. **Capture a baseline:** at representative mobile and desktop viewports in a controlled browser. Use consistent fonts, test data, viewport, locale and animation settings.
3. **Implement a small coherent improvement:** follow the existing component system where possible. Record what you intentionally changed.
4. **Inspect the candidate:** verify rendered structure, navigation and controls, form labels, responsive overflow, broken images and touch affordances. Exercise the primary path and error/loading states.
5. **Compare evidence:** use screenshot diff metadata and browser/DOM findings. A pixel difference is not a design defect; distinguish intentionally redesigned regions from unintended regressions.
6. **Fix observed regressions:** prioritize newly broken flows, inaccessible controls and responsive layout regressions. Use targeted patches and retest after each meaningful fix.
7. **Request human approval:** have a person judge the visual concept, typography, coherence and business goals. Record untested devices, screen-reader gaps and remaining design decisions.

## Kattour Guardian tools if locally available

The full repository checkout includes `scripts/design_audit.py` (requires opt-in Playwright + Pillow) and `skills/kattour-guardian/scripts/browser_audit.py`. A full Claude Code skill-directory installation also includes the design-audit and screenshot comparison scripts under its `scripts/` folder. For example:

```bash
python scripts/design_audit.py \
  --baseline-url http://127.0.0.1:3000/ \
  --candidate-url http://127.0.0.1:3001/ \
  --format markdown
```

Or, when invoking the skill directly:

```bash
python .claude/skills/kattour-guardian/scripts/design_audit.py \
  --baseline-url http://127.0.0.1:3000/ \
  --candidate-url http://127.0.0.1:3001/ \
  --format prompt
```

Use `--evidence-dir .guardian-cache/design` **only** if you have approval to retain potentially sensitive screenshots. For offline screenshot/report capture and separate passes, see the repository's `DESIGN_AUDIT.md` when available. Run with `--fail-on-regression` for a CI gate on newly observed issues, **not** for all intentional pixel changes. If browser tools are unavailable, explicitly label findings as design recommendations and do not invent screenshots or test results.

## How to act on a design audit

- **New horizontal overflow:** inspect the actual overflowing element and repair the grid/flex/container sizing; do not mask it with global overflow clipping.
- **New unlabeled controls:** use accessible names, native buttons, associated form labels and visible focus.
- **New broken images:** verify local asset paths and dynamic source sets.
- **Changed pixels only:** review highlighted regions with the original brief and visual design approval criteria. Avoid automatically restoring an old layout when a redesign was requested.
- **Remaining issues:** acknowledge them and fix according to user impact, not just how many scanner findings are produced.

Keep the final handoff focused: what changed, verified mobile/desktop outcomes, improvements, regressions, and manual checks still needed. Reuse earlier decisions and only include relevant source excerpts to minimize wasted tokens. Nothing here guarantees WCAG conformance, security or a fixed token-saving percentage.
