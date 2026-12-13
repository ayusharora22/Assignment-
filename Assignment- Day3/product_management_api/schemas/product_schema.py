from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class CategoryBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category_id: int
    category_name: str
    description: Optional[str]
    status: str


class ProductBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    product_name: str = Field(min_length=2, max_length=150)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    quantity: int = Field(ge=0)
    brand: str = Field(min_length=1, max_length=100)
    category_id: int
    status: Literal["Active", "Inactive"] = "Active"


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ProductBase):
    pass


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    product_name: str
    price: float
    quantity: int
    brand: str
    category_id: int
    status: str


class ProductDetail(ProductResponse):
    category: CategoryBrief
