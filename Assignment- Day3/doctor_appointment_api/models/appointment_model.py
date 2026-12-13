from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from config.database import Base


class Appointment(Base):
    __tablename__ = "appointments"

    appointment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_name: Mapped[str] = mapped_column(String(150), nullable=False)
    consultation_fee: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    appointment_date: Mapped[date] = mapped_column(Date, nullable=False)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.doctor_id"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Active")

    doctor: Mapped["Doctor"] = relationship(back_populates="appointments")
