# Automation Engine — AUTO-ENGINE-001
v0.1 candidate | 2026-12-14

Shared task orchestration, separate from Execution Engine (environment selection, policy and resource limits). No UI or remote command service; no secrets, cloud account, scheduler or live deployment in this repository. Use managed schedulers and existing container/CLI runners rather than inventing a scheduler. Task-specific logic stays in its owning app.

## Contract
- Trusted build-time ordered steps: (id, argv, environment, timeout_seconds, required). No shell, no user-supplied commands.
- Required step failure returns nonzero; optional failures remain explicit in structured logs. Steps still execute after a failure to support prefetch/repair.
- Host adapter owns identity, secrets, scheduling, distributed lease, maximum runtime, budget and data verification. Logs intentionally exclude raw subprocess output to avoid credential leakage; richer redacted diagnostics are a later milestone.
- Local-first: use existing always-on Windows host and native Task Scheduler first. Cloud Run Jobs remains an optional fallback, not a prerequisite. No automatic paid overflow or runtime GitHub downloads.
- QT pilot: daily Taiwan date, retry incomplete content, optional tomorrow YouTube prefetch, existing seven-published-entry retention. Do not activate competing production schedules. Verify real writes and manual repair before retiring GitHub Actions.
- Second Brain registry/UI and notifications deferred; status is candidate, not a deployed service.

## Infrastructure roadmap — Local-first (2026-12-14)
Canonical roadmap lives here, not Ideas Incubator. Infrastructure ownership: Automation Engine orchestrates trusted jobs; Execution Engine owns runtime selection/capabilities; app adapters own business logic and credentials. Prefer the user's existing always-on PC for low-frequency jobs. GitHub is source control only at runtime.

### Phase 1 — restore QT first (small integration)
1. Fix cross-week navigation and retain the latest seven published entries even if today is missing.
2. Reuse existing QT Python, Firebase and Gemini; build-time pin the shared runner. Windows Task Scheduler runs as the signed-in user (locked screen is fine, signed out is not); first daily attempt at 01:07 Taipei, hourly checks if unsuccessful, catch up after missed trigger/logon. Successful day is marked locally; subsequent checks do no work. Manual repair bypasses the local marker but retains server-side idempotency.
3. Store credentials outside repositories and web roots, using user-scoped Windows DPAPI for local secrets or existing authorized ADC. No browser, ChatGPT, cloud compute or GitHub Actions at runtime. Do not enable cloud billing.
4. Manually verify real today's Scripture, adult/child content and Firebase, then enable native schedule and retire GitHub schedule; never run two uncoordinated writers. Keep rollback and local sanitized logs. Existing web retry remains legacy until a separately authenticated request path exists.
5. Verify an actual scheduled run with the Windows host locked, missed-run recovery and LF/DX. Until then label as candidate.

### Later (not needed for initial recovery)
Reusable installer/task registry, health/last-success reporting, remote authorized trigger, Second Brain Automation Center, multi-host lease/recovery, cloud fallback if local availability is inadequate. No automatic remote shell, no automatic cloud charges. Preserve the existing Execution Engine boundary.
  
## Tests
Python 3.11+ standard library: `cd engines/automation && python -m unittest -v test_runner`. Cloud permissions, live scheduling, Firebase and real source retrieval are separate acceptance gates.
