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

## Static application shell (candidate)
`static-app-shell.v1.js` is a separate dedicated child-scope service worker for local-file applications. Build supplies exact relative asset paths and SHA-256 content digests. Install verifies all bytes with omitted credentials before accepting the new version; no skipWaiting, no dynamic runtime caching, no local document/API access. Cache names include the exact scope; activation removes only old versions of that scope. An explicitly public static app shell is the only supported input, never personal content. Real consumer build, scoped parent-worker coexistence, cold-start and device acceptance required. Generic fixture only; no private consumer code stored here.

Canonical index fetch uses the scope directory URL rather than requesting index.html, to accommodate static-host redirects without following redirects. The browser fixture simulates this canonical redirect.
