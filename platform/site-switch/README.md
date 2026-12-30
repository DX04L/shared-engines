# Site Switch Engine | SITE-SWITCH-001

**Version:** 1.0.0-candidate • **Status:** candidate; production consumers require regression, preview and device acceptance.

## Purpose
Keep independent site documents alive inside one browser shell. Mobile/touch scroll-snap and desktop edge buttons/keyboard share one navigation selector. A warm switch changes CSS order and visibility only: no new iframe, no location assignment, no compulsory cover/Loading. Cold load, explicit refresh and real session loss remain legitimate.

## Source and API
Canonical source: `shared/site-switch/site-switch.v1.js`. Based on DX retained-track logic at `ce5adb7733d9f698d3e839073903eb83675080db` and LF outer shell at `d69297b7818a15bec40329bbbc1c8d08e4ad9c86`.
- `create({track, sites, makeFrame})`: creates one slot per site (minimum 3 distinct IDs); `ensure(index)` creates a frame once, `frame(index)` returns it, `layout(index,onVisible)` reorders using CSS and recenters, `adjacent` and `missingNeighbors` support preloading.
- `navigation({track,lifecycle,current,canNavigate,select})`: native touch scroll, resize and desktop requests converge on one guarded selector. `request(-1|1)` moves to previous/next; honor reduced motion.
- `desktop({document,canSelect,request,label})`: edge-reveal buttons exactly at vertical viewport center; keyboard respects edit fields and modifiers; `watch(document,isActive)` connects same-origin child input without own navigation.
- Shell CSS: full viewport flex, horizontal scroll-snap, one 100vw slot per site; preserve frame DOM identity (do not remove, reparent or rewrite src on a warm switch).
- Host adapters own identity, permissions, route, site-specific covers and background data; engine never grants access or stores credentials. Background visibility events can pause media and resume on foreground.

## Integration / release
DX supplies auth/entry/role, home and subpage policy, proxy paths, explicit refresh, cover and background visibility. LF mounts the same DX track on both desktop and mobile. Independently opened YA/SR remain isolated; no cross-station track without eligible entry and Superuser confirmation. Header intentional home navigation remains distinct from warm page-preserving sliding. Existing fallback code may remain only for old clients and must not be the primary navigation on any device.

Consumers use **build-time vendoring from an immutable Git commit and exact blob SHA**; no runtime private GitHub fetch and no site-local fork of the lifecycle/input logic.

## Regression
- `node --test shared/site-switch/site-switch.test.cjs` (5 unit/contract tests).
- `node shared/site-switch/site-switch.browser.cjs` with Playwright 1.48.2: real iframe identity, load counts and form state across 30 rotations.
- Consumer gates: DX/LF cold boot, ten warm rotations with no extra document loads, mobile touch + desktop arrows/keyboard, centered handles, direct DX/LF authorized entry, independent YA/SR denied, subpage/input/modal/drag guards, reload current only, SSO pending/expiry/logout, media pause/resume, sleep/Welcome, deep-link recovery, LF nested shell, proxy asset/version parity.
- Local unit tests: 5 pass. Existing DX authorization tests: 9 pass pre-integration. Local browser runner could not launch in restricted host; actual preview/device acceptance still required before consumer main release.

## Consumer rollout (2026-12-30)
- Source pin `7b745a0fbfe6497407e4e2f8f6ec3a83763c2475` / blob `ecf07b5ea5dbb95e8de36c1f7291b65651bdafa3`; Shared Engines PR #54 merged.
- DX/YA/SR: [DX PR #179](https://github.com/CLC-Darren/clc-dx04/pull/179), deployed main `f02c30696242a2265a409fcdc7b74656fee38cef`; exact vendor blob verified. Real DX adapter browser test [run 52697499136](https://github.com/CLC-Darren/clc-dx04/actions/runs/52697499136) passed mobile and desktop, 30 warm rotations each with zero additional document requests and retained form values. All PR checks passed after retrying one pre-existing scroll-chain test.
- LF: [LF PR #368](https://github.com/DX04L/LinFamily/pull/368), deployed main `0dc2d4ec8d383a993631e10867268e2704c7166f`; LF uses the same DX engine through its mounted route. Consumer CI and Cloudflare preview/deployment succeeded.
- Owner accepted deferring authenticated Superuser device verification until production rollout. No claim of actual authenticated acceptance yet; candidate status retained until that test passes.
