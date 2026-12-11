from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.feedback_model import Feedback
from schema.feedback_schema import FeedbackChanges, FeedbackIn


def find_or_404(session: Session, feedback_id: int) -> Feedback:
    row = session.get(Feedback, feedback_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Feedback not found")
    return row


def save(session: Session, row: Feedback) -> Feedback:
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def add(session: Session, payload: FeedbackIn) -> Feedback:
    return save(session, Feedback(**payload.model_dump()))


def list_all(session: Session):
    return session.scalars(select(Feedback)).all()


def list_by_department(session: Session, department: str):
    query = select(Feedback).where(Feedback.department == department)
    return session.scalars(query).all()


def edit(session: Session, feedback_id: int, payload: FeedbackChanges) -> Feedback:
    row = find_or_404(session, feedback_id)
    for name, value in payload.model_dump().items():
        setattr(row, name, value)
    return save(session, row)


def remove(session: Session, feedback_id: int) -> None:
    session.delete(find_or_404(session, feedback_id))
    session.commit()
