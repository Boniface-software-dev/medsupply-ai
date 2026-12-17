from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

MovementType = Literal["receipt", "issue", "adjustment"]


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    unit: str = Field(min_length=1, max_length=32)
    unit_cost_cents: int = Field(ge=0)
    reorder_level: int = Field(ge=0, default=0)
    expiry_tracked: bool = False


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    category: str
    unit: str
    unit_cost_cents: int
    reorder_level: int
    expiry_tracked: bool


class WarehouseCreate(BaseModel):
    code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=200)
    location: str | None = Field(default=None, max_length=200)


class WarehouseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    location: str | None


class MovementCreate(BaseModel):
    """Receipts and issues take a positive quantity; the service applies the sign.
    Adjustments take a non-zero signed quantity."""

    product_id: int = Field(gt=0)
    warehouse_id: int = Field(gt=0)
    movement_type: MovementType
    quantity: int
    reference: str = Field(default="", max_length=120)
    expiry_date: date | None = None

    @model_validator(mode="after")
    def _check_quantity(self):
        if self.quantity == 0:
            raise ValueError("quantity must be non-zero")
        if self.movement_type in ("receipt", "issue") and self.quantity < 0:
            raise ValueError("receipt and issue quantities must be positive")
        return self


class MovementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    warehouse_id: int
    movement_type: str
    quantity: int
    reference: str
    expiry_date: date | None
    created_by_id: int
    created_at: datetime


class BalanceOut(BaseModel):
    product_id: int
    product_sku: str
    warehouse_id: int
    warehouse_code: str
    quantity_on_hand: int


class LowStockOut(BaseModel):
    product_id: int
    sku: str
    name: str
    reorder_level: int
    on_hand: int


class ReconcileIssueOut(BaseModel):
    product_id: int
    warehouse_id: int
    balance: int
    movements_total: int
