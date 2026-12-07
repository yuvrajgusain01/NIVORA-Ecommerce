
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class CartItemCreate(BaseModel):
    variant_id: int
    quantity: int = Field(gt=0)

class CartItemUpdate(BaseModel):
    quantity:int = Field(gt=0)


class CartItemResponse(BaseModel):
    cart_item_id: int
    cart_id: int
    variant_id: int
    quantity: int

    product_name: str
    image_url: str | None = None
    size: str
    price: float

    model_config = ConfigDict(from_attributes=True)


class CartResponse(BaseModel):
    cart_id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    items: list[CartItemResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
