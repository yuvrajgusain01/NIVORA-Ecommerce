
from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from datetime import datetime
from typing import Literal


class OrderCreate(BaseModel):
    shipping_address: str = Field(min_length=10)


class OrderItemResponse(BaseModel):
    order_item_id: int
    variant_id: int
    product_name: str
    quantity: int
    unit_price: Decimal

    model_config = ConfigDict(from_attributes=True)


class OrderTrackingResponse(BaseModel):
    tracking_id: int
    status: str
    description: str
    location: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    order_id: int
    order_number: str
    user_id: int
    total_amount: Decimal
    status: str
    shipping_address: str
    created_at: datetime

    tracking_number: str | None = None
    courier_name: str | None = None
    expected_delivery_date: datetime | None = None

    items: list[OrderItemResponse] = Field(default_factory=list)
    tracking_updates: list[OrderTrackingResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class OrderStatusUpdate(BaseModel):
    status: Literal[
        "Pending",
        "Confirmed",
        "Packing",
        "Shipped",
        "Dispatched",
        "Out for Delivery",
        "Delivered",
        "Cancelled"
    ]

    description: str = Field(min_length=3)
    location: str | None = None

    tracking_number: str | None = None
    courier_name: str | None = None
    expected_delivery_date: datetime | None = None
