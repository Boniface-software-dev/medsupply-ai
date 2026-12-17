# Database design

PostgreSQL 16 in production, SQLite in tests. Schema is defined in SQLAlchemy models under
`backend/app/models/`. Money is stored as integer cents. Timestamps are timezone-aware UTC.

## Implemented (Milestone 1)

| Table | Purpose | Key constraints |
|---|---|---|
| `users` | Employees and roles | `email` unique; `role` in the allowed set |
| `products` | Medical supplies | `sku` unique; `unit_cost_cents >= 0`; `reorder_level >= 0` |
| `warehouses` | Storage locations | `code` unique |
| `inventory` | Current balance per product and warehouse | unique (`product_id`, `warehouse_id`); `quantity_on_hand >= 0`; FKs |
| `stock_movements` | Append-only ledger, signed quantities | `quantity <> 0`; `movement_type` in (`receipt`, `issue`, `adjustment`); FKs; indexed by product and warehouse |
| `audit_logs` | Important actions | indexed by `action` and `created_at`; `actor_id` nullable (failed logins) |

## Relationships

```
users 1───* stock_movements.created_by_id
users 1───* audit_logs.actor_id
products 1───* inventory ───* warehouses        (one balance per product/warehouse pair)
products 1───* stock_movements *───1 warehouses
```

## Invariants

1. **Balance equals ledger.** For every (product, warehouse), `inventory.quantity_on_hand` equals
   the sum of `stock_movements.quantity`. Checked by `/api/inventory/reconcile`.
2. **Stock is never negative.** Enforced in the service (clear 409 message) and by a `CHECK`
   constraint (backstop).
3. **Every change is audited.** A stock movement and its audit entry commit together.
4. **Expiry-tracked receipts need an expiry date.** Enforced in the service.

## Data quality measures

- Schema validation at the API boundary (lengths, patterns, ranges).
- Database constraints for rules that must never be broken.
- Reconciliation as an on-demand check. A scheduled job is planned.
- Synthetic seed data, clearly labelled, for demonstrations.

## Planned (Milestones 2 and 3)

| Table | Purpose |
|---|---|
| `projects` | Healthcare projects that procurement and shipments attach to |
| `suppliers` | Supplier records |
| `purchase_requests` | Requests raised by employees, with status |
| `quotations` | Supplier quotations, including extracted and confirmed fields |
| `quotation_lines` | Line items per quotation |
| `shipments` | Delivery tracking with status and expected dates |
| `documents` | Uploaded files with role-based visibility and a pgvector embedding column |
| `approvals` | Human decisions on requests, with approver, decision and reason |

Each table will have a documented purpose, constraints, indexes and a migration.
An ER diagram will be generated from the final models for the presentation package.
