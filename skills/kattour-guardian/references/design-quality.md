# Evidence-led CSS design quality and interaction checks

Use this reference after designing or redesigning websites and **mobile-web** interfaces. It supplies measurable hints, not a subjective aesthetic score. Native iOS and Android apps require separate testing tools.

## Signals available in Claude Code (opt-in)

Run the bundled local Playwright auditor when the project is accessible at a permitted HTTP loopback URL. Both mobile and desktop runs now include:

- **Potential low contrast:** a conservative comparison of computed foreground color against the first opaque, solid ancestor background. Uses approximately 4.5:1 for ordinary text and 3:1 for large text. Gradients, images, transparency, overlays and composited layers are skipped. This is **not** a WCAG conformance test.
- **Small visible text:** text below 12 CSS pixels receives a **review hint**, not an automatic accessibility failure.
- **Page landmarks and headings:** a missing main landmark or multiple visible H1s become **contextual review hints**; embedded widgets and special page layouts may need exceptions.
- Existing checks for overflow, accessible control names, broken images, small tap targets, and missing metadata remain available.

The probe samples up to **300 visible, directly text-bearing nodes** per viewport. Results contain only recognized issue IDs, numeric counts, and how many samples could not be assessed. It does not expose page text, input values, CSS color values, screenshots, credentials or URLs in its findings. A zero count is not evidence that the full page was verified.

## Local examples

Install optional packages only after authorization:

```bash
python -m pip install playwright Pillow
python -m playwright install chromium

# Inspect one authorized localhost site
python .claude/skills/kattour-guardian/scripts/browser_audit.py \
  http://127.0.0.1:3000/ --max-findings 80

# Compare two approved local builds and generate a targeted repair brief
python .claude/skills/kattour-guardian/scripts/design_audit.py \
  --baseline-url http://127.0.0.1:3000/ \
  --candidate-url http://127.0.0.1:3001/ \
  --format prompt --fail-on-regression
```

The root `scripts/design_audit.py` wrapper works from a full checkout.

## Review and repair loop

1. Reproduce the same screen and viewport with stable test data.
2. Check any contrast warning against the **actual rendered layers** using a trusted accessibility inspector. Prefer a correction to shared semantic color tokens over per-element overrides.
3. For small text, consider compact-density requirements, zoom, language and line height before changing font sizes.
4. For heading and landmark hints, inspect the whole screen structure and prioritize the user's navigation needs.
5. Apply the smallest coherent changes, rerun identical tests and check keyboard/screen-reader behavior manually. Distinguish an intentional redesign from a broken interaction.

## Privacy and limitations

Run only on authorized, disposable **localhost** applications. Request interception is not a full browser sandbox. Keep any screenshots out of public Git history and mask user data before capture. The CSS-only contrast check cannot cover every layered background, pseudo-element or dynamic state. Visual originality, typography pairing, usability and business goals still require human judgment.

Claude.ai's Markdown-only Skill ZIP provides this methodology but does not execute browsers or access local projects by itself. Claude Code can run the optional tools only when configured with appropriate filesystem/process permissions.
