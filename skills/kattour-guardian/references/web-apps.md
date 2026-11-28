# Web applications, dashboards and SaaS

## Product workflow first

For an authenticated app, prioritize the user's repeated job: create, find, modify, review, approve or export a record. Define navigation for frequent paths, account/workspace switching if needed, breadcrumbs when depth merits them and actionable empty states.

## Data-rich screens

- Tables: readable headers, predictable sorting/filtering, useful grouping, sticky behavior only when warranted, loading/empty/error states, dense but accessible rows and bulk actions with confirmation.
- Search and filters: visible current criteria, clear reset, URL persistence when appropriate, keyboard access and informative no-results state.
- Forms: explicit labels, grouped fields, inline validation, helpful constraints, server failure handling, preserved input and safe success navigation.
- Modals/drawers: choose based on task complexity; use dialogs for bounded decisions, full routes for deep workflows; implement focus trapping/restoration correctly when using a modal.
- Notifications: communicate actionable results, distinguish transient toast from persistent issue, and never assume color alone communicates urgency.

## Role/state boundaries

Treat access-controlled information and server-side authorization as real requirements, not visual disabled states. Define what viewer, editor, admin and unauthenticated users see. Do not expose private information in UI previews, browser screenshots or client storage.

## Interaction contract

For each major feature, specify state transitions: initial, loading, populated, filtering, empty, partial success, error, offline/timeout, permission denied and completion. Include retry or recovery paths. Build actual interactions rather than nonfunctional dashboard chrome.

## Quality checks

Can users complete the high-frequency task quickly and without hidden controls? Do keyboard and screen-reader users receive the same information? Are state, URLs, pagination and long data sets predictable? Does mobile preserve the crucial job without forcing desktop density into narrow widths?
