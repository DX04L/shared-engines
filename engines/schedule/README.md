# Schedule Engine | 行程表引擎 v1.0.0-candidate

ID: SCHEDULE-ENGINE-001. Source: LF standalone family-plan at `DX04L/LinFamily@fe2a60e9e71401c821fffaca9a6ce2aef0211d45:temp/family-plan/index.html`.
Scope: reusable, read-only schedule sheet (date cards, person/category filter, shared pending events, summary, responsive light/dark styling, print).

## Use
1. Copy this directory at a pinned revision (build-time vendoring). Node.js 18+; no npm packages, external APIs, authentication or storage.
2. Copy `template.json` to your project's schedule source and replace the synthetic data; copy `icon.svg` next to the output HTML (or provide the project's own icon).
3. Run `node render.cjs path/to/schedule.json path/to/index.html`. Deploy the generated HTML and icon; do not hand-edit the generated HTML. It stays standalone with its original strict CSP and no runtime network dependency.

## Data contract v1
Required strings: pageTitle, title, brand, period; optional filterLabel.
- people: unique id, label, tone (green/coral/purple/gold); optional common=true makes rows visible under all filters and excludes the person from individual filter buttons.
- days: ordered array of date and weekday display labels, with events in input order.
- events: person (existing ID), time, task, kind; optional pending=true. Keep human-entered time labels; no invented time, sorting or automatic rescheduling.
- Common events stay visible when filtered, and the count reflects assigned events only, matching the original page. Text is escaped. No private content in this engine or example.
- This version is a static template, not an editor, Google Calendar clone, sync service or AI runtime. For a private schedule, the host must enforce access; noindex/CSP do not authenticate visitors.

## Acceptance and evolution
`node --test test.cjs`: metadata validation, isolated output, escaping, empty data, filter/common/count and print interaction. LF existing navigation/compact-layout tests remain applicable. Browser/real-device and deployment verification are separate gates. Future calendar features should build on the data contract via adapters; keep event persistence, calendar sync, reminders and AI calls independently replaceable. No additional service in this version.
