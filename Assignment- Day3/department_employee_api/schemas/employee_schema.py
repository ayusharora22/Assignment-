from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class DepartmentBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    department_id: int
    department_name: str
    description: Optional[str]
    status: str


class EmployeeBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_name: str = Field(min_length=2, max_length=150)
    salary: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    city: str = Field(min_length=1, max_length=100)
    department_id: int
    status: Literal["Active", "Inactive"] = "Active"


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(EmployeeBase):
    pass


class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    employee_id: int
    employee_name: str
    salary: float
    city: str
    department_id: int
    status: str


class EmployeeDetail(EmployeeResponse):
    department: DepartmentBrief
