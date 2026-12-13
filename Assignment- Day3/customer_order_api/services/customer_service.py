from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.order_model import Order
from models.customer_model import Customer
from schemas.customer_schema import CustomerCreate, CustomerUpdate

log = get_logger("customer_service")


def name_in_use(db: Session, value: str, ignore_id: int | None = None) -> bool:
    query = select(Customer.customer_id).where(func.lower(Customer.customer_name) == value.lower())
    if ignore_id is not None:
        query = query.where(Customer.customer_id != ignore_id)
    return db.scalar(query) is not None


def find_customer(db: Session, customer_id: int) -> Customer:
    row = db.get(Customer, customer_id)
    if row is None:
        log.warning("Customer %s not found", customer_id)
        raise HTTPException(status_code=404, detail="Customer not found")
    return row


def create_customer(db: Session, data: CustomerCreate) -> Customer:
    if name_in_use(db, data.customer_name):
        raise HTTPException(status_code=409, detail="Customer with this customer name already exists")
    row = Customer(**data.model_dump())
    db.add(row)
    commit_session(db, "creating customer")
    db.refresh(row)
    log.info("Created customer %s", row.customer_id)
    return row


def list_customers(db: Session):
    return db.scalars(select(Customer).order_by(Customer.customer_id)).all()


def update_customer(db: Session, customer_id: int, data: CustomerUpdate) -> Customer:
    row = find_customer(db, customer_id)
    if name_in_use(db, data.customer_name, ignore_id=customer_id):
        raise HTTPException(status_code=409, detail="Customer with this customer name already exists")
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating customer")
    db.refresh(row)
    log.info("Updated customer %s", customer_id)
    return row


def delete_customer(db: Session, customer_id: int) -> dict:
    row = find_customer(db, customer_id)
    linked = db.scalar(select(func.count()).select_from(Order).where(Order.customer_id == customer_id))
    if linked:
        log.warning("Refused to delete customer %s: %s linked orders", customer_id, linked)
        raise HTTPException(status_code=409, detail="Cannot delete a customer that still has orders")
    db.delete(row)
    commit_session(db, "deleting customer")
    log.info("Deleted customer %s", customer_id)
    return {"message": "Customer deleted successfully"}


def summarize_customer(db: Session, customer_id: int) -> dict:
    find_customer(db, customer_id)
    count, total, average, lowest, highest = db.execute(
        select(
            func.count(Order.order_id),
            func.sum(Order.order_amount),
            func.avg(Order.order_amount),
            func.min(Order.order_amount),
            func.max(Order.order_amount),
        ).where(Order.customer_id == customer_id)
    ).one()
    return {
        "customer_id": customer_id,
        "count": count,
        "total": float(total or 0),
        "average": round(float(average), 2) if average is not None else None,
        "minimum": float(lowest) if lowest is not None else None,
        "maximum": float(highest) if highest is not None else None,
    }
