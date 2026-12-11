from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from database.database import Base, engine, get_session
from schemas.schema import ProjectIn, ProjectOut
from services import service as service

Base.metadata.create_all(engine)

app = FastAPI(title="Construction Project Management System")

Db = Annotated[Session, Depends(get_session)]


@app.post("/projects", response_model=ProjectOut, status_code=201)
def add_project(payload: ProjectIn, session: Db):
    return service.add(session, payload)


@app.get("/projects", response_model=list[ProjectOut])
def list_project_records(session: Db):
    return service.list_all(session)


@app.get("/projects/below-50", response_model=list[ProjectOut])
def list_below_half(session: Db):
    return service.list_below_half(session)


@app.get("/projects/{project_id}", response_model=ProjectOut)
def read_project(project_id: int, session: Db):
    return service.find_or_404(session, project_id)


@app.put("/projects/{project_id}", response_model=ProjectOut)
def edit_project(project_id: int, payload: ProjectIn, session: Db):
    return service.edit(session, project_id, payload)


@app.delete("/projects/{project_id}")
def remove_project(project_id: int, session: Db):
    service.remove(session, project_id)
    return {"message": "Project deleted successfully"}
