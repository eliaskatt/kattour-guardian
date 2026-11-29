# Kattour Guardian Design Audit (v1.2.0)

## New in v1.4 — composition and layout review

The optional localhost Playwright audit also flags substantial overlap between actionable controls and potentially clipped text. It samples up to 120 controls and 180 text elements per viewport and reports known rule IDs and numeric counters only, never raw page text, CSS values, selectors, URLs or screenshots. Before/after comparison separates new issues, persistent issues and improvements. Overlay overlap and truncation can be intentional: verify the rendered screen before correcting it. For aesthetic critique see [Composition Review](skills/kattour-guardian/references/composition-review.md).


## New in v1.3.0 — CSS design-quality checks

The optional localhost Playwright auditor samples up to 300 visible text-bearing nodes per viewport to flag potential insufficient text contrast, text smaller than 12 CSS pixels, missing main landmarks, and multiple H1 headings. Its conservative model skips gradients, overlays, image layers and transparent backgrounds instead of inventing a score. Reports include recognized rule IDs, counts, sampling coverage and targeted repair suggestions, but never page text or computed colors. Signals feed the existing before/after regression classification. See [Design Quality Guide](skills/kattour-guardian/references/design-quality.md).

Complete accessibility also requires keyboard, screen reader, zoom and realistic user testing. Native mobile apps need separate platform tooling.

**Evidence-based, local-first UI comparison for websites, web apps and locally served mobile-web previews.** Use it to compare a baseline and a changed implementation on mobile and desktop. It combines deterministic browser DOM/layout signals with pixel difference measurements and returns a prioritized remediation brief. The tool does **not** make aesthetic judgments or edit application code.

## What the auditor checks

- **Actual rendered pages** at 390 × 844 (mobile) and 1440 × 900 (desktop) using opt-in Playwright/Chromium.
- **Visible browser signals**, including unexpected horizontal overflow, broken images, missing accessible names, `alt` text, document language/title, and small mobile targets.
- **Screenshot changes**, including changed-pixel percentage, changed area bounds and optional local red-highlight PNGs.
- **Regressions vs. improvements:** reports newly introduced or worsened findings, persistent findings and improved findings separately.
- **Actionable Claude handoff:** outputs a compact corrective prompt that references observed rule IDs, counts, viewport and recommended fixes rather than copying the whole project.

Pixel change is **not automatically a failure**: changing colors, layouts and fonts may be the purpose of the redesign. The tool only identifies measured differences. The human designer must approve visual direction, typography, spacing and product fit.

## Installation

Use the **complete repository checkout** or the scripts under an installed Claude Code skill folder:

```bash
python -m pip install 'Pillow>=10,<13' playwright
python -m playwright install chromium
```

Claude.ai custom skill upload is intentionally a **Markdown-only** ZIP, without executable Python files or filesystem/browser permissions. Claude can follow the documented audit process when tools are available, but uploading the ZIP alone does not run this CLI.

## Option A: compare two locally running versions

Run two versions of an application on *authorized local loopback addresses* (for example, baseline on port 3000 and candidate on port 3001). Use stable mock data, the same browser and fonts, and no real customer accounts.

```bash
python scripts/design_audit.py \
  --baseline-url http://127.0.0.1:3000/ \
  --candidate-url http://127.0.0.1:3001/ \
  --evidence-dir .guardian-cache/design-review \
  --format markdown \
  --output .guardian-cache/design-review.md
```

If you have only one local server, switch builds sequentially and use Option B.

**Optional evidence files** (never automatically uploaded):

```text
.guardian-cache/design-review/
  before/guardian-mobile.png
  before/guardian-desktop.png
  after/guardian-mobile.png
  after/guardian-desktop.png
  diff/guardian-mobile-highlight.png
  diff/guardian-desktop-highlight.png
```

Without `--evidence-dir`, temporary screenshots are deleted when the audit finishes. Only rule IDs/counts and aggregate pixel metadata appear in JSON, Markdown or prompt outputs.

## Option B: compare two previous captures (offline)

The existing browser auditor can create matching screenshots and JSON reports while you change/restart a local build:

```bash
python skills/kattour-guardian/scripts/browser_audit.py http://127.0.0.1:3000/ \
  --screenshot-dir .guardian-cache/baseline > .guardian-cache/baseline.json
# Change or restart your application and capture again:
python skills/kattour-guardian/scripts/browser_audit.py http://127.0.0.1:3000/ \
  --screenshot-dir .guardian-cache/candidate > .guardian-cache/candidate.json

python scripts/design_audit.py \
  --baseline-dir .guardian-cache/baseline \
  --candidate-dir .guardian-cache/candidate \
  --baseline-report .guardian-cache/baseline.json \
  --candidate-report .guardian-cache/candidate.json \
  --format json
```

You can omit the two report files for **pixel-only** comparison. In that case the output explicitly says DOM/UX regression coverage is unavailable. The screenshot directories must contain `guardian-mobile.png` and `guardian-desktop.png` files. Mismatched screenshot dimensions require recapture or a manual review.

## Use the findings to drive a repair iteration

```bash
python scripts/design_audit.py \
  --baseline-dir .guardian-cache/baseline \
  --candidate-dir .guardian-cache/candidate \
  --baseline-report .guardian-cache/baseline.json \
  --candidate-report .guardian-cache/candidate.json \
  --format prompt --output .guardian-cache/fix-brief.txt
```

In Claude Code (with repository access), use the generated brief to request **targeted source edits**, then re-run the browser audit on the corrected version. The Skill prompts an evidence-based review; the CLI itself never modifies code and does not call Claude or another AI provider. The Claude.ai ZIP similarly does not gain access to your computer just by being installed.

## CI and exit codes

Default exit code **0** means the audit completed successfully, **not** that the UI is perfect. Use `--fail-on-regression` to exit **1** when a recognized browser finding worsens; use `--fail-on-visual-change` only when testing approved fixed visual baselines. Exit **2** signals a configuration or input error. A purely intentional redesign will often exceed the screenshot threshold without being a defect. The default pixel difference limit is 1%; adjust with `--max-change-percent` and use `--pixel-threshold` for per-channel noise.

Quality gate policy: automation should check real regressions, while a human reviews intentional visual differences and real interactions before approval. Do not equate a green job with accessibility compliance or pixel perfection.

## Privacy and limitations

- The browser accepts **HTTP loopback URLs only**. Requests to remote origins are blocked by the existing browser audit; this is **not** a complete browser sandbox. Run only on authorized, disposable local environments with test accounts.
- Local screenshots can include private information. Keep `.guardian-cache/` out of Git and do not attach screenshots to public PRs or send them to LLMs without review.
- Reports do not contain raw page text, DOM content, source lines or screenshots. They use recognized rule IDs and numeric counters only.
- Screenshot comparison is sensitive to dynamic content, animations, font rendering and browser versions. Pin the environment and use deterministic fixtures.
- The current audit does not detect all overlaps, inconsistent branding, bad typography, confusing navigation, conversion problems, screen-reader issues or security vulnerabilities. Manually evaluate these with product/design stakeholders.

Tests: `python -m unittest discover -s tests -p test_design_audit.py -v`.
