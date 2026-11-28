# Visual direction and design craftsmanship

## Build a visual thesis, not a random style

Identify product category, audience, tone, expected information density and recognizable brand cues. Express one visual direction in a few specifics, such as: editorial typography plus warm neutrals for a publishing site; crisp controls and tabular data for a financial console; tactile colors and welcoming photography for food ordering. Do not automatically choose neon gradients, glassmorphism or oversized empty cards.

## Systematic visual language

- **Type:** choose a small set of roles: display (when appropriate), page title, section title, body, label and caption. Use sizes with clear hierarchy, comfortable line-height, limited weights and readable measure. System fonts are fine; external fonts need permission and resilient fallbacks.
- **Spacing:** adopt a consistent scale (e.g. 4, 8, 12, 16, 24, 32, 48, 64 CSS px), then use optical adjustments sparingly. Align elements to an intentional grid and keep related groups visually connected.
- **Color:** define semantic roles (canvas, surface, elevated surface, primary text, muted text, link, accent, success, warning, danger, border, focus). Verify contrast on real backgrounds; do not assume one numeric palette works in light and dark modes.
- **Shape:** choose radii, border weights, shadow and elevation rules per component class. Shadows should clarify hierarchy rather than decorate every rectangle.
- **Images/icons:** use genuinely relevant media and a consistent icon family. Never fake a product image, logo, or screenshot as if supplied by the user. Respect asset licenses and brand constraints.
- **Motion:** use short, purposeful transitions for orientation and feedback. Respect reduced-motion preferences and do not animate layout without clear benefit.
- **Density:** fit data-rich desktop tasks into scannable layouts. On mobile, prioritize the core job and move less-used controls into predictable secondary surfaces.

## Visual QA questions

1. What is the user's eye drawn to first, and is that the intended task?
2. Could any card, gradient, decorative icon or hero paragraph be removed without harming comprehension?
3. Do typography, spacing and color convey the same hierarchy across screens?
4. Does the interface still look credible with long names, real errors, empty states and dark mode?
5. Is the result distinguishable from a generic template for this product category?

## Output

Provide a short design thesis, token decisions, key screen hierarchy and only the component details needed for implementation. Do not invent user testing or pretend an aesthetic judgment is an objective score.
