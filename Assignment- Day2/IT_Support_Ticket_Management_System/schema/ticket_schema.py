from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TicketIn(BaseModel):
    employee_name: str = Field(min_length=1)
    issue_category: str = Field(min_length=1)
    description: str = Field(min_length=1)
    priority: Literal["Low", "Medium", "High"]
    status: Literal["Open", "In Progress", "Resolved"] = "Open"


class TicketChanges(BaseModel):
    status: Literal["Open", "In Progress", "Resolved"]


class TicketOut(TicketIn):
    model_config = ConfigDict(from_attributes=True)

    ticket_id: int
