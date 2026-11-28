# Website experience patterns

## Informational and marketing sites

- Distinguish discoverability from conversion: visitor intent, information order, trust signals, pricing clarity and useful primary CTA.
- Map first-screen promise, proof, benefits, objections, FAQ and footer to the actual product. Avoid filler copy, fake testimonials, fabricated ratings and decorative metrics.
- Use meaningful SEO headings, page titles, meta descriptions when applicable, navigation semantics, canonical information architecture and clear calls to action.
- Mobile content should lead with the value and action, not an oversized hero that pushes all substance below the fold.

## Ecommerce and food ordering

- Support real catalog browsing: readable titles, photos/alternatives, price and variant visibility, unavailable states, filters, cart review and checkout.
- Prevent surprises: show delivery fees, minimum order, VAT/taxes where applicable, location restrictions, pickup/delivery selection and order status when the product requires them.
- Design critical controls for keyboard and touch, including selection groups, quantity adjustments, addresses, errors and payment failures.
- Do not use manufactured urgency, hidden extras or misleading scarcity.

## Responsive implementation

- Start from content requirements, not arbitrary device labels. Check compact mobile (~320–390 CSS px), medium widths and wide desktop (~1280–1440 CSS px); treat these as test samples, not universal breakpoints.
- Use fluid layout, minmax() grids, intrinsic sizing, text wrapping and image aspect-ratio handling. Avoid fixed-width card overflow.
- Verify long translated copy, increased text zoom, sticky headers, menus, forms, images and content shifts.
- Prefer optimized assets and lazy-loading where appropriate; measure actual Core Web Vitals rather than inventing performance numbers.

## QA

Validate that a new visitor can answer: what is this, is it for me, what does it cost, and what should I do next? On transactional websites, attempt a complete task through validation, error recovery and confirmation in a safe test environment.
