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
from schemas.account_schema import (
    AccountCreate,
    AccountDetail,
    AccountResponse,
    AccountUpdate,
    AccountSummary,
)
from schemas.transaction_schema import (
    TransactionCreate,
    TransactionDetail,
    TransactionResponse,
    TransactionUpdate,
)
from services import account_service, transaction_service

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


# ---------------------------------------------------------------- accounts


@app.post("/accounts", response_model=AccountResponse, status_code=201, tags=["Accounts"])
def create_account(data: AccountCreate, db: Session = Depends(get_db)):
    return account_service.create_account(db, data)


@app.get("/accounts", response_model=list[AccountResponse], tags=["Accounts"])
def list_accounts(db: Session = Depends(get_db)):
    return account_service.list_accounts(db)


@app.get("/accounts/{account_id}/summary", response_model=AccountSummary, tags=["Accounts"])
def summarize_account(account_id: int, db: Session = Depends(get_db)):
    return account_service.summarize_account(db, account_id)


@app.get("/accounts/{account_id}", response_model=AccountDetail, tags=["Accounts"])
def get_account(account_id: int, db: Session = Depends(get_db)):
    return account_service.find_account(db, account_id)


@app.put("/accounts/{account_id}", response_model=AccountResponse, tags=["Accounts"])
def update_account(account_id: int, data: AccountUpdate, db: Session = Depends(get_db)):
    return account_service.update_account(db, account_id, data)


@app.delete("/accounts/{account_id}", tags=["Accounts"])
def delete_account(account_id: int, db: Session = Depends(get_db)):
    return account_service.delete_account(db, account_id)


# ---------------------------------------------------------------- transactions


@app.post("/transactions", response_model=TransactionResponse, status_code=201, tags=["Transactions"])
def create_transaction(data: TransactionCreate, db: Session = Depends(get_db)):
    return transaction_service.create_transaction(db, data)


@app.get("/transactions", response_model=list[TransactionResponse], tags=["Transactions"])
def list_transactions(db: Session = Depends(get_db)):
    return transaction_service.list_transactions(db)


# Static paths must be registered before "/transactions/{transaction_id}".


@app.get("/transactions/search", response_model=list[TransactionResponse], tags=["Transactions"])
def search_transactions(
    min_amount: Optional[Decimal] = Query(default=None, ge=0),
    max_amount: Optional[Decimal] = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    return transaction_service.search_transactions(db, min_amount, max_amount)


@app.get("/transactions/filter", response_model=list[TransactionResponse], tags=["Transactions"])
def filter_transactions(
    account_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return transaction_service.filter_transactions(db, account_id, status)


@app.get("/transactions/top", response_model=list[TransactionResponse], tags=["Transactions"])
def top_transactions(limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db)):
    return transaction_service.top_transactions(db, limit)


@app.get("/transactions/{transaction_id}", response_model=TransactionDetail, tags=["Transactions"])
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    return transaction_service.find_transaction(db, transaction_id)


@app.put("/transactions/{transaction_id}", response_model=TransactionResponse, tags=["Transactions"])
def update_transaction(transaction_id: int, data: TransactionUpdate, db: Session = Depends(get_db)):
    return transaction_service.update_transaction(db, transaction_id, data)


@app.delete("/transactions/{transaction_id}", tags=["Transactions"])
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    return transaction_service.delete_transaction(db, transaction_id)
