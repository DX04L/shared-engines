# Offline Engine — candidate (2026-12-09)

Purpose: shared read-only offline viewing, not a new database or authentication system. No runtime calls to this private repository. Vendor a pinned revision into each site and retain its existing Service Worker registration, scope, push and auth. Source baseline is identical in LF and DX (blob `76c4df617f0bf44a05d3099359312c54ef5e6588`).

## Files
- `offline-navigation.v1.js`: verbatim baseline; contains legacy LF/DX URL assumptions.
- `offline-navigation.v2.js`: opt-in public reading plus existing fallback; legacy navigation defaults retained, configurable origins; NOT production-approved.
- `public-reading.v1.js`: exact public URL allowlist; uses network-first, no credentials, explicit response opt-in, scope-specific version cache, seven-day expiry, timestamp, never cache 403/404/redirects/private responses.
- `public-reading.test.cjs`: node --test engines/offline/public-reading.test.cjs (Node 22, no package dependency). Local unit tests 5/5 pass, exact source blob 082bb8557c45d6c362a42ce0debe9ec396909771, test blob 87b4be5856e6ec4285cf0632839e69064edb1147. Browser fixture could not run: Chromium blocked localhost (ERR_BLOCKED_BY_ADMINISTRATOR). Integration and devices NOT tested.

## Integration contract
Load public-reading.v1.js then offline-navigation.v2.js within existing SW; preserve other imports/listeners. Add publicReading: [{path:'public/example.html',kind:'page'},{path:'public/example.css',kind:'asset'}] to installOfflineNavigation configuration; bump SW version. Exact URLs only, including query strings. Server must return X-CLC-Offline-Public: 1 and Cache-Control: public for specifically audited public static files; do not add broad headers or include authenticated documents. Assets must be explicitly listed. First successful SW-controlled visit populates cache. No offline guarantee before visit, after eviction, or after expiry. Public reading has defaults of 64 entries and seven days; adjustable policy only after review. Existing LF auth-based offline desktop behavior is unchanged and requires separate audit. No global persistent Firestore switch or private data cache. If a resource could become private, it must not be opted in because revocation cannot be observed offline.

## Standards and decision
- https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API — registration, scope, lifecycle
- https://web.dev/learn/pwa/caching/ — explicit cache strategy
- https://web.dev/learn/pwa/workbox/ — mature Workbox alternative; revisit if route complexity grows; existing SW + native API avoids new build dependency.
- https://web.dev/learn/pwa/offline-data/ — quotas and storage
- https://firebase.google.com/docs/firestore/manage-data/enable-offline — trusted device and SDK persistence, separate private-app policy.

## Acceptance gates
1. LF isolated public static fixture, actual site preview + Playwright; check worker scope, deep link, public page and dependencies, cache miss, 403/404, slow network, update, no cross-site leakage, storage failures.
2. LF → DX → SR → YA, compare each active migration branch and mounted/standalone URLs. Never let parent SW claim child route. No changes to login, Firebase rules, URL routing, push.
3. Private reading adapters only after each app classifies content and specifies trusted device, user separation, logout purge and revocation limitations. Separate offline edit/sync phase; no custom universal write queue.
4. Actual Android Chrome/Brave PWA and iOS Safari tests. Only then promote version and switch production; preserve rollback to v1.

## Offline library (candidate)
The generic fallback lists only fresh, explicitly approved public HTML cached in the current Service Worker scope. It does not display arbitrary cache keys, tokens, or private documents. Labels are configuration; escaped before HTML rendering. Existing LF offline desktop remains unchanged. Public cache cleanup in the pilot guide removes only entries marked X-CLC-Offline-Public, not auth scripts or other apps' caches. Browser and deployment acceptance remain required.

## Explicit text snapshots and launcher policy (integration candidate)
`text-snapshots.v1.js` is a small shared browser storage adapter for explicitly selected public text only (scope/collection isolated, 7 days, 40 entries, 800 KB, no auth/extra fields). Never use for private data. An app must verify public access without credentials before storing and offer deletion; no automatic bulk download. Offline cannot observe revocation. `offline-desktop-policy.v1.js` is the existing LF UID/24h launcher-metadata policy extracted verbatim; not a general private document cache. Real HTTPS four-scope offline and native site verification passed in LF CI 48261359409 before this revision. New text adapter and integration require their own tests.

## Deployment evidence (2026-12-09 evening)
All four platform consumer core blobs match the same source revision. [LF actual HTTPS acceptance](https://github.com/DX04L/LinFamily/actions/runs/48263996363) passed physical network cut for four nested scopes and native origins, plus YA credentialless public hymn text snapshot and deletion. [Independent Hymn System pilot](https://github.com/DX04L/hymn-system/pull/34) vendors the identical runtime modules and uses the existing Firebase; [CI 48314476783](https://github.com/DX04L/hymn-system/actions/runs/48314476783) passed its previous unit suite, explicit build allowlist, browser adapter, actual deployed HTTPS offline reading/removal, and private canary rejection. Do not promote production until mounted independent Hymn retest, concurrent migration reconciliation and signed-in real-device acceptance. YA pilot is a migration predecessor, not another authoritative song store. Shared text snapshots are local to origin/scope, not synced across domains. Private app data still requires explicit app-level authorization and device policy.

## Public raster-page snapshots (A4 candidate)
`page-snapshots.v1.js` adds an IndexedDB store for explicitly selected public JPEG pages; exact origin + scope + collection, projected id/title/time/pages only, seven days, 15 items, max 20 pages/item, 3 MiB/page, 10 MiB/item and 40 MiB/collection. Atomic read/write transactions; rejects non-JPEG, over-capacity and invalid records; separate per-collection deletion. This is not an arbitrary file cache or private data store. Consumers must verify public authorization and the current canonical content before rasterizing, render via their existing formatter, and fail closed on mismatch. The Hymn adapter uses existing A4 renderer + html2pdf canvas validator and verifies SHA-256 of the original source via anonymous public API, refuses drafts/shift/edit session and does not write back. [Hymn real renderer browser fixture and existing regressions](https://github.com/DX04L/hymn-system/actions/runs/48324940587) passed root and mounted fixture. Deployment raster decode tests are separate. [LF actual mounted public chord text](https://github.com/DX04L/LinFamily/actions/runs/48323302736) and [Hymn standalone public chord text](https://github.com/DX04L/hymn-system/actions/runs/48323172179) passed. No promise of instant remote revocation offline, no cross-origin synchronization, and no promotion before release gates. PPT, other Apps, authorized private reads and device acceptance are still open.
