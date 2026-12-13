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
from schemas.customer_schema import (
    CustomerCreate,
    CustomerDetail,
    CustomerResponse,
    CustomerUpdate,
    CustomerSummary,
)
from schemas.order_schema import (
    OrderCreate,
    OrderDetail,
    OrderResponse,
    OrderUpdate,
)
from services import customer_service, order_service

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


# ---------------------------------------------------------------- customers


@app.post("/customers", response_model=CustomerResponse, status_code=201, tags=["Customers"])
def create_customer(data: CustomerCreate, db: Session = Depends(get_db)):
    return customer_service.create_customer(db, data)


@app.get("/customers", response_model=list[CustomerResponse], tags=["Customers"])
def list_customers(db: Session = Depends(get_db)):
    return customer_service.list_customers(db)


@app.get("/customers/{customer_id}/summary", response_model=CustomerSummary, tags=["Customers"])
def summarize_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_service.summarize_customer(db, customer_id)


@app.get("/customers/{customer_id}", response_model=CustomerDetail, tags=["Customers"])
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_service.find_customer(db, customer_id)


@app.put("/customers/{customer_id}", response_model=CustomerResponse, tags=["Customers"])
def update_customer(customer_id: int, data: CustomerUpdate, db: Session = Depends(get_db)):
    return customer_service.update_customer(db, customer_id, data)


@app.delete("/customers/{customer_id}", tags=["Customers"])
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_service.delete_customer(db, customer_id)


# ---------------------------------------------------------------- orders


@app.post("/orders", response_model=OrderResponse, status_code=201, tags=["Orders"])
def create_order(data: OrderCreate, db: Session = Depends(get_db)):
    return order_service.create_order(db, data)


@app.get("/orders", response_model=list[OrderResponse], tags=["Orders"])
def list_orders(db: Session = Depends(get_db)):
    return order_service.list_orders(db)


# Static paths must be registered before "/orders/{order_id}".


@app.get("/orders/search", response_model=list[OrderResponse], tags=["Orders"])
def search_orders(
    min_amount: Optional[Decimal] = Query(default=None, ge=0),
    max_amount: Optional[Decimal] = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    return order_service.search_orders(db, min_amount, max_amount)


@app.get("/orders/filter", response_model=list[OrderResponse], tags=["Orders"])
def filter_orders(
    customer_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return order_service.filter_orders(db, customer_id, status)


@app.get("/orders/top", response_model=list[OrderResponse], tags=["Orders"])
def top_orders(limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db)):
    return order_service.top_orders(db, limit)


@app.get("/orders/{order_id}", response_model=OrderDetail, tags=["Orders"])
def get_order(order_id: int, db: Session = Depends(get_db)):
    return order_service.find_order(db, order_id)


@app.put("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def update_order(order_id: int, data: OrderUpdate, db: Session = Depends(get_db)):
    return order_service.update_order(db, order_id, data)


@app.delete("/orders/{order_id}", tags=["Orders"])
def delete_order(order_id: int, db: Session = Depends(get_db)):
    return order_service.delete_order(db, order_id)
