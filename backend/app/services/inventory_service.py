"""Stock operations. Every change to stock goes through record_movement, which keeps the
ledger (stock_movements), the balance (inventory) and the audit log consistent in one transaction."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.catalog import Product, Warehouse
from app.models.inventory import InventoryBalance, StockMovement
from app.models.user import User
from app.schemas.inventory import MovementCreate
from app.services import audit_service
from app.services.errors import BusinessRuleError, NotFoundError


def record_movement(db: Session, actor: User, data: MovementCreate) -> StockMovement:
    product = db.get(Product, data.product_id)
    if product is None:
        raise NotFoundError(f"Product {data.product_id} not found")
    if db.get(Warehouse, data.warehouse_id) is None:
        raise NotFoundError(f"Warehouse {data.warehouse_id} not found")

    if data.movement_type == "receipt" and product.expiry_tracked and data.expiry_date is None:
        raise BusinessRuleError("expiry_date is required when receiving an expiry-tracked product")

    signed_qty = -data.quantity if data.movement_type == "issue" else data.quantity

    # Lock the balance row so two concurrent issues cannot both pass the stock check.
    balance = db.scalar(
        select(InventoryBalance)
        .where(
            InventoryBalance.product_id == data.product_id,
            InventoryBalance.warehouse_id == data.warehouse_id,
        )
        .with_for_update()
    )
    if balance is None:
        balance = InventoryBalance(
            product_id=data.product_id, warehouse_id=data.warehouse_id, quantity_on_hand=0
        )
        db.add(balance)
        db.flush()

    new_qty = balance.quantity_on_hand + signed_qty
    if new_qty < 0:
        raise BusinessRuleError(
            f"Insufficient stock: {balance.quantity_on_hand} on hand, {abs(signed_qty)} requested"
        )

    balance.quantity_on_hand = new_qty
    movement = StockMovement(
        product_id=data.product_id,
        warehouse_id=data.warehouse_id,
        movement_type=data.movement_type,
        quantity=signed_qty,
        reference=data.reference,
        expiry_date=data.expiry_date,
        created_by_id=actor.id,
    )
    db.add(movement)
    db.flush()

    audit_service.record(
        db,
        actor_id=actor.id,
        action=f"inventory.{data.movement_type}",
        entity="stock_movement",
        entity_id=str(movement.id),
        details={
            "product_id": data.product_id,
            "warehouse_id": data.warehouse_id,
            "quantity": signed_qty,
            "new_balance": new_qty,
            "reference": data.reference,
        },
    )
    db.commit()
    db.refresh(movement)
    return movement


def list_balances(db: Session, product_id: int | None = None) -> list[dict]:
    stmt = (
        select(InventoryBalance, Product.sku, Warehouse.code)
        .join(Product, Product.id == InventoryBalance.product_id)
        .join(Warehouse, Warehouse.id == InventoryBalance.warehouse_id)
    )
    if product_id is not None:
        stmt = stmt.where(InventoryBalance.product_id == product_id)
    rows = db.execute(stmt.order_by(Product.sku, Warehouse.code)).all()
    return [
        {
            "product_id": b.product_id,
            "product_sku": sku,
            "warehouse_id": b.warehouse_id,
            "warehouse_code": code,
            "quantity_on_hand": b.quantity_on_hand,
        }
        for b, sku, code in rows
    ]


def low_stock(db: Session) -> list[dict]:
    """Products whose total on-hand across all warehouses is at or below their reorder level."""
    on_hand = func.coalesce(func.sum(InventoryBalance.quantity_on_hand), 0)
    stmt = (
        select(
            Product.id.label("product_id"),
            Product.sku,
            Product.name,
            Product.reorder_level,
            on_hand.label("on_hand"),
        )
        .outerjoin(InventoryBalance, InventoryBalance.product_id == Product.id)
        .group_by(Product.id, Product.sku, Product.name, Product.reorder_level)
        .having(on_hand <= Product.reorder_level)
        .order_by(Product.sku)
    )
    return [dict(row._mapping) for row in db.execute(stmt).all()]


def reconcile(db: Session) -> list[dict]:
    """Compare each balance with the sum of its ledger movements. An empty list means the
    balances agree with the ledger."""
    moved_rows = db.execute(
        select(
            StockMovement.product_id,
            StockMovement.warehouse_id,
            func.sum(StockMovement.quantity),
        ).group_by(StockMovement.product_id, StockMovement.warehouse_id)
    ).all()
    moved = {(p, w): int(total) for p, w, total in moved_rows}

    issues: list[dict] = []
    seen: set[tuple[int, int]] = set()
    for balance in db.scalars(select(InventoryBalance)).all():
        key = (balance.product_id, balance.warehouse_id)
        seen.add(key)
        total = moved.get(key, 0)
        if total != balance.quantity_on_hand:
            issues.append(
                {
                    "product_id": balance.product_id,
                    "warehouse_id": balance.warehouse_id,
                    "balance": balance.quantity_on_hand,
                    "movements_total": total,
                }
            )
    for key, total in moved.items():
        if key not in seen and total != 0:
            issues.append(
                {"product_id": key[0], "warehouse_id": key[1], "balance": 0, "movements_total": total}
            )
    return issues
