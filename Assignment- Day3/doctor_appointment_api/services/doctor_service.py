from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.appointment_model import Appointment
from models.doctor_model import Doctor
from schemas.doctor_schema import DoctorCreate, DoctorUpdate

log = get_logger("doctor_service")


def name_in_use(db: Session, value: str, ignore_id: int | None = None) -> bool:
    query = select(Doctor.doctor_id).where(func.lower(Doctor.doctor_name) == value.lower())
    if ignore_id is not None:
        query = query.where(Doctor.doctor_id != ignore_id)
    return db.scalar(query) is not None


def find_doctor(db: Session, doctor_id: int) -> Doctor:
    row = db.get(Doctor, doctor_id)
    if row is None:
        log.warning("Doctor %s not found", doctor_id)
        raise HTTPException(status_code=404, detail="Doctor not found")
    return row


def create_doctor(db: Session, data: DoctorCreate) -> Doctor:
    if name_in_use(db, data.doctor_name):
        raise HTTPException(status_code=409, detail="Doctor with this doctor name already exists")
    row = Doctor(**data.model_dump())
    db.add(row)
    commit_session(db, "creating doctor")
    db.refresh(row)
    log.info("Created doctor %s", row.doctor_id)
    return row


def list_doctors(db: Session):
    return db.scalars(select(Doctor).order_by(Doctor.doctor_id)).all()


def update_doctor(db: Session, doctor_id: int, data: DoctorUpdate) -> Doctor:
    row = find_doctor(db, doctor_id)
    if name_in_use(db, data.doctor_name, ignore_id=doctor_id):
        raise HTTPException(status_code=409, detail="Doctor with this doctor name already exists")
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating doctor")
    db.refresh(row)
    log.info("Updated doctor %s", doctor_id)
    return row


def delete_doctor(db: Session, doctor_id: int) -> dict:
    row = find_doctor(db, doctor_id)
    linked = db.scalar(select(func.count()).select_from(Appointment).where(Appointment.doctor_id == doctor_id))
    if linked:
        log.warning("Refused to delete doctor %s: %s linked appointments", doctor_id, linked)
        raise HTTPException(status_code=409, detail="Cannot delete a doctor that still has appointments")
    db.delete(row)
    commit_session(db, "deleting doctor")
    log.info("Deleted doctor %s", doctor_id)
    return {"message": "Doctor deleted successfully"}


def summarize_doctor(db: Session, doctor_id: int) -> dict:
    find_doctor(db, doctor_id)
    count, total, average, lowest, highest = db.execute(
        select(
            func.count(Appointment.appointment_id),
            func.sum(Appointment.consultation_fee),
            func.avg(Appointment.consultation_fee),
            func.min(Appointment.consultation_fee),
            func.max(Appointment.consultation_fee),
        ).where(Appointment.doctor_id == doctor_id)
    ).one()
    return {
        "doctor_id": doctor_id,
        "count": count,
        "total": float(total or 0),
        "average": round(float(average), 2) if average is not None else None,
        "minimum": float(lowest) if lowest is not None else None,
        "maximum": float(highest) if highest is not None else None,
    }
