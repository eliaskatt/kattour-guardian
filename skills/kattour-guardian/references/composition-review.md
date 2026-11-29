# Design composition and visual craft review

Use this guide when the task is to build, redesign, or critique a **website, web application, or mobile-app interface**. It is a *judgment framework*, not a machine-learned aesthetic classifier or invented score.

## Review the real design, not an imaginary screenshot

1. Identify the product, audience, platform, desired mood, brand constraints, and primary user action.
2. Look at an authorized screenshot or rendered preview when provided. If unavailable, **do not claim to see the screen**; request visual evidence or work from the actual source components and mark aesthetic aspects unverified.
3. Evaluate the screen with a concise, evidence-based matrix:
   - **Hierarchy:** Is the primary action prominent? Do headings, captions and secondary controls have a legible ranking?
   - **Composition:** Does alignment, negative space and content density help comprehension? Watch visually unbalanced columns and awkward edge collisions.
   - **Typography:** Are typefaces, scale, line length, line height, and weights intentional and consistent? Check long-form readability.
   - **Color and surfaces:** Do brand colors have clear roles and semantic states, including accessible contrast and dark/light themes?
   - **Imagery and icons:** Are assets authentic, proportional, consistently styled, and actually useful to the task?
   - **Interactions:** Are hover, focus, loading, empty, error, disabled, pressed and success states complete? Does keyboard navigation work?
   - **Responsive craft:** Does the composition reflow gracefully between desktop and mobile, including unusual content lengths and zoom?
   - **Platform fit:** Respect native mobile conventions; do not blindly transpose desktop layouts to phones.
4. Identify at most **five** impactful improvements, with *evidence* and the smallest feasible component-level change. Separate observed problems from visual preferences.
5. Implement in the actual stack only when authorized; capture comparable before/after evidence and verify navigation, readability, responsiveness and accessible input.

## Optional local browser diagnostics

When running a permitted localhost browser, `browser_audit.py` includes bounded signals for **significant overlapping interactive controls** and **potentially clipped visible text**, plus contrast, viewport overflow, missing labels and metadata. These are review leads, **not objective judgments of aesthetics**. Deliberate overlapping interface layers and truncation can be valid. The diagnostic output contains **only known rule IDs and numeric sample counts**, not page copy, selectors, CSS declarations or screenshots.

For baseline-versus-candidate design changes, use the bundled `design_audit.py` and its fix brief; compare equivalent test data, fonts, browser version and viewports. Do not treat every changed pixel as a defect. Do not upload screenshots or private user data without permission.

## Claude usage

In Claude Code, with a local project and permitted browser tools, request *design -> implement -> render -> review -> repair -> retest*. Claude.ai custom Skill uploads contain Markdown guidance only; they cannot connect to your website or execute scripts by themselves. With a user-provided screenshot, Claude may critique what is actually visible; without one, aesthetic assessments are hypotheses.

**Final handoff:** design intent, concrete changes, what was verified, risks and items needing real user testing. Avoid generic gradients, one-size-fits-all dashboard compositions, and claims of universal design excellence.
