# Design critique, accessibility and visual verification

## Review evidence

When available, inspect current screenshots or run the authorized app. Separate what is **observed** from what is a **design hypothesis**. Do not claim to have tested a viewport, device or screen reader unless actually tested.

## Prioritized scorecard (descriptive, not invented percentages)

- **Task clarity:** can a first-time user identify the main action and complete the primary flow?
- **Information architecture:** grouping, navigation, labels, progressive disclosure and back behavior.
- **Visual hierarchy:** type contrast, whitespace, density, alignment, consistency, meaningful visual emphasis.
- **Interaction quality:** all control states, touch feedback, loading, validation, success, errors and recovery.
- **Responsiveness:** check narrow phones, desktop, long strings, translated text, zoom and orientation where relevant.
- **Accessibility:** semantic controls, labeled fields, visible focus, logical tab order, contrast, readable type, non-color status, alt decisions, reduced motion and screen-reader semantics.
- **Performance:** measure layout shift, loading and responsiveness if instrumentation is available; report unavailable metrics explicitly.

## Standards and checks

Use WCAG 2.2 AA as an appropriate design target, not as automatic certification. Typical text contrast guidance: 4.5:1 normal text and 3:1 large text; account for state and non-text indicators under applicable criteria. Keyboard and focus behavior need manual verification. Static HTML rules cannot validate a JS-rendered app comprehensively.

For supported web projects, prefer available Playwright/axe-core or browser devtools when authorized. Take mobile and desktop screenshots and inspect real changes; treat visual pixel diffs as change detection, not a quality grade. Never upload screenshots that may contain private content without consent.

## Finding format

`[Priority] Screen / evidence / user impact / concrete fix / how to verify / confidence`.

Example: `[High] Checkout form: shipping errors are shown only as a red border. Add inline text and connect it to the input with aria-describedby; verify a keyboard-only failed submission.`

Prioritize navigation blockers and usability failures before aesthetics. When the task is redesign, identify precisely what must remain unchanged.
