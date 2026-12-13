from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.appointment_model import Appointment
from models.doctor_model import Doctor
from schemas.appointment_schema import AppointmentCreate, AppointmentUpdate

log = get_logger("appointment_service")

STATUSES = ("Active", "Inactive")


def check_doctor(db: Session, doctor_id: int) -> None:
    owner = db.get(Doctor, doctor_id)
    if owner is None:
        log.warning("Doctor %s not found", doctor_id)
        raise HTTPException(status_code=404, detail="Doctor not found")
    if owner.status != "Active":
        log.warning("Doctor %s is inactive", doctor_id)
        raise HTTPException(status_code=400, detail="Cannot assign a appointment to an inactive doctor")


def find_appointment(db: Session, appointment_id: int) -> Appointment:
    row = db.get(Appointment, appointment_id)
    if row is None:
        log.warning("Appointment %s not found", appointment_id)
        raise HTTPException(status_code=404, detail="Appointment not found")
    return row


def create_appointment(db: Session, data: AppointmentCreate) -> Appointment:
    check_doctor(db, data.doctor_id)
    row = Appointment(**data.model_dump())
    db.add(row)
    commit_session(db, "creating appointment")
    db.refresh(row)
    log.info("Created appointment %s", row.appointment_id)
    return row


def list_appointments(db: Session):
    return db.scalars(select(Appointment).order_by(Appointment.appointment_id)).all()


def update_appointment(db: Session, appointment_id: int, data: AppointmentUpdate) -> Appointment:
    row = find_appointment(db, appointment_id)
    if data.doctor_id != row.doctor_id:
        check_doctor(db, data.doctor_id)
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating appointment")
    db.refresh(row)
    log.info("Updated appointment %s", appointment_id)
    return row


def delete_appointment(db: Session, appointment_id: int) -> dict:
    row = find_appointment(db, appointment_id)
    db.delete(row)
    commit_session(db, "deleting appointment")
    log.info("Deleted appointment %s", appointment_id)
    return {"message": "Appointment deleted successfully"}


def search_appointments(db: Session, min_amount: Decimal | None, max_amount: Decimal | None):
    if min_amount is not None and max_amount is not None and min_amount > max_amount:
        raise HTTPException(status_code=400, detail="min_amount cannot be greater than max_amount")
    query = select(Appointment).order_by(Appointment.appointment_id)
    if min_amount is not None:
        query = query.where(Appointment.consultation_fee >= min_amount)
    if max_amount is not None:
        query = query.where(Appointment.consultation_fee <= max_amount)
    return db.scalars(query).all()


def filter_appointments(db: Session, doctor_id: int | None, status: str | None):
    if status is not None and status not in STATUSES:
        raise HTTPException(status_code=400, detail="status must be Active or Inactive")
    query = select(Appointment).order_by(Appointment.appointment_id)
    if doctor_id is not None:
        query = query.where(Appointment.doctor_id == doctor_id)
    if status is not None:
        query = query.where(Appointment.status == status)
    return db.scalars(query).all()


def top_appointments(db: Session, limit: int):
    query = select(Appointment).order_by(Appointment.consultation_fee.desc(), Appointment.appointment_id.asc()).limit(limit)
    return db.scalars(query).all()
