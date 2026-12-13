from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.transaction_model import Transaction
from models.account_model import Account
from schemas.transaction_schema import TransactionCreate, TransactionUpdate

log = get_logger("transaction_service")

STATUSES = ("Active", "Inactive")


def check_account(db: Session, account_id: int) -> None:
    owner = db.get(Account, account_id)
    if owner is None:
        log.warning("Account %s not found", account_id)
        raise HTTPException(status_code=404, detail="Account not found")
    if owner.status != "Active":
        log.warning("Account %s is inactive", account_id)
        raise HTTPException(status_code=400, detail="Cannot assign a transaction to an inactive account")


def find_transaction(db: Session, transaction_id: int) -> Transaction:
    row = db.get(Transaction, transaction_id)
    if row is None:
        log.warning("Transaction %s not found", transaction_id)
        raise HTTPException(status_code=404, detail="Transaction not found")
    return row


def create_transaction(db: Session, data: TransactionCreate) -> Transaction:
    check_account(db, data.account_id)
    row = Transaction(**data.model_dump())
    db.add(row)
    commit_session(db, "creating transaction")
    db.refresh(row)
    log.info("Created transaction %s", row.transaction_id)
    return row


def list_transactions(db: Session):
    return db.scalars(select(Transaction).order_by(Transaction.transaction_id)).all()


def update_transaction(db: Session, transaction_id: int, data: TransactionUpdate) -> Transaction:
    row = find_transaction(db, transaction_id)
    if data.account_id != row.account_id:
        check_account(db, data.account_id)
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating transaction")
    db.refresh(row)
    log.info("Updated transaction %s", transaction_id)
    return row


def delete_transaction(db: Session, transaction_id: int) -> dict:
    row = find_transaction(db, transaction_id)
    db.delete(row)
    commit_session(db, "deleting transaction")
    log.info("Deleted transaction %s", transaction_id)
    return {"message": "Transaction deleted successfully"}


def search_transactions(db: Session, min_amount: Decimal | None, max_amount: Decimal | None):
    if min_amount is not None and max_amount is not None and min_amount > max_amount:
        raise HTTPException(status_code=400, detail="min_amount cannot be greater than max_amount")
    query = select(Transaction).order_by(Transaction.transaction_id)
    if min_amount is not None:
        query = query.where(Transaction.amount >= min_amount)
    if max_amount is not None:
        query = query.where(Transaction.amount <= max_amount)
    return db.scalars(query).all()


def filter_transactions(db: Session, account_id: int | None, status: str | None):
    if status is not None and status not in STATUSES:
        raise HTTPException(status_code=400, detail="status must be Active or Inactive")
    query = select(Transaction).order_by(Transaction.transaction_id)
    if account_id is not None:
        query = query.where(Transaction.account_id == account_id)
    if status is not None:
        query = query.where(Transaction.status == status)
    return db.scalars(query).all()


def top_transactions(db: Session, limit: int):
    query = select(Transaction).order_by(Transaction.amount.desc(), Transaction.transaction_id.asc()).limit(limit)
    return db.scalars(query).all()
