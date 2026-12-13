from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.appointment_schema import AppointmentResponse


class DoctorBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    doctor_name: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class DoctorCreate(DoctorBase):
    pass


class DoctorUpdate(DoctorBase):
    pass


class DoctorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    doctor_id: int
    doctor_name: str
    description: Optional[str]
    status: str


class DoctorDetail(DoctorResponse):
    appointments: list[AppointmentResponse]


class DoctorSummary(BaseModel):
    doctor_id: int
    count: int
    total: float
    average: Optional[float]
    minimum: Optional[float]
    maximum: Optional[float]
