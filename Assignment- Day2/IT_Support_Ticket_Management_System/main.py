from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from database.db_connection import Base, engine, get_session
from schema.ticket_schema import TicketChanges, TicketIn, TicketOut
from services import ticket_service as service

Base.metadata.create_all(engine)

app = FastAPI(title="IT Support Ticket Management System")

Db = Annotated[Session, Depends(get_session)]


@app.post("/tickets", response_model=TicketOut, status_code=201)
def add_ticket(payload: TicketIn, session: Db):
    return service.add(session, payload)


@app.get("/tickets", response_model=list[TicketOut])
def list_ticket_records(session: Db):
    return service.list_all(session)


@app.get("/tickets/priority/high", response_model=list[TicketOut])
def list_high_priority(session: Db):
    return service.list_high_priority(session)


@app.get("/tickets/{ticket_id}", response_model=TicketOut)
def read_ticket(ticket_id: int, session: Db):
    return service.find_or_404(session, ticket_id)


@app.put("/tickets/{ticket_id}", response_model=TicketOut)
def edit_ticket(ticket_id: int, payload: TicketChanges, session: Db):
    return service.edit(session, ticket_id, payload)


@app.delete("/tickets/{ticket_id}")
def remove_ticket(ticket_id: int, session: Db):
    service.remove(session, ticket_id)
    return {"message": "Ticket deleted successfully"}
