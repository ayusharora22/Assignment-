from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.order_model import Order
from models.customer_model import Customer
from schemas.order_schema import OrderCreate, OrderUpdate

log = get_logger("order_service")

STATUSES = ("Active", "Inactive")


def check_customer(db: Session, customer_id: int) -> None:
    owner = db.get(Customer, customer_id)
    if owner is None:
        log.warning("Customer %s not found", customer_id)
        raise HTTPException(status_code=404, detail="Customer not found")
    if owner.status != "Active":
        log.warning("Customer %s is inactive", customer_id)
        raise HTTPException(status_code=400, detail="Cannot assign a order to an inactive customer")


def find_order(db: Session, order_id: int) -> Order:
    row = db.get(Order, order_id)
    if row is None:
        log.warning("Order %s not found", order_id)
        raise HTTPException(status_code=404, detail="Order not found")
    return row


def create_order(db: Session, data: OrderCreate) -> Order:
    check_customer(db, data.customer_id)
    row = Order(**data.model_dump())
    db.add(row)
    commit_session(db, "creating order")
    db.refresh(row)
    log.info("Created order %s", row.order_id)
    return row


def list_orders(db: Session):
    return db.scalars(select(Order).order_by(Order.order_id)).all()


def update_order(db: Session, order_id: int, data: OrderUpdate) -> Order:
    row = find_order(db, order_id)
    if data.customer_id != row.customer_id:
        check_customer(db, data.customer_id)
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating order")
    db.refresh(row)
    log.info("Updated order %s", order_id)
    return row


def delete_order(db: Session, order_id: int) -> dict:
    row = find_order(db, order_id)
    db.delete(row)
    commit_session(db, "deleting order")
    log.info("Deleted order %s", order_id)
    return {"message": "Order deleted successfully"}


def search_orders(db: Session, min_amount: Decimal | None, max_amount: Decimal | None):
    if min_amount is not None and max_amount is not None and min_amount > max_amount:
        raise HTTPException(status_code=400, detail="min_amount cannot be greater than max_amount")
    query = select(Order).order_by(Order.order_id)
    if min_amount is not None:
        query = query.where(Order.order_amount >= min_amount)
    if max_amount is not None:
        query = query.where(Order.order_amount <= max_amount)
    return db.scalars(query).all()


def filter_orders(db: Session, customer_id: int | None, status: str | None):
    if status is not None and status not in STATUSES:
        raise HTTPException(status_code=400, detail="status must be Active or Inactive")
    query = select(Order).order_by(Order.order_id)
    if customer_id is not None:
        query = query.where(Order.customer_id == customer_id)
    if status is not None:
        query = query.where(Order.status == status)
    return db.scalars(query).all()


def top_orders(db: Session, limit: int):
    query = select(Order).order_by(Order.order_amount.desc(), Order.order_id.asc()).limit(limit)
    return db.scalars(query).all()
