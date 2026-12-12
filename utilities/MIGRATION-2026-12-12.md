# Utilities classification and migration gates — 2026-12-12

User approved classification and safe migration. Existing deployed behavior must survive; do not change UI, URLs, data or permissions during relocation. Shared Engines is public; do not publish private code, photos, messages, credentials or account data. Copy first, compare pinned source hashes, run original and new tests, preview consumer with same contract, then switch maintenance authority; retain rollback revision and old public asset paths.

| Tool | State | Gate |
| --- | --- | --- |
| Font Studio | dedicated candidate PR #14 | independent development; no Firebase; do not duplicate |
| Quick Drop / Files & Notes | staged frontend candidate, not canonical yet | LF/DX authenticated and isolated browser/backend parity, stable paths; host owns Worker and data |
| Short URL / 94s | external utility, existing private repo and deploy unchanged | preserve existing service URL, API/auth, installed browser extension identity/storage, zip/download, redirects and data; do not publish private code; actual extension installed-device smoke test before any switch |
| LINE Reader | local-only experimental external utility; no repo source migration yet | recover latest standalone source package and audit; keep local storage and Windows/LINE dependencies; no private messages copied; test Windows LINE version, search/filter/export/resume |
| Quick Reader | planned utility; existing Ideas Incubator requirements remain source | no shipped code migration verified; reference requirements, no duplicate implementations |
| YouTube music player | planned utility candidate | verify existing requirements/code before migration; do not migrate unrelated players |

Components: Header, widget shell, toolbar, dialogs, search, upload UI, install; Platform: launcher/navigation/favorites/desktop; Engines: OCR, PDF, Markup, Offline, Testing etc. Utilities = user-operable task-focused tools. Pure helpers remain at original locations until actual references audited; future helpers category allowed, no path rename yet. Host adapters continue owning data, auth, routing and deployment. No change to production consumers in this branch.

94s protection: no changes to repo, build, deployed URL, extension package, local storage, KV or secrets. Original files checked in existing repository, no claims of live Extension testing. LINE Reader source package not verified in runtime, so not copied. These remain migration blockers, not completed moves.
