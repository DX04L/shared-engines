# Engine consolidation — 2026-12-10
Status: candidate; repository remains private. No production changes or visibility changes.
## Ownership
Shared Engines owns reusable executable implementations after acceptance. Core AI owns development/education policies, test level contracts and private acceptance evidence. Product repos own adapters, fixtures, manifests, data and deployment. Pinky-L remains independent (engine/); reference only.
## Migration sequence
1. Testing: import identical runner and original self-test into engines/testing; preserve source-locked DX snapshot and all consumers; verify Node 22 tests and blob parity, then update Core AI/consumer source references and pin immutable release. Do not remove existing regression suites.
2. PDF: extract common local primitives into engines/pdf (hash, native text, page features, rendering); verify 300 DPI / scale 1.7 parity, then separately migrate OCR and education call sites and rerun old/new tests. No PDF viewer rewrite. License review required.
3. Execution: design only; review mature runners and queues first; no remote arbitrary shell or new service in this change.
4. Education: exam tooling already shared; curriculum/mastery scheduling, rewards and deterministic generation in LF need inventory and cross-subject parity. Keep original learning progress, storage keys, fixtures and UI. No private exams or student data.
5. Offline/OCR/Markup/Games/Arcade/Scroll: retain current paths, candidate status and acceptance gates; do not duplicate engine sources. Arcade compatibility paths remain.
## Public release gate
Audit current tree AND all reachable Git history, branches/tags, PR/issues, Actions logs/artifacts/caches/releases and license rights; inspect legacy shared/auth, shared/platform, widgets, source-lock and site adapters. Remove private info from proposed public tree; if history cannot be safely disclosed, publish a clean separate public repository with only approved code and synthetic fixtures. No secrets, internal configs, real exams, private data or private endpoints. Review permission and fork workflows. Owner changes visibility only after approval.
Public standard Actions are for legitimate CI; private caller reusable workflows still consume private quota. Public engine tests cannot replace private consumer integration/regression tests. No private data sent into public CI.

## Local evidence
Node 22.16.0 Testing Engine original 3/3 self-tests passed, Python 3.13/PyMuPDF 1.26.7 synthetic PDF parity 1/1 passed. All four Git blobs verified identical to tested files. Candidate-only additive merge is safe to consider; this does not authorize canonical switches, consumer migration or public visibility. No new Actions runs requested. Existing CI checks are not replaced.

## Step 2: shared PDF consumers
Local before/after synthetic two-page PDF and PNG input matched byte-for-byte outputs and manifests; model constructor settings, existing-output and Git-path guards verified. Node 22 original Testing self-test re-run 3/3, PDF unit 1/1. Shared OCR/education call sites only. Full existing integration CI and real models remain pending. No product or visibility changes.

## Step 3: ownership and safe extraction
Testing: six consumer blobs identical, canonical maintenance source in Shared Engines; Core AI policy and registry updated PR #9, unit/browser success. Existing Cloudflare build failure also on base; not repaired here. Education: unchanged SchoolExam selection/clock candidate + original synthetic regression with path-only adaptation, local 100 simulations/four modes passed. Do not migrate course content or storage. Offline: five pilot/release branches match shared release-branch navigation/public-reading blobs, but main still older; existing release work is separate and not force-merged here. Public release blocked by targeted audit findings and incomplete history/license review; see PUBLIC-RELEASE-AUDIT-2026-12-10.md.
