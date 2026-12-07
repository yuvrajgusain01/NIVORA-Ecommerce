
from pydantic import BaseModel, Field, ConfigDict


class CategoryCreate(BaseModel):
    category_name: str = Field(min_length=2, max_length=100)
    description: str | None = None


class CategoryResponse(BaseModel):
    category_id: int
    category_name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)
