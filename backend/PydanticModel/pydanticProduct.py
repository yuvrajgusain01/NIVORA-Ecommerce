
from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from typing import Literal


class ProductCreate(BaseModel):
    product_name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    image_url: str | None = Field(default=None, max_length=500)
    gender: str | None = None
    season: str | None = None
    category_id: int = Field(gt=0)


class ProductVariantCreate(BaseModel):
    size: Literal["S", "M", "L", "XL", "XXL", "XXXL", "FREE"]
    sku: str = Field(min_length=1, max_length=50)
    stock: int = Field(default=0, ge=0)
    price: Decimal = Field(ge=0)


class ProductVariantResponse(BaseModel):
    variant_id: int
    product_id: int
    size: str
    sku: str
    stock: int
    price: Decimal

    model_config = ConfigDict(from_attributes=True)


class ProductResponse(BaseModel):
    product_id: int
    product_name: str
    description: str | None
    image_url: str | None
    gender: str | None
    season: str | None
    category_id: int
    is_active: bool

    variants: list[ProductVariantResponse] = []

    model_config = ConfigDict(from_attributes=True)
