# MedSupply AI

AI-powered healthcare procurement, logistics and warehouse platform. A portfolio project
built for the AMEX Healthcare software engineer role in Nairobi.

It uses synthetic data only. No real patient or company information is included.

## Status

Milestone 1 (foundation) is complete and tested: authentication, role-based access control,
an inventory ledger with integrity rules, reconciliation, low-stock alerts and audit logging.
Procurement, the AI modules and the frontend are in progress. See [docs/roadmap-72h.md](docs/roadmap-72h.md).

## Quick start

With Docker:

```bash
cp .env.example .env          # then set JWT_SECRET and POSTGRES_PASSWORD
docker compose up --build
# API docs: http://localhost:8000/docs
```

Local development:

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.db.init_db       # creates the SQLite schema for development
uvicorn app.main:app --reload
```

## Tests

```bash
cd backend
pytest
```

24 tests cover login and token handling, every role's permissions, stock rules
(no negative stock, expiry requirements, input validation), audit entries, reconciliation,
low-stock alerts and production configuration guards.

## Documentation

- [Architecture](docs/architecture.md): components, layering rules, key decisions, limitations
- [Security](docs/security.md): threat model, authentication, RBAC matrix, audit, AI controls
- [Database design](docs/database-design.md): tables, constraints, invariants, data quality
- [72-hour plan](docs/roadmap-72h.md): what is done, what is next, scope rules

## Layout

```
backend/
  app/
    api/         routes (thin)
    core/        config, security, RBAC
    db/          engine, sessions, base
    models/      SQLAlchemy models
    schemas/     Pydantic request and response models
    services/    business rules (stock ledger, audit, reconciliation)
  tests/
docs/
docker-compose.yml
```
