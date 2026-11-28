# Design systems, component libraries and tokens

## Foundation tokens

Use semantic tokens rather than one-off styling. A minimal starter taxonomy:

- Colors: `color.canvas`, `color.surface`, `color.text`, `color.textMuted`, `color.action`, `color.danger`, `color.focus` and semantic states, each with light/dark variants when used.
- Typography: font family stacks, text sizes and line heights for page title, section title, body, label, caption.
- Layout: spacing scale, page max-width, gutter, breakpoints (only where the content requires them), container and grid rules.
- Shape: radii, border width, elevation and motion duration/easing tokens.

Keep token names stable and separate semantic purpose from raw hex values. In code, use CSS custom properties / theme objects / platform theme systems native to the existing stack.

## Component contracts

For every high-value component define:

1. Purpose, content model, and accessibility role.
2. Variants (`primary`, `secondary`, `danger`, etc.) with contrast-aware states.
3. States (`default`, `hover` where relevant, `focus-visible`, `active`, `disabled`, `loading`, `error`, `success`).
4. Sizes and density rules with responsive behavior and text wrapping.
5. Keyboard/touch behavior and announcements for status changes.
6. Tests and sample realistic content, including unusually long labels.

Start from foundational primitives (button, input, select, dialog, card, menu, table/list) and compose feature-specific modules. Avoid inventing a giant component framework before the app needs it.

## Consistency vs flexibility

Keep spacing, type, colors and accessibility behavior consistent, while allowing different information density for marketing pages, application dashboards and mobile screens. A design system should not force all screens to look identical.

## Deliverable

A token table, component inventory, variant/state matrix, example usage in the existing framework, and acceptance tests. If the user supplies a current system or Figma library, reconcile with that system before proposing changes.
