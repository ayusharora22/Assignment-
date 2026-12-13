from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.order_schema import OrderResponse


class CustomerBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    customer_name: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(CustomerBase):
    pass


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int
    customer_name: str
    description: Optional[str]
    status: str


class CustomerDetail(CustomerResponse):
    orders: list[OrderResponse]


class CustomerSummary(BaseModel):
    customer_id: int
    count: int
    total: float
    average: Optional[float]
    minimum: Optional[float]
    maximum: Optional[float]
