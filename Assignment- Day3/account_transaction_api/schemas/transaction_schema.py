from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class AccountBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    account_id: int
    account_number: str
    description: Optional[str]
    status: str


class TransactionBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    transaction_reference: str = Field(min_length=2, max_length=150)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    transaction_type: Literal["Credit", "Debit"]
    account_id: int
    status: Literal["Active", "Inactive"] = "Active"


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(TransactionBase):
    pass


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    transaction_id: int
    transaction_reference: str
    amount: float
    transaction_type: str
    account_id: int
    status: str


class TransactionDetail(TransactionResponse):
    account: AccountBrief
