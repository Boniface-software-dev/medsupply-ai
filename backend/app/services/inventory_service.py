"""Stock operations with server-side demo data isolation."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.catalog import Product, Warehouse
from app.models.inventory import InventoryBalance, StockMovement
from app.models.user import User
from app.schemas.inventory import MovementCreate
from app.services import audit_service
from app.services.errors import BusinessRuleError, NotFoundError


def _demo_owns(db: Session, model, record_id: int, actor: User) -> bool:
    if actor.role != "demo":
        return True

    record = db.get(model, record_id)
    return record is not None and record.created_by_id == actor.id


def record_movement(db: Session, actor: User, data: MovementCreate) -> StockMovement:
    product = db.get(Product, data.product_id)
    warehouse = db.get(Warehouse, data.warehouse_id)

    if product is None or warehouse is None:
        raise NotFoundError("Product or warehouse not found")

    if actor.role == "demo":
        if product.created_by_id != actor.id or warehouse.created_by_id != actor.id:
            raise NotFoundError("Product or warehouse not found")

    if data.movement_type == "receipt" and product.expiry_tracked and data.expiry_date is None:
        raise BusinessRuleError("expiry_date is required when receiving an expiry-tracked product")

    signed_qty = -data.quantity if data.movement_type == "issue" else data.quantity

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
            product_id=data.product_id,
            warehouse_id=data.warehouse_id,
            quantity_on_hand=0,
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


def list_balances(db: Session, product_id: int | None = None, actor: User | None = None) -> list[dict]:
    stmt = (
        select(InventoryBalance, Product.sku, Warehouse.code)
        .join(Product, Product.id == InventoryBalance.product_id)
        .join(Warehouse, Warehouse.id == InventoryBalance.warehouse_id)
    )

    if product_id is not None:
        stmt = stmt.where(InventoryBalance.product_id == product_id)

    if actor is not None and actor.role == "demo":
        stmt = stmt.where(
            Product.created_by_id == actor.id,
            Warehouse.created_by_id == actor.id,
        )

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


def low_stock(db: Session, actor: User | None = None) -> list[dict]:
    on_hand = func.coalesce(func.sum(InventoryBalance.quantity_on_hand), 0)

    if actor is not None and actor.role == "demo":
        # Aggregate only balances in warehouses owned by this demo account.
        owned_stock = (
            select(
                InventoryBalance.product_id.label("product_id"),
                func.sum(InventoryBalance.quantity_on_hand).label("on_hand"),
            )
            .join(Warehouse, Warehouse.id == InventoryBalance.warehouse_id)
            .where(Warehouse.created_by_id == actor.id)
            .group_by(InventoryBalance.product_id)
            .subquery()
        )

        stmt = (
            select(
                Product.id.label("product_id"),
                Product.sku,
                Product.name,
                Product.reorder_level,
                func.coalesce(owned_stock.c.on_hand, 0).label("on_hand"),
            )
            .outerjoin(owned_stock, owned_stock.c.product_id == Product.id)
            .where(Product.created_by_id == actor.id)
            .where(func.coalesce(owned_stock.c.on_hand, 0) <= Product.reorder_level)
            .order_by(Product.sku)
        )
    else:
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


def reconcile(db: Session, actor: User | None = None) -> list[dict]:
    stmt = select(InventoryBalance)

    if actor is not None and actor.role == "demo":
        stmt = (
            stmt.join(Product, Product.id == InventoryBalance.product_id)
            .join(Warehouse, Warehouse.id == InventoryBalance.warehouse_id)
            .where(
                Product.created_by_id == actor.id,
                Warehouse.created_by_id == actor.id,
            )
        )

    balances = list(db.scalars(stmt).all())
    issues: list[dict] = []

    for balance in balances:
        total = db.scalar(
            select(func.coalesce(func.sum(StockMovement.quantity), 0)).where(
                StockMovement.product_id == balance.product_id,
                StockMovement.warehouse_id == balance.warehouse_id,
            )
        )
        if int(total) != balance.quantity_on_hand:
            issues.append(
                {
                    "product_id": balance.product_id,
                    "warehouse_id": balance.warehouse_id,
                    "balance": balance.quantity_on_hand,
                    "movements_total": int(total),
                }
            )

    return issues
