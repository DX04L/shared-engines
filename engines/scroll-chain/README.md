# Scroll Chaining Engine v2.0.0
Status: candidate until consumer CI, production deployment and physical-device acceptance.
Source: CLC-Darren/clc-dx04@72836d0255ec34f46e298b6921ac398233458d52 (v1); v2 source revision eac00218bfd18195b14701550affd2c1084c7fb5, blob 743c9956190c97cd947e6e5ed33258f1b952011f.
## 2026-12-09 regression
v1 only supplied wheel fallback and tested desktop fixtures; touch relied on native chaining, which can latch to the inner scroller. LF/DX main still referenced v1; later Quick Drop commits did not overwrite it. Exact physical-device cause not independently reproduced.
## Contract
Browser DOM only, no network, identity, persistence or layout changes. Install with ClcScrollChain.install({roots, surfaces?}) or a script data-scroll-chain-roots attribute. Default surfaces: .todo-scroll,.widget-content,[data-scroll-chain="on"]. Host roots are configurable, not hardcoded. Only scoped vertical gestures; distribute remaining delta to nearest eligible ancestors. Native wheel within a scroller; explicit same-gesture touch handoff; touch on participating surfaces is manually scrolled (native inertia not implemented). At full-chain edge allow native refresh when gesture begins there. Preserve horizontal/multi-touch, form inputs, modal isolation, explicit opt-outs, active drag, and handles. No global overscroll changes.
## Integration
Vendor identical source at immutable revision into each site; use local script URL and explicit site root selectors. Keep v1 for rollback; do not point browser at private repo. Record revision in each site. New cards opt in via data-scroll-chain="on"; modal and isolated surfaces opt out.
## Tests
Local Chromium touch-event fixture verified 12 checks (DX document and LF overflow section: middle, bottom, top, crossing both directions, empty). Browser CI suite scroll-chain.test.cjs covers four roots, touch and wheel, exclusions. Real device, drag/drop, swipe navigation, refresh and deployment must still be verified; do not claim production acceptance from fixtures alone.
## Rollback
Restore only index script reference to v1, leave other commits and user data untouched. Keep candidate versions independent; do not force-push or revert unrelated changes.
