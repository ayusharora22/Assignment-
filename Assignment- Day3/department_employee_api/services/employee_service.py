from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.employee_model import Employee
from models.department_model import Department
from schemas.employee_schema import EmployeeCreate, EmployeeUpdate

log = get_logger("employee_service")

STATUSES = ("Active", "Inactive")


def check_department(db: Session, department_id: int) -> None:
    owner = db.get(Department, department_id)
    if owner is None:
        log.warning("Department %s not found", department_id)
        raise HTTPException(status_code=404, detail="Department not found")
    if owner.status != "Active":
        log.warning("Department %s is inactive", department_id)
        raise HTTPException(status_code=400, detail="Cannot assign a employee to an inactive department")


def find_employee(db: Session, employee_id: int) -> Employee:
    row = db.get(Employee, employee_id)
    if row is None:
        log.warning("Employee %s not found", employee_id)
        raise HTTPException(status_code=404, detail="Employee not found")
    return row


def create_employee(db: Session, data: EmployeeCreate) -> Employee:
    check_department(db, data.department_id)
    row = Employee(**data.model_dump())
    db.add(row)
    commit_session(db, "creating employee")
    db.refresh(row)
    log.info("Created employee %s", row.employee_id)
    return row


def list_employees(db: Session):
    return db.scalars(select(Employee).order_by(Employee.employee_id)).all()


def update_employee(db: Session, employee_id: int, data: EmployeeUpdate) -> Employee:
    row = find_employee(db, employee_id)
    if data.department_id != row.department_id:
        check_department(db, data.department_id)
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating employee")
    db.refresh(row)
    log.info("Updated employee %s", employee_id)
    return row


def delete_employee(db: Session, employee_id: int) -> dict:
    row = find_employee(db, employee_id)
    db.delete(row)
    commit_session(db, "deleting employee")
    log.info("Deleted employee %s", employee_id)
    return {"message": "Employee deleted successfully"}


def search_employees(db: Session, min_amount: Decimal | None, max_amount: Decimal | None):
    if min_amount is not None and max_amount is not None and min_amount > max_amount:
        raise HTTPException(status_code=400, detail="min_amount cannot be greater than max_amount")
    query = select(Employee).order_by(Employee.employee_id)
    if min_amount is not None:
        query = query.where(Employee.salary >= min_amount)
    if max_amount is not None:
        query = query.where(Employee.salary <= max_amount)
    return db.scalars(query).all()


def filter_employees(db: Session, department_id: int | None, status: str | None):
    if status is not None and status not in STATUSES:
        raise HTTPException(status_code=400, detail="status must be Active or Inactive")
    query = select(Employee).order_by(Employee.employee_id)
    if department_id is not None:
        query = query.where(Employee.department_id == department_id)
    if status is not None:
        query = query.where(Employee.status == status)
    return db.scalars(query).all()


def top_employees(db: Session, limit: int):
    query = select(Employee).order_by(Employee.salary.desc(), Employee.employee_id.asc()).limit(limit)
    return db.scalars(query).all()
