# Security

## Threat model (summary)

| Asset | Threat | Control |
|---|---|---|
| Stock and procurement records | Unauthorised changes | RBAC on every write endpoint; audit log |
| Stock accuracy | Overissue through race conditions | Row lock on balance; `CHECK (quantity_on_hand >= 0)` |
| User accounts | Credential guessing, account enumeration | bcrypt (cost 12); constant-time verification for unknown emails; identical error messages |
| Sessions | Token forgery or replay | HS256 signature with a strong secret; required `exp` and `sub`; short expiry |
| Audit trail | Silent tampering or gaps | Audit row in the same transaction as the change; failed logins also recorded |
| AI output | Hallucinated figures acted on as fact | AI answers come from records; AI output is a draft; humans approve |
| Secrets | Leaks through source control | `.env` git-ignored; production refuses default or short secrets |

## Authentication

- Passwords are hashed with bcrypt at cost 12 (4 in tests only, via `BCRYPT_ROUNDS`).
- Login returns a bearer JWT. The token carries only the user id, issued-at and expiry.
  **Roles are never read from the token**. They are loaded from the database on each request.
- Unknown emails still run one bcrypt comparison against a dummy hash, so response time does not
  reveal whether an account exists.
- Inactive users are rejected even with a valid token.

## Authorisation (RBAC)

| Permission | admin | warehouse_manager | procurement_officer | viewer |
|---|:-:|:-:|:-:|:-:|
| `inventory:read` | ✔ | ✔ | ✔ | ✔ |
| `inventory:write` (movements, catalogue, reconcile) | ✔ | ✔ | | |
| `audit:read` | ✔ | | | |

Permissions are defined in one place (`app/core/rbac.py`) and enforced by the `require_permission`
dependency. Tests cover both allowed and denied cases for each role.

## Data integrity and audit

- Every stock change goes through one service function that validates, locks, updates the balance,
  appends the ledger row and writes the audit entry, then commits once.
- `GET /api/inventory/reconcile` compares each balance with the sum of its ledger rows. An empty
  result is the expected state.
- Audit entries record the actor, action, entity, details (including quantities and resulting balance)
  and timestamp. Entries are read-only through the API.

## AI controls (design, built in Week 2)

- AI cannot approve purchases. Approval is a human action recorded in `approvals`.
- AI retrieval filters documents by the caller's role before the model sees them.
- Every AI answer lists its sources (record ids or document references).
- AI-extracted values are stored as *proposed* records with a confidence flag and must be confirmed
  before they affect quotations or stock.
- Prompts and model outputs for procurement decisions are logged for later review.

## Input handling

- All request bodies are validated by Pydantic: lengths, patterns, ranges and cross-field rules
  (for example, receipts must be positive).
- SQL is generated through SQLAlchemy parameters only. No string-built queries.
- CORS allows only configured origins and does not send credentials cookies.

## Not yet in place (honest gaps)

- Login rate limiting and account lockout.
- Refresh tokens and token revocation on logout.
- HTTPS termination is delegated to the hosting platform.
- Dependency vulnerability scanning in CI (planned: `pip-audit`).
- Penetration test. This is a portfolio project, not production-certified.
