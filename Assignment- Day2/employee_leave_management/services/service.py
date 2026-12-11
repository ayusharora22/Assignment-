from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.model import Leave
from schemas.schema import LeaveIn


def find_or_404(session: Session, leave_id: int) -> Leave:
    row = session.get(Leave, leave_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return row


def save(session: Session, row: Leave) -> Leave:
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def add(session: Session, payload: LeaveIn) -> Leave:
    return save(session, Leave(**payload.model_dump()))


def list_all(session: Session):
    return session.scalars(select(Leave)).all()


def list_pending(session: Session):
    query = select(Leave).where(Leave.approval_status == "Pending")
    return session.scalars(query).all()


def edit(session: Session, leave_id: int, payload: LeaveIn) -> Leave:
    row = find_or_404(session, leave_id)
    for name, value in payload.model_dump().items():
        setattr(row, name, value)
    return save(session, row)


def remove(session: Session, leave_id: int) -> None:
    session.delete(find_or_404(session, leave_id))
    session.commit()
