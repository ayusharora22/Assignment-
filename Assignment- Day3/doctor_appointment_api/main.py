from decimal import Decimal
from typing import Optional

from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

import models  # noqa: F401  (registers the tables)
from config.database import Base, create_database_if_missing, engine, get_db
from config.logger import get_logger
from config.settings import settings
from schemas.doctor_schema import (
    DoctorCreate,
    DoctorDetail,
    DoctorResponse,
    DoctorUpdate,
    DoctorSummary,
)
from schemas.appointment_schema import (
    AppointmentCreate,
    AppointmentDetail,
    AppointmentResponse,
    AppointmentUpdate,
)
from services import doctor_service, appointment_service

log = get_logger("main")

create_database_if_missing()
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)


@app.exception_handler(IntegrityError)
async def handle_integrity_error(request: Request, exc: IntegrityError):
    log.warning("Integrity error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=409, content={"detail": "Request conflicts with existing data"})


@app.exception_handler(SQLAlchemyError)
async def handle_database_error(request: Request, exc: SQLAlchemyError):
    log.error("Database error on %s %s: %s", request.method, request.url.path, exc.__class__.__name__)
    return JSONResponse(status_code=500, content={"detail": "Internal database error"})


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception):
    log.error("Unexpected error on %s %s: %s", request.method, request.url.path, exc.__class__.__name__)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# ---------------------------------------------------------------- doctors


@app.post("/doctors", response_model=DoctorResponse, status_code=201, tags=["Doctors"])
def create_doctor(data: DoctorCreate, db: Session = Depends(get_db)):
    return doctor_service.create_doctor(db, data)


@app.get("/doctors", response_model=list[DoctorResponse], tags=["Doctors"])
def list_doctors(db: Session = Depends(get_db)):
    return doctor_service.list_doctors(db)


@app.get("/doctors/{doctor_id}/summary", response_model=DoctorSummary, tags=["Doctors"])
def summarize_doctor(doctor_id: int, db: Session = Depends(get_db)):
    return doctor_service.summarize_doctor(db, doctor_id)


@app.get("/doctors/{doctor_id}", response_model=DoctorDetail, tags=["Doctors"])
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    return doctor_service.find_doctor(db, doctor_id)


@app.put("/doctors/{doctor_id}", response_model=DoctorResponse, tags=["Doctors"])
def update_doctor(doctor_id: int, data: DoctorUpdate, db: Session = Depends(get_db)):
    return doctor_service.update_doctor(db, doctor_id, data)


@app.delete("/doctors/{doctor_id}", tags=["Doctors"])
def delete_doctor(doctor_id: int, db: Session = Depends(get_db)):
    return doctor_service.delete_doctor(db, doctor_id)


# ---------------------------------------------------------------- appointments


@app.post("/appointments", response_model=AppointmentResponse, status_code=201, tags=["Appointments"])
def create_appointment(data: AppointmentCreate, db: Session = Depends(get_db)):
    return appointment_service.create_appointment(db, data)


@app.get("/appointments", response_model=list[AppointmentResponse], tags=["Appointments"])
def list_appointments(db: Session = Depends(get_db)):
    return appointment_service.list_appointments(db)


# Static paths must be registered before "/appointments/{appointment_id}".


@app.get("/appointments/search", response_model=list[AppointmentResponse], tags=["Appointments"])
def search_appointments(
    min_amount: Optional[Decimal] = Query(default=None, ge=0),
    max_amount: Optional[Decimal] = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    return appointment_service.search_appointments(db, min_amount, max_amount)


@app.get("/appointments/filter", response_model=list[AppointmentResponse], tags=["Appointments"])
def filter_appointments(
    doctor_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return appointment_service.filter_appointments(db, doctor_id, status)


@app.get("/appointments/top", response_model=list[AppointmentResponse], tags=["Appointments"])
def top_appointments(limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db)):
    return appointment_service.top_appointments(db, limit)


@app.get("/appointments/{appointment_id}", response_model=AppointmentDetail, tags=["Appointments"])
def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    return appointment_service.find_appointment(db, appointment_id)


@app.put("/appointments/{appointment_id}", response_model=AppointmentResponse, tags=["Appointments"])
def update_appointment(appointment_id: int, data: AppointmentUpdate, db: Session = Depends(get_db)):
    return appointment_service.update_appointment(db, appointment_id, data)


@app.delete("/appointments/{appointment_id}", tags=["Appointments"])
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    return appointment_service.delete_appointment(db, appointment_id)
