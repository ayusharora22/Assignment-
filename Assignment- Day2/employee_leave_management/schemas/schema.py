from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LeaveIn(BaseModel):
    employee_name: str = Field(min_length=1)
    department: str = Field(min_length=1)
    leave_type: str = Field(min_length=1)
    number_of_days: int = Field(ge=1, le=30)
    approval_status: Literal["Pending", "Approved", "Rejected"]


class LeaveOut(LeaveIn):
    model_config = ConfigDict(from_attributes=True)

    leave_id: int
