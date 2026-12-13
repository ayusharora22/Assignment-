from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.transaction_schema import TransactionResponse


class AccountBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    account_number: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class AccountCreate(AccountBase):
    pass


class AccountUpdate(AccountBase):
    pass


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    account_id: int
    account_number: str
    description: Optional[str]
    status: str


class AccountDetail(AccountResponse):
    transactions: list[TransactionResponse]


class AccountSummary(BaseModel):
    account_id: int
    count: int
    total: float
    average: Optional[float]
    minimum: Optional[float]
    maximum: Optional[float]
