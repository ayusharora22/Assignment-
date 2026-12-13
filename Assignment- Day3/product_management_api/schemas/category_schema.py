from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.product_schema import ProductResponse


class CategoryBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    category_name: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(CategoryBase):
    pass


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category_id: int
    category_name: str
    description: Optional[str]
    status: str


class CategoryDetail(CategoryResponse):
    products: list[ProductResponse]
