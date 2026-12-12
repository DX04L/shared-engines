# Quick Drop / Files & Notes — shared utility candidate

Canonical production remains CLC-Darren/clc-dx04 at /shared/widgets/quick-drop/ and services/quick-drop/. Source snapshot: CLC-Darren/clc-dx04@8645f12e04ebbe0e7e2cc4399fcde39635611c64. Frontend JS and icons v1/v2 match source Git blobs. Browser fixture copied with only file paths adapted to this repo and existing components/dialog/confirm.v1.js (same source blob). No production endpoints, R2, Firebase rules, data, roles, deployment or host references changed. Do not publish this candidate directly: source JS has legacy relative confirm path and production artwork URL; serving adapter must preserve both until tested.

Before consumer switch: source and candidate fixture runs, verify LF/DX layouts, Notes/Photo widgets, file upload/download, thumbnails, Keep/expiry, permissions/logout, backend auth/quota suite, live authenticated smoke test (no destructive actions on real data), real mobile PWA keyboard, R2 lifecycle. Keep old paths available. Worker remains in current host; no duplicate running service. No data or secrets copied.

Run isolated browser fixture with Node 22, Playwright 1.51.1, Chromium installed: node utilities/quick-drop/quick-drop.browser.cjs. This tests mock API only; not live auth or storage.
