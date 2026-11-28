# Mobile app design (iOS and Android)

## Native expectations

Respect the chosen platform's current navigation, safe areas, system text sizing, gestures, back behavior, permission prompts and accessibility services. When building cross-platform UIs, share the design system while respecting native conventions rather than forcing identical interaction patterns.

## Screen architecture

- Identify the app's primary 3–5 destinations and whether tabs, stack navigation or an alternative structure fits the user journey.
- Define onboarding only when it creates immediate user value; allow exploration before account creation when feasible.
- Avoid modal-over-modal stacks; support predictable back navigation, unsaved-change warnings and restoration after interruption.
- Keep primary thumb actions comfortably reachable where appropriate, without sacrificing discoverability or screen-reader navigation.

## Components and states

- Use platform-appropriate headers, tab/navigation bars, bottom sheets, form controls, switches, pickers and lists.
- Account for device cutouts, on-screen keyboard, system bars, dynamic type/text scaling, dark appearance and landscape when supported.
- Define disabled, loading, empty, offline, retry, permission-denied and server-error states.
- Handle notifications and permission prompts with timing, rationale and opt-out; do not use deceptive permission-gating.

## Responsive vs adaptive

Consider small phones, larger phones and tablet layouts. Adapt information density and navigation mode rather than stretching one phone column across a tablet. Respect min touch target guidance for the chosen platform and validate with actual touch and keyboard accessibility tools.

## Handoff

Deliver screen list, navigation graph, reusable components, platform deltas, accessible names, text-size behavior, motion/reduced-motion decisions, states and realistic sample copy. For code requests, use the existing native or cross-platform stack; do not silently swap technologies.
