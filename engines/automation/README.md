# Automation Engine — AUTO-ENGINE-001
v0.1 candidate | 2026-12-14

Shared task orchestration, separate from Execution Engine (environment selection, policy and resource limits). No UI or remote command service; no secrets, cloud account, scheduler or live deployment in this repository. Use managed schedulers and existing container/CLI runners rather than inventing a scheduler. Task-specific logic stays in its owning app.

## Contract
- Trusted build-time ordered steps: (id, argv, environment, timeout_seconds, required). No shell, no user-supplied commands.
- Required step failure returns nonzero; optional failures remain explicit in structured logs. Steps still execute after a failure to support prefetch/repair.
- Host adapter owns identity, secrets, scheduling, distributed lease, maximum runtime, budget and data verification. Logs intentionally exclude raw subprocess output to avoid credential leakage; richer redacted diagnostics are a later milestone.
- Cloud Run Jobs first; future local runner can use the same Python contract. No automatic paid overflow or runtime GitHub downloads.
- QT pilot: daily Taiwan date, retry incomplete content, optional tomorrow YouTube prefetch, existing seven-published-entry retention. Do not activate competing production schedules. Verify real writes and manual repair before retiring GitHub Actions.
- Second Brain registry/UI and notifications deferred; status is candidate, not a deployed service.

## Tests
Python 3.11+ standard library: `cd engines/automation && python -m unittest -v test_runner`. Cloud permissions, live scheduling, Firebase and real source retrieval are separate acceptance gates.
