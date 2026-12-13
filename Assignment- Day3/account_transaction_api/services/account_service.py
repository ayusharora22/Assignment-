from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.transaction_model import Transaction
from models.account_model import Account
from schemas.account_schema import AccountCreate, AccountUpdate

log = get_logger("account_service")


def name_in_use(db: Session, value: str, ignore_id: int | None = None) -> bool:
    query = select(Account.account_id).where(func.lower(Account.account_number) == value.lower())
    if ignore_id is not None:
        query = query.where(Account.account_id != ignore_id)
    return db.scalar(query) is not None


def find_account(db: Session, account_id: int) -> Account:
    row = db.get(Account, account_id)
    if row is None:
        log.warning("Account %s not found", account_id)
        raise HTTPException(status_code=404, detail="Account not found")
    return row


def create_account(db: Session, data: AccountCreate) -> Account:
    if name_in_use(db, data.account_number):
        raise HTTPException(status_code=409, detail="Account with this account number already exists")
    row = Account(**data.model_dump())
    db.add(row)
    commit_session(db, "creating account")
    db.refresh(row)
    log.info("Created account %s", row.account_id)
    return row


def list_accounts(db: Session):
    return db.scalars(select(Account).order_by(Account.account_id)).all()


def update_account(db: Session, account_id: int, data: AccountUpdate) -> Account:
    row = find_account(db, account_id)
    if name_in_use(db, data.account_number, ignore_id=account_id):
        raise HTTPException(status_code=409, detail="Account with this account number already exists")
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating account")
    db.refresh(row)
    log.info("Updated account %s", account_id)
    return row


def delete_account(db: Session, account_id: int) -> dict:
    row = find_account(db, account_id)
    linked = db.scalar(select(func.count()).select_from(Transaction).where(Transaction.account_id == account_id))
    if linked:
        log.warning("Refused to delete account %s: %s linked transactions", account_id, linked)
        raise HTTPException(status_code=409, detail="Cannot delete a account that still has transactions")
    db.delete(row)
    commit_session(db, "deleting account")
    log.info("Deleted account %s", account_id)
    return {"message": "Account deleted successfully"}


def summarize_account(db: Session, account_id: int) -> dict:
    find_account(db, account_id)
    count, total, average, lowest, highest = db.execute(
        select(
            func.count(Transaction.transaction_id),
            func.sum(Transaction.amount),
            func.avg(Transaction.amount),
            func.min(Transaction.amount),
            func.max(Transaction.amount),
        ).where(Transaction.account_id == account_id)
    ).one()
    return {
        "account_id": account_id,
        "count": count,
        "total": float(total or 0),
        "average": round(float(average), 2) if average is not None else None,
        "minimum": float(lowest) if lowest is not None else None,
        "maximum": float(highest) if highest is not None else None,
    }
