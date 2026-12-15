# Identity Engine v1 | IDENTITY-ENGINE-001
Status: candidate, initial consumer LinFamily Messenger. Not a login provider or permission registry.

Pure logical-person projection of trusted UID bindings. The host supplies verified bindings, profile data, and an ordered allowed-account policy via `CLCIdentity.create(bindings, profiles, allowedEmails)`. Inputs must originate from the host's backend/rules-verified source; self-editable profile data cannot establish identity. The module contains no real account details. A verified alias yields `person:owner`; other UIDs remain distinct. The host owns the namespace and authorization, never uses the projected key as a Firebase auth UID, and must enforce permissions independently. The engine supplies representative selection, grouped members, reads, reactions, and contact display; projection does not migrate or delete stored records.

- Runtime: browser global `CLCIdentity` / CommonJS; no dependency.
- Test: `node --test auth/identity/identity.test.cjs` (synthetic data).
- Initial LF consumer: fixed, byte-identical vendored copy at `shared/auth/identity.v1.js`. The site retains Firebase Auth, rules, binding registration, session isolation, and storage.
- New consumer review: independently verify issuer/UID bindings, role and resource ownership, revocation, error behavior, security rules, tests and release. Do not infer permissions from logical grouping or extend cross-site access automatically.
- Core AI governance: [Owner Identity](https://github.com/DX04L/core-AI/blob/main/identity/README.md), [Auth](https://github.com/DX04L/core-AI/blob/main/dev-guidelines/06-auth.md).
