# Platform Core

Private, reusable source library. No public website, Cloudflare project, Firebase project or runtime dependency on this repository.

## Migration baseline
Source: CLC-Darren/clc-dx04@bd732fb1f64b45c9faef3286914f83d9ce2bad40. This initial extraction copies original components without rewriting them. Production remains unchanged. Baseline is a candidate, not a fully accepted release.

## Design rules
- Existing features first; copy before remove; no data migration or permission broadening.
- Build-time vendoring at an explicit immutable Git revision, never runtime fetch from a private repository.
- Site adapters own identity, URL prefixes, branding, persistence, API endpoints and secrets.
- Legacy names and embedded site assumptions in imported components are not yet generalized. Audit dependencies before declaring a component portable.
- LF is the upper-level entry: LF /dx/, /dx/ya/, /dx/sr/. DX independent /, /ya/, /sr/. YA and SR retain independent origins. Legacy DX /lf/ remains compatible until verified migration.
- No production changes until regression, preview, and real-device acceptance. Separate branches for Hymn System migration; reconcile latest main before integration.

## Layout
- shared/: original browser modules, retained paths for compatibility.
- testing-engine/: original runner and baseline configuration; suite references require adaptation before use in this library.
- migration/source-lock.json: provenance and exact Git blob IDs for imported files.

Authentication, routing, platform publication, upload, widgets and service integrations remain in their current production repositories pending dependency review. Do not remove original files.
