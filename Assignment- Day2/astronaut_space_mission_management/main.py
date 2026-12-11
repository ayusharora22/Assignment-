from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from database.database import Base, engine, get_session
from schemas.schema import MissionIn, MissionOut
from services import service as service

Base.metadata.create_all(engine)

app = FastAPI(title="Astronaut Space Mission Management System")

Db = Annotated[Session, Depends(get_session)]


@app.post("/missions", response_model=MissionOut, status_code=201)
def add_mission(payload: MissionIn, session: Db):
    return service.add(session, payload)


@app.get("/missions", response_model=list[MissionOut])
def list_mission_records(session: Db):
    return service.list_all(session)


@app.get("/missions/active", response_model=list[MissionOut])
def list_active(session: Db):
    return service.list_active(session)


@app.get("/missions/{mission_id}", response_model=MissionOut)
def read_mission(mission_id: int, session: Db):
    return service.find_or_404(session, mission_id)


@app.put("/missions/{mission_id}", response_model=MissionOut)
def edit_mission(mission_id: int, payload: MissionIn, session: Db):
    return service.edit(session, mission_id, payload)


@app.delete("/missions/{mission_id}")
def remove_mission(mission_id: int, session: Db):
    service.remove(session, mission_id)
    return {"message": "Mission deleted successfully"}
