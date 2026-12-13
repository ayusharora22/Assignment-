from datetime import date
from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class DoctorBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    doctor_id: int
    doctor_name: str
    description: Optional[str]
    status: str


class AppointmentBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    patient_name: str = Field(min_length=2, max_length=150)
    consultation_fee: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    appointment_date: date
    doctor_id: int
    status: Literal["Active", "Inactive"] = "Active"


class AppointmentCreate(AppointmentBase):
    pass


class AppointmentUpdate(AppointmentBase):
    pass


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    appointment_id: int
    patient_name: str
    consultation_fee: float
    appointment_date: date
    doctor_id: int
    status: str


class AppointmentDetail(AppointmentResponse):
    doctor: DoctorBrief
