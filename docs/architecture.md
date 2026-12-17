# Architecture

## Context

MedSupply AI is a business application for healthcare distribution teams. It covers procurement
requests, supplier quotations, inventory, shipments and management reporting, with AI assisting
the human decision-makers. The AI never writes to the system of record on its own.

## Components

```
 Browser (React + Tailwind)            [Milestone 2]
        │  HTTPS, JSON, JWT bearer
        ▼
 FastAPI backend (Python 3.11)         [Milestone 1: done]
   ├─ api/        HTTP routing, dependency injection (auth, RBAC)
   ├─ schemas/    Pydantic request/response validation
   ├─ services/   Business rules: stock ledger, reconciliation, audit
   ├─ models/     SQLAlchemy 2.0 ORM, constraints live in the schema
   └─ core/       Config, JWT/bcrypt, RBAC permission map
        │
        ▼
 PostgreSQL 16                          (SQLite used for tests)
        │
 AI service (Week 2)                    [planned]
   ├─ PDF extraction → validated records
   ├─ Retrieval over approved documents (pgvector)
   └─ Recommendations written as drafts, never as approved actions
```

## Layering rules

1. **Routes are thin.** They parse input, check permissions, call a service and map errors to HTTP.
2. **Services own business rules.** They are the only code that changes stock or writes audit entries.
   They can be tested without HTTP.
3. **The database is the last line of defence.** Non-negative stock, unique SKUs, non-zero movements
   and valid roles are enforced by `CHECK` and `UNIQUE` constraints, so a bug in application code
   cannot silently corrupt data.
4. **Errors are typed.** `NotFoundError` maps to 404 and `BusinessRuleError` maps to 409. Unexpected
   errors are not swallowed.

## Key decisions

| Decision | Reason |
|---|---|
| Money as integer cents | Avoids floating-point rounding in cost and valuation |
| Append-only `stock_movements` plus an `inventory` balance | The balance is fast to read. The ledger is the audit trail. Reconciliation proves they agree |
| Balance row locked with `SELECT ... FOR UPDATE` | Two concurrent issues cannot both pass the stock check |
| Audit row written in the same transaction as the change | An action without an audit record, or a record for a failed action, cannot happen |
| Role read from the database on every request | Revoking a role takes effect immediately, not when the token expires |
| Stateless JWT with a 60-minute expiry | Simple to scale horizontally. Refresh tokens are on the roadmap |
| Schema created from models in dev; Alembic for production | Migrations are a Day 1 item in the roadmap |
| Synthetic data only | No real patient or company data is used or stored |

## Deployment

`docker-compose.yml` runs PostgreSQL 16 and the API container. The API container runs as a non-root
user, has a health check on `/api/health`, and refuses to start in `ENVIRONMENT=production` unless
`JWT_SECRET` is strong. Target host for the live demo: Render (or equivalent).

## Known limitations (stated, not hidden)

- No Alembic migrations yet; `init_db` is a development convenience.
- No rate limiting on login (planned: per-IP and per-account lockout).
- Single-region, single-instance demo. No background job queue yet.
