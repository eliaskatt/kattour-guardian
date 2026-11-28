# Design-to-code, QA and concise handoff

## Translating designs

- Inspect the user-supplied mockup or existing application before coding. Identify layout behavior, type hierarchy, component boundaries and assets rather than copying absolute pixel positions blindly.
- Use the existing framework (HTML/CSS, React, Next.js, Vue, Svelte, Flutter, SwiftUI, Jetpack Compose, React Native, etc.). Do not introduce a new UI library without a compelling project need and permission.
- Build with semantic structure and responsive primitives. Use reusable tokens and components where they reduce drift.
- Ensure controls perform real actions, using state and server/data integration where the project supports it.
- For a design-only task, describe components/specs precisely and avoid claiming implementation or deployment.

## Acceptance checklist

- Component structure matches the intended visual hierarchy and respects the product's actual content.
- Navigation, forms, actions and feedback work through normal/empty/error states.
- Phone, tablet (if relevant) and desktop layouts are checked without unintended overflow.
- Keyboard, focus and accessible names work for essential flows; contrast and text zoom considered.
- Supplied brand assets are preserved; generated replacements are never presented as originals.
- Existing tests/build run and regressions are reported; visual comparisons are based on actual rendered output where available.

## Token-efficient workflow

1. Start with one succinct design direction and screen list; do not dump every pattern library.
2. Inspect only changed screens/components and related theme files.
3. Reuse earlier decisions within the same retained conversation; never assume a new session still has those facts.
4. Prefer patches, component snippets and an explicit file-change list to reprinting the entire project.
5. Run deterministic tests locally and provide only salient failures, then re-check the full scope.

## Final deliverable

For implementation: changed files, behavior, screenshots/tests actually performed, remaining issues. For a design brief: user flow, component inventory, tokens, responsive rules, accessibility and acceptance criteria. Clearly distinguish facts, recommendations and untested behaviors.
