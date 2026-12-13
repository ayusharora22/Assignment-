from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.employee_model import Employee
from models.department_model import Department
from schemas.department_schema import DepartmentCreate, DepartmentUpdate

log = get_logger("department_service")


def name_in_use(db: Session, value: str, ignore_id: int | None = None) -> bool:
    query = select(Department.department_id).where(func.lower(Department.department_name) == value.lower())
    if ignore_id is not None:
        query = query.where(Department.department_id != ignore_id)
    return db.scalar(query) is not None


def find_department(db: Session, department_id: int) -> Department:
    row = db.get(Department, department_id)
    if row is None:
        log.warning("Department %s not found", department_id)
        raise HTTPException(status_code=404, detail="Department not found")
    return row


def create_department(db: Session, data: DepartmentCreate) -> Department:
    if name_in_use(db, data.department_name):
        raise HTTPException(status_code=409, detail="Department with this department name already exists")
    row = Department(**data.model_dump())
    db.add(row)
    commit_session(db, "creating department")
    db.refresh(row)
    log.info("Created department %s", row.department_id)
    return row


def list_departments(db: Session):
    return db.scalars(select(Department).order_by(Department.department_id)).all()


def update_department(db: Session, department_id: int, data: DepartmentUpdate) -> Department:
    row = find_department(db, department_id)
    if name_in_use(db, data.department_name, ignore_id=department_id):
        raise HTTPException(status_code=409, detail="Department with this department name already exists")
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating department")
    db.refresh(row)
    log.info("Updated department %s", department_id)
    return row


def delete_department(db: Session, department_id: int) -> dict:
    row = find_department(db, department_id)
    linked = db.scalar(select(func.count()).select_from(Employee).where(Employee.department_id == department_id))
    if linked:
        log.warning("Refused to delete department %s: %s linked employees", department_id, linked)
        raise HTTPException(status_code=409, detail="Cannot delete a department that still has employees")
    db.delete(row)
    commit_session(db, "deleting department")
    log.info("Deleted department %s", department_id)
    return {"message": "Department deleted successfully"}


def summarize_department(db: Session, department_id: int) -> dict:
    find_department(db, department_id)
    count, total, average, lowest, highest = db.execute(
        select(
            func.count(Employee.employee_id),
            func.sum(Employee.salary),
            func.avg(Employee.salary),
            func.min(Employee.salary),
            func.max(Employee.salary),
        ).where(Employee.department_id == department_id)
    ).one()
    return {
        "department_id": department_id,
        "count": count,
        "total": float(total or 0),
        "average": round(float(average), 2) if average is not None else None,
        "minimum": float(lowest) if lowest is not None else None,
        "maximum": float(highest) if highest is not None else None,
    }
