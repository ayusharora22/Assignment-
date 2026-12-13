from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.employee_schema import EmployeeResponse


class DepartmentBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    department_name: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentUpdate(DepartmentBase):
    pass


class DepartmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    department_id: int
    department_name: str
    description: Optional[str]
    status: str


class DepartmentDetail(DepartmentResponse):
    employees: list[EmployeeResponse]


class DepartmentSummary(BaseModel):
    department_id: int
    count: int
    total: float
    average: Optional[float]
    minimum: Optional[float]
    maximum: Optional[float]
