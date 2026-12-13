from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class CustomerBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int
    customer_name: str
    description: Optional[str]
    status: str


class OrderBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    order_reference: str = Field(min_length=2, max_length=150)
    order_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    payment_method: Literal["Card", "UPI"]
    customer_id: int
    status: Literal["Active", "Inactive"] = "Active"


class OrderCreate(OrderBase):
    pass


class OrderUpdate(OrderBase):
    pass


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_id: int
    order_reference: str
    order_amount: float
    payment_method: str
    customer_id: int
    status: str


class OrderDetail(OrderResponse):
    customer: CustomerBrief
