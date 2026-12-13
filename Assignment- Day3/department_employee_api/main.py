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
from schemas.department_schema import (
    DepartmentCreate,
    DepartmentDetail,
    DepartmentResponse,
    DepartmentUpdate,
    DepartmentSummary,
)
from schemas.employee_schema import (
    EmployeeCreate,
    EmployeeDetail,
    EmployeeResponse,
    EmployeeUpdate,
)
from services import department_service, employee_service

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


# ---------------------------------------------------------------- departments


@app.post("/departments", response_model=DepartmentResponse, status_code=201, tags=["Departments"])
def create_department(data: DepartmentCreate, db: Session = Depends(get_db)):
    return department_service.create_department(db, data)


@app.get("/departments", response_model=list[DepartmentResponse], tags=["Departments"])
def list_departments(db: Session = Depends(get_db)):
    return department_service.list_departments(db)


@app.get("/departments/{department_id}/summary", response_model=DepartmentSummary, tags=["Departments"])
def summarize_department(department_id: int, db: Session = Depends(get_db)):
    return department_service.summarize_department(db, department_id)


@app.get("/departments/{department_id}", response_model=DepartmentDetail, tags=["Departments"])
def get_department(department_id: int, db: Session = Depends(get_db)):
    return department_service.find_department(db, department_id)


@app.put("/departments/{department_id}", response_model=DepartmentResponse, tags=["Departments"])
def update_department(department_id: int, data: DepartmentUpdate, db: Session = Depends(get_db)):
    return department_service.update_department(db, department_id, data)


@app.delete("/departments/{department_id}", tags=["Departments"])
def delete_department(department_id: int, db: Session = Depends(get_db)):
    return department_service.delete_department(db, department_id)


# ---------------------------------------------------------------- employees


@app.post("/employees", response_model=EmployeeResponse, status_code=201, tags=["Employees"])
def create_employee(data: EmployeeCreate, db: Session = Depends(get_db)):
    return employee_service.create_employee(db, data)


@app.get("/employees", response_model=list[EmployeeResponse], tags=["Employees"])
def list_employees(db: Session = Depends(get_db)):
    return employee_service.list_employees(db)


# Static paths must be registered before "/employees/{employee_id}".


@app.get("/employees/search", response_model=list[EmployeeResponse], tags=["Employees"])
def search_employees(
    min_amount: Optional[Decimal] = Query(default=None, ge=0),
    max_amount: Optional[Decimal] = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    return employee_service.search_employees(db, min_amount, max_amount)


@app.get("/employees/filter", response_model=list[EmployeeResponse], tags=["Employees"])
def filter_employees(
    department_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return employee_service.filter_employees(db, department_id, status)


@app.get("/employees/top", response_model=list[EmployeeResponse], tags=["Employees"])
def top_employees(limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db)):
    return employee_service.top_employees(db, limit)


@app.get("/employees/{employee_id}", response_model=EmployeeDetail, tags=["Employees"])
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    return employee_service.find_employee(db, employee_id)


@app.put("/employees/{employee_id}", response_model=EmployeeResponse, tags=["Employees"])
def update_employee(employee_id: int, data: EmployeeUpdate, db: Session = Depends(get_db)):
    return employee_service.update_employee(db, employee_id, data)


@app.delete("/employees/{employee_id}", tags=["Employees"])
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    return employee_service.delete_employee(db, employee_id)
