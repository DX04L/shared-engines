# Identity Engine v1 | IDENTITY-ENGINE-001
Status: candidate, initial consumer LinFamily Messenger. Not a login provider or permission registry.

Pure logical-person projection of trusted UID bindings. The host supplies verified bindings, profile data, and an ordered allowed-account policy via `CLCIdentity.create(bindings, profiles, allowedEmails)`. Inputs must originate from the host's backend/rules-verified source; self-editable profile data cannot establish identity. The module contains no real account details. A verified alias yields `person:owner`; other UIDs remain distinct. The host owns the namespace and authorization, never uses the projected key as a Firebase auth UID, and must enforce permissions independently. The engine supplies representative selection, grouped members, reads, reactions, and contact display; projection does not migrate or delete stored records.

- Runtime: browser global `CLCIdentity` / CommonJS; no dependency.
- Test: `node --test auth/identity/identity.test.cjs` (synthetic data).
- Initial LF consumer: fixed, byte-identical vendored copy at `shared/auth/identity.v1.js`. The site retains Firebase Auth, rules, binding registration, session isolation, and storage.
- New consumer review: independently verify issuer/UID bindings, role and resource ownership, revocation, error behavior, security rules, tests and release. Do not infer permissions from logical grouping or extend cross-site access automatically.
- Core AI governance: [Owner Identity](https://github.com/DX04L/core-AI/blob/main/profiles/owner/CORE.PROFILE.OWNER-IDENTITY.000034.md), [Auth](https://github.com/DX04L/core-AI/blob/main/development/guidelines/06-auth.md).

---

# People Registry v1 | IDENTITY-PEOPLE-001
Status: candidate. Single source for "which sign-in emails are the same person, and that person's role on each site" (LF, DX, YA, SR, and any later site).

| File | Role |
|---|---|
| `people.json` | **The only place to edit.** `people[].emails` (lowercase, verified Google logins) and `people[].roles.{site}`. `siteAliases` maps runtime keys such as `dx04` → `dx`. |
| `people.v1.js` | Browser global `CLCPeople` / CommonJS. `personOf`, `samePerson`, `emailsOf`, `roleOf`, `isSuperuser(email, site)`, `superusers(site)`, `verifiedEmail(user or claims)`. Its DATA block is generated. |
| `sync.mjs` | Generator and checker. Rewrites every marked list in a repo; `check` fails CI on drift. No network, no tokens. |

`CLCPeople` is separate from `CLCIdentity` above: `CLCIdentity` is the Messenger UID projection; a host can feed it `CLCPeople.emailsOf(id)` as its allowed-account policy.

## Why markers instead of a runtime fetch
Firestore/Storage rules cannot import files and cannot read another Firebase project; Workers and old pages load their own copies. So each consumer keeps its lists in place, wrapped in a marker the generator owns (written here with spaces; real markers have none):

```
/ *@identity superusers:ya* /['a@x', 'b@x']/ *@end* /
```

Kinds: `superusers:SITE`, `superusers:all` (superuser on every site), `superuser-map:dx,ya,sr` (object keyed by site), `emails:PERSON`, `people-data`.

## Change the list (e.g. add a fourth email)
1. Edit `people.json` here; `node auth/identity/sync.mjs write --repo .`; run tests; merge.
2. In each consumer repo: `node ../shared-engines/auth/identity/sync.mjs write --repo . --vendor shared/identity`. This rewrites every marker and refreshes the vendored `shared/identity/{people.v1.js,sync.mjs,identity-lock.json}`. Open one PR per repo.
3. After merge, deploy that repo's Firestore/Storage rules and Functions as usual. Pages/Workers redeploy on merge.

Consumer CI runs `node shared/identity/sync.mjs check --repo .` against the vendored copy, so a hand-edited list fails the build.

## Security rules for consumers
- Only trust verified emails (`email_verified === true` / `user.emailVerified`). Rules bootstrap checks should include `request.auth.token.email_verified == true`.
- Cross-site key is email, never Firebase `uid` (each site is a different Firebase project).
- The registry grants nothing by itself; each site enforces in its own rules and server code. Accounts not in the registry keep their existing behavior.
