from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.ticket_model import Ticket
from schema.ticket_schema import TicketChanges, TicketIn


def find_or_404(session: Session, ticket_id: int) -> Ticket:
    row = session.get(Ticket, ticket_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return row


def save(session: Session, row: Ticket) -> Ticket:
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def add(session: Session, payload: TicketIn) -> Ticket:
    return save(session, Ticket(**payload.model_dump()))


def list_all(session: Session):
    return session.scalars(select(Ticket)).all()


def list_high_priority(session: Session):
    query = select(Ticket).where(Ticket.priority == "High")
    return session.scalars(query).all()


def edit(session: Session, ticket_id: int, payload: TicketChanges) -> Ticket:
    row = find_or_404(session, ticket_id)
    for name, value in payload.model_dump().items():
        setattr(row, name, value)
    return save(session, row)


def remove(session: Session, ticket_id: int) -> None:
    session.delete(find_or_404(session, ticket_id))
    session.commit()
