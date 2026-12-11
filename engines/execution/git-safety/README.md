# Git Safety Guard v1 — pilot, read-only
A deterministic local preflight, not a permission boundary. Takes independently obtained repository root, full expected base/head SHA, current feature branch and a freshly fetched remote-tracking base ref. Fails closed for dirty worktree, stale or divergent history, protected working branch, suspicious file paths, deletions or changes to test/security controls. Outputs path names and reasons, never file content. No writes or network calls.

Run from a trusted copy of the guard:
```sh
node guard.mjs /path/to/repo /expected/repo/root BASE_SHA HEAD_SHA feature/name refs/remotes/origin/main
node --test guard.test.mjs
```

The caller must independently verify remote identity, fetch freshness, authorization, expected SHA and scope. Never infer them from an untrusted PR. Review results block this pilot, with no automatic bypass. A rename is deliberately treated as deletion plus addition. No content-secret scanner, remote policy enforcement, backup verification, write wrapper or CI aggregation is implemented yet. Do not treat a PASS as permission to merge. Use platform branch rulesets, least-privilege credentials and independent required checks; assess Gitleaks for content scanning. No production wiring in this PR.
