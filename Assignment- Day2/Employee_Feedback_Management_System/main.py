from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from database.db_connection import Base, engine, get_session
from schema.feedback_schema import FeedbackChanges, FeedbackIn, FeedbackOut
from services import feedback_service as service

Base.metadata.create_all(engine)

app = FastAPI(title="Employee Feedback Management System")

Db = Annotated[Session, Depends(get_session)]


@app.post("/feedback", response_model=FeedbackOut, status_code=201)
def add_feedback(payload: FeedbackIn, session: Db):
    return service.add(session, payload)


@app.get("/feedback", response_model=list[FeedbackOut])
def list_feedback_records(session: Db):
    return service.list_all(session)


@app.get("/feedback/department/{department}", response_model=list[FeedbackOut])
def list_by_department(department: str, session: Db):
    return service.list_by_department(session, department)


@app.get("/feedback/{feedback_id}", response_model=FeedbackOut)
def read_feedback(feedback_id: int, session: Db):
    return service.find_or_404(session, feedback_id)


@app.put("/feedback/{feedback_id}", response_model=FeedbackOut)
def edit_feedback(feedback_id: int, payload: FeedbackChanges, session: Db):
    return service.edit(session, feedback_id, payload)


@app.delete("/feedback/{feedback_id}")
def remove_feedback(feedback_id: int, session: Db):
    service.remove(session, feedback_id)
    return {"message": "Feedback deleted successfully"}
