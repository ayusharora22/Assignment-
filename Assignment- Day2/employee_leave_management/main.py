from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from database.database import Base, engine, get_session
from schemas.schema import LeaveIn, LeaveOut
from services import service as service

Base.metadata.create_all(engine)

app = FastAPI(title="Employee Leave Policy Management System")

Db = Annotated[Session, Depends(get_session)]


@app.post("/leaves", response_model=LeaveOut, status_code=201)
def add_leave(payload: LeaveIn, session: Db):
    return service.add(session, payload)


@app.get("/leaves", response_model=list[LeaveOut])
def list_leave_records(session: Db):
    return service.list_all(session)


@app.get("/leaves/pending", response_model=list[LeaveOut])
def list_pending(session: Db):
    return service.list_pending(session)


@app.get("/leaves/{leave_id}", response_model=LeaveOut)
def read_leave(leave_id: int, session: Db):
    return service.find_or_404(session, leave_id)


@app.put("/leaves/{leave_id}", response_model=LeaveOut)
def edit_leave(leave_id: int, payload: LeaveIn, session: Db):
    return service.edit(session, leave_id, payload)


@app.delete("/leaves/{leave_id}")
def remove_leave(leave_id: int, session: Db):
    service.remove(session, leave_id)
    return {"message": "Leave request deleted successfully"}
