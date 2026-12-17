# 72-hour plan

Start: Wednesday 16 December 2026, 14:45 ET. Deadline: Saturday 19 December 2026, 14:45 ET.

The order is set by what the AMEX posting asks for: working software, data modelling and quality,
security, AI with human approval, and the ability to explain the work. Anything not finished by the
deadline is listed as planned, not claimed as done.

## Status

| Area | Status |
|---|---|
| Project structure, Docker, configuration | Done |
| Auth (JWT, bcrypt) and RBAC | Done, tested |
| Product, warehouse and stock ledger with integrity rules | Done, tested |
| Reconciliation and low-stock alerts | Done, tested |
| Audit logging | Done, tested |
| Alembic migrations, demo seed data | Day 1 |
| Procurement requests and approval workflow | Day 2 |
| React frontend shell | Day 2 |
| PDF quotation extraction and comparison | Day 3 |
| Document Q&A with source references | Day 3 (stretch) |
| Logistics tracking, management dashboard | Stretch |
| Deployment, demo video, final documentation | Day 3 |

## Day 1: Wed 16 to Thu 17 December (foundation, done)

- Repository, Docker Compose, configuration with production guards.
- Auth and RBAC. Stock ledger with validation, locking and audit. Reconciliation and low-stock.
- 24 automated tests covering permissions, stock rules, audit entries and reconciliation.
- Architecture, security and database documents.

**Remaining on Day 1:** Alembic initial migration; `scripts/seed_demo.py` with clearly labelled
synthetic suppliers, products, warehouses and stock.

## Day 2: Thu 17 to Fri 18 December (procurement and frontend)

- Models and APIs: `suppliers`, `projects`, `purchase_requests`, `approvals`.
- Approval workflow: requests move from `draft` to `submitted` to `approved` or `rejected`. Only a
  human with the right role can approve. Each decision writes an audit entry.
- React + Tailwind shell: login, inventory table, stock movement form, request list and approval queue.
- Frontend checks permissions only to hide controls. The backend remains the authority.

## Day 3: Fri 18 to Sat 19 December (AI, evidence, deploy)

- Quotation upload. Text extraction for PDFs (pdfplumber). The extracted values are stored as
  *proposed* records with a confidence flag. A user confirms them before they count.
- Comparison of confirmed quotations on price, delivery time and missing fields, with rules-based
  calculations done in code. The LLM only explains the result, and the explanation cites the numbers.
- Evaluation: a small test set of quotations with known correct values, and a short report of
  extraction accuracy and failure cases.
- Deploy to Render (or equivalent). Record a 3 to 5 minute demo. Export the ER diagram and
  architecture diagram.
- Update the CV only with what is built and tested.

## Morning of the deadline

- Run the full test suite, the reconciliation endpoint and a live smoke test.
- Rehearse the 2-minute walkthrough: the problem, the architecture, one stock integrity test shown
  live, and one AI recommendation that a human approved.

## Scope rules

1. If a feature is not working by Friday night, cut it and say so. Do not demo a broken feature.
2. Working and tested beats more features.
3. Do not claim AI accuracy without a measured number from the evaluation set.
