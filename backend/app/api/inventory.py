from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import require_permission
from app.db.session import get_db
from app.models.catalog import Product, Warehouse
from app.models.user import User
from app.schemas.inventory import (
    BalanceOut,
    LowStockOut,
    MovementCreate,
    MovementOut,
    ProductCreate,
    ProductOut,
    ReconcileIssueOut,
    WarehouseCreate,
    WarehouseOut,
)
from app.services import audit_service, inventory_service
from app.services.errors import BusinessRuleError, NotFoundError

router = APIRouter(tags=["inventory"])


@router.post("/products", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    actor: User = Depends(require_permission("inventory:write")),
    db: Session = Depends(get_db),
) -> Product:
    product = Product(**payload.model_dump())
    db.add(product)
    try:
        db.flush()
        audit_service.record(
            db,
            actor_id=actor.id,
            action="catalog.product_created",
            entity="product",
            entity_id=str(product.id),
            details={"sku": product.sku},
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "A product with this SKU already exists")
    db.refresh(product)
    return product


@router.get("/products", response_model=list[ProductOut])
def list_products(
    _: User = Depends(require_permission("inventory:read")),
    db: Session = Depends(get_db),
) -> list[Product]:
    return list(db.scalars(select(Product).order_by(Product.sku)).all())


@router.post("/warehouses", response_model=WarehouseOut, status_code=status.HTTP_201_CREATED)
def create_warehouse(
    payload: WarehouseCreate,
    actor: User = Depends(require_permission("inventory:write")),
    db: Session = Depends(get_db),
) -> Warehouse:
    warehouse = Warehouse(**payload.model_dump())
    db.add(warehouse)
    try:
        db.flush()
        audit_service.record(
            db,
            actor_id=actor.id,
            action="catalog.warehouse_created",
            entity="warehouse",
            entity_id=str(warehouse.id),
            details={"code": warehouse.code},
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "A warehouse with this code already exists")
    db.refresh(warehouse)
    return warehouse


@router.get("/warehouses", response_model=list[WarehouseOut])
def list_warehouses(
    _: User = Depends(require_permission("inventory:read")),
    db: Session = Depends(get_db),
) -> list[Warehouse]:
    return list(db.scalars(select(Warehouse).order_by(Warehouse.code)).all())


@router.post("/inventory/movements", response_model=MovementOut, status_code=status.HTTP_201_CREATED)
def record_movement(
    payload: MovementCreate,
    actor: User = Depends(require_permission("inventory:write")),
    db: Session = Depends(get_db),
):
    try:
        return inventory_service.record_movement(db, actor, payload)
    except NotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except BusinessRuleError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Concurrent stock update detected; please retry")


@router.get("/inventory/balances", response_model=list[BalanceOut])
def list_balances(
    product_id: int | None = None,
    _: User = Depends(require_permission("inventory:read")),
    db: Session = Depends(get_db),
):
    return inventory_service.list_balances(db, product_id)


@router.get("/inventory/low-stock", response_model=list[LowStockOut])
def list_low_stock(
    _: User = Depends(require_permission("inventory:read")),
    db: Session = Depends(get_db),
):
    return inventory_service.low_stock(db)


@router.get("/inventory/reconcile", response_model=list[ReconcileIssueOut])
def reconcile_inventory(
    _: User = Depends(require_permission("inventory:write")),
    db: Session = Depends(get_db),
):
    return inventory_service.reconcile(db)
